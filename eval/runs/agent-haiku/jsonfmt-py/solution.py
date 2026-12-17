import re
import sys
import threading

# Whitespace allowed around the single JSON value (RFC 8259).
WS = " \t\r\n"

# Number grammar: -?(0|[1-9][0-9]*)(\.[0-9]+)?([eE][+-]?[0-9]+)?
# Written with explicit [0-9] so Unicode digits are never accepted.
NUM_RE = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?")

# A run of characters that need no special handling inside a string.
STR_CHUNK_RE = re.compile(r'[^"\\\x00-\x1f]*')

HEX4_RE = re.compile(r"[0-9a-fA-F]{4}")

SIMPLE_ESCAPES = {
    '"': '"',
    "\\": "\\",
    "/": "/",
    "b": "\b",
    "f": "\f",
    "n": "\n",
    "r": "\r",
    "t": "\t",
}


class ParseError(Exception):
    pass


class Parser:
    """Strict recursive-descent JSON parser.

    Values are returned as tuples so that number text can be kept verbatim:
      ("obj", dict), ("arr", list), ("str", str), ("num", text), ("lit", text)
    """

    def __init__(self, text):
        self.s = text
        self.n = len(text)
        self.i = 0

    def peek(self):
        return self.s[self.i] if self.i < self.n else ""

    def skip_ws(self):
        s, i, n = self.s, self.i, self.n
        while i < n and s[i] in WS:
            i += 1
        self.i = i

    def parse_document(self):
        self.skip_ws()
        value = self.parse_value()
        self.skip_ws()
        if self.i != self.n:
            raise ParseError("trailing garbage")
        return value

    def parse_value(self):
        self.skip_ws()
        if self.i >= self.n:
            raise ParseError("unexpected end")
        c = self.s[self.i]
        if c == "{":
            return self.parse_object()
        if c == "[":
            return self.parse_array()
        if c == '"':
            return ("str", self.parse_string())
        if c == "-" or ("0" <= c <= "9"):
            m = NUM_RE.match(self.s, self.i)
            if not m:
                raise ParseError("bad number")
            self.i = m.end()
            return ("num", m.group())
        for lit in ("true", "false", "null"):
            if self.s.startswith(lit, self.i):
                self.i += len(lit)
                return ("lit", lit)
        raise ParseError("unexpected character")

    def parse_object(self):
        self.i += 1  # consume "{"
        members = {}
        self.skip_ws()
        if self.peek() == "}":
            self.i += 1
            return ("obj", members)
        while True:
            self.skip_ws()
            if self.peek() != '"':
                raise ParseError("expected key")
            key = self.parse_string()
            self.skip_ws()
            if self.peek() != ":":
                raise ParseError("expected colon")
            self.i += 1
            value = self.parse_value()
            members[key] = value  # last duplicate wins
            self.skip_ws()
            c = self.peek()
            if c == ",":
                self.i += 1
                continue
            if c == "}":
                self.i += 1
                return ("obj", members)
            raise ParseError("expected , or }")

    def parse_array(self):
        self.i += 1  # consume "["
        items = []
        self.skip_ws()
        if self.peek() == "]":
            self.i += 1
            return ("arr", items)
        while True:
            items.append(self.parse_value())
            self.skip_ws()
            c = self.peek()
            if c == ",":
                self.i += 1
                continue
            if c == "]":
                self.i += 1
                return ("arr", items)
            raise ParseError("expected , or ]")

    def parse_string(self):
        s, n = self.s, self.n
        i = self.i + 1  # skip opening quote
        parts = []
        while True:
            j = STR_CHUNK_RE.match(s, i).end()
            if j > i:
                parts.append(s[i:j])
            i = j
            if i >= n:
                raise ParseError("unterminated string")
            c = s[i]
            if c == '"':
                self.i = i + 1
                return "".join(parts)
            if c != "\\":
                # raw control character
                raise ParseError("control character in string")
            if i + 1 >= n:
                raise ParseError("bad escape")
            e = s[i + 1]
            if e in SIMPLE_ESCAPES:
                parts.append(SIMPLE_ESCAPES[e])
                i += 2
                continue
            if e != "u":
                raise ParseError("unknown escape")
            m = HEX4_RE.match(s, i + 2)
            if not m:
                raise ParseError("bad \\u escape")
            cu = int(m.group(), 16)
            i += 6
            if 0xD800 <= cu <= 0xDBFF and s.startswith("\\u", i):
                m2 = HEX4_RE.match(s, i + 2)
                if m2:
                    cu2 = int(m2.group(), 16)
                    if 0xDC00 <= cu2 <= 0xDFFF:
                        cp = 0x10000 + ((cu - 0xD800) << 10) + (cu2 - 0xDC00)
                        parts.append(chr(cp))
                        i += 6
                        continue
            # BMP character, or an unpaired surrogate (kept as-is, re-escaped on output)
            parts.append(chr(cu))


def enc_str(s):
    out = ['"']
    for ch in s:
        o = ord(ch)
        if ch == '"':
            out.append('\\"')
        elif ch == "\\":
            out.append("\\\\")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\t":
            out.append("\\t")
        elif ch == "\r":
            out.append("\\r")
        elif o < 0x20 or 0xD800 <= o <= 0xDFFF:
            out.append("\\u%04x" % o)
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def utf16_key(s):
    # Byte-wise comparison of UTF-16BE equals comparison of UTF-16 code units.
    return s.encode("utf-16-be", "surrogatepass")


def fmt(v, depth):
    kind = v[0]
    if kind == "obj":
        members = v[1]
        if not members:
            return "{}"
        pad = "  " * (depth + 1)
        lines = []
        for key in sorted(members, key=utf16_key):
            lines.append(pad + enc_str(key) + ": " + fmt(members[key], depth + 1))
        return "{\n" + ",\n".join(lines) + "\n" + "  " * depth + "}"
    if kind == "arr":
        items = v[1]
        if not items:
            return "[]"
        pad = "  " * (depth + 1)
        lines = [pad + fmt(item, depth + 1) for item in items]
        return "[\n" + ",\n".join(lines) + "\n" + "  " * depth + "]"
    if kind == "str":
        return enc_str(v[1])
    # number or literal: print the source text unchanged
    return v[1]


def run():
    data = sys.stdin.buffer.read()
    try:
        text = data.decode("utf-8")
        value = Parser(text).parse_document()
        out = fmt(value, 0) + "\n"
    except (ParseError, UnicodeDecodeError):
        out = "ERR\n"
    sys.stdout.buffer.write(out.encode("utf-8"))
    sys.stdout.flush()


if __name__ == "__main__":
    # Deeply nested input needs a deep recursion limit and a larger thread stack.
    sys.setrecursionlimit(1000000)
    threading.stack_size(256 * 1024 * 1024)
    worker = threading.Thread(target=run)
    worker.start()
    worker.join()
