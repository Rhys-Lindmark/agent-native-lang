import sys


def is_valid_name(name: str) -> bool:
    if not name:
        return False
    for ch in name:
        if not (ch.isascii() and (ch.isalnum() or ch in "_.-")):
            return False
    return True


def trim(s: str) -> str:
    return s.strip(" \t")


def parse_config(lines):
    """Parse config lines. Returns (sections dict, error_line or None)."""
    sections = {}
    current = None
    for idx, raw in enumerate(lines, start=1):
        line = trim(raw)
        if not line:
            continue
        if line[0] in ";#":
            continue
        if line.startswith("["):
            if not line.endswith("]") or len(line) < 2:
                return None, idx
            name = trim(line[1:-1])
            if not is_valid_name(name):
                return None, idx
            if name not in sections:
                sections[name] = {}
            current = name
            continue
        # entry
        if "=" in line:
            key_part, _, value_part = line.partition("=")
            key = trim(key_part)
            value = trim(value_part)
            if not is_valid_name(key):
                return None, idx
            if current is None:
                return None, idx
            sections[current][key] = value
            continue
        return None, idx
    return sections, None


def process_lines(lines):
    """Process all input lines. Returns list of output lines."""
    # Find separator
    sep_index = None
    for i, line in enumerate(lines):
        if line == "---":
            sep_index = i
            break

    if sep_index is None:
        config_lines = lines
        query_lines = []
    else:
        config_lines = lines[:sep_index]
        query_lines = lines[sep_index + 1:]

    sections, err = parse_config(config_lines)
    if err is not None:
        return [f"ERR {err}"]

    out = []
    for q in query_lines:
        parts = q.split(" ")
        cmd = parts[0]
        if cmd == "GET":
            section, key = parts[1], parts[2]
            if section in sections and key in sections[section]:
                out.append(sections[section][key])
            else:
                out.append("MISSING")
        elif cmd == "KEYS":
            section = parts[1]
            if section not in sections:
                out.append("MISSING")
            else:
                keys = sorted(sections[section].keys(), key=lambda k: k.encode())
                if not keys:
                    out.append("(none)")
                else:
                    out.append(" ".join(keys))
    return out


def selftest():
    # Basic parse and query
    out = process_lines([
        "[db]",
        "host = localhost",
        "port=5432",
        "; comment",
        "[db]",
        "port = 6543",
        "---",
        "GET db port",
        "KEYS db",
        "GET web host",
    ])
    assert out == ["6543", "host port", "MISSING"]

    # Invalid entry before section
    out = process_lines(["[a]", "key value"])
    assert out == ["ERR 2"]

    # Entry before any section
    out = process_lines(["k=v"])
    assert out == ["ERR 1"]

    # Empty/whitespace lines skipped
    out = process_lines(["", "   ", "\t", "[s]", "k=v", "---", "GET s k"])
    assert out == ["v"]

    # Comment lines skipped
    out = process_lines([";c", "#c", "  ; c", "[s]", "k=v", "---", "GET s k"])
    assert out == ["v"]

    # Section name trimmed
    out = process_lines(["[  s  ]", "k=v", "---", "GET s k"])
    assert out == ["v"]

    # Invalid section name
    out = process_lines(["[a b]"])
    assert out == ["ERR 1"]

    # Empty section name invalid
    out = process_lines(["[]"])
    assert out == ["ERR 1"]

    # Invalid key name
    out = process_lines(["[s]", "a b=1"])
    assert out == ["ERR 2"]

    # Empty key invalid
    out = process_lines(["[s]", "=1"])
    assert out == ["ERR 2"]

    # Value with multiple equals
    out = process_lines(["[s]", "k=a=b=c", "---", "GET s k"])
    assert out == ["a=b=c"]

    # Empty value
    out = process_lines(["[s]", "k=", "---", "GET s k"])
    assert out == [""]

    # Value trimmed
    out = process_lines(["[s]", "k=  hi  ", "---", "GET s k"])
    assert out == ["hi"]

    # Repeated section continues
    out = process_lines(["[s]", "a=1", "[s]", "b=2", "---", "KEYS s", "GET s a", "GET s b"])
    assert out == ["a b", "1", "2"]

    # Repeated key replaces
    out = process_lines(["[s]", "a=1", "a=2", "---", "GET s a"])
    assert out == ["2"]

    # KEYS sorted by byte value
    out = process_lines(["[s]", "b=1", "a=2", "Z=3", "---", "KEYS s"])
    assert out == ["Z a b"]

    # KEYS missing
    out = process_lines(["[s]", "a=1", "---", "KEYS t"])
    assert out == ["MISSING"]

    # KEYS empty section
    out = process_lines(["[s]", "[t]", "x=1", "---", "KEYS s"])
    assert out == ["(none)"]

    # GET missing section
    out = process_lines(["[s]", "a=1", "---", "GET t a"])
    assert out == ["MISSING"]

    # GET missing key
    out = process_lines(["[s]", "a=1", "---", "GET s b"])
    assert out == ["MISSING"]

    # Valid name chars
    out = process_lines(["[A-Z_a.z-9]", "K.E-Y_0=1", "---", "GET A-Z_a.z-9 K.E-Y_0"])
    assert out == ["1"]

    # No separator: valid config prints nothing
    out = process_lines(["[s]", "a=1"])
    assert out == []

    # Error line number counts all lines
    out = process_lines(["", ";c", "[s]", "a=1", "bad line"])
    assert out == ["ERR 5"]

    # Line starting with [ but not ending with ]
    out = process_lines(["[abc"])
    assert out == ["ERR 1"]

    # Header with trailing junk
    out = process_lines(["[abc] x"])
    assert out == ["ERR 1"]

    # Empty value then GET prints empty line
    out = process_lines(["[s]", "k=", "---", "GET s k"])
    assert out == [""]

    # Whitespace around key
    out = process_lines(["[s]", "  k  =  v  ", "---", "GET s k"])
    assert out == ["v"]


def main():
    data = sys.stdin.read()
    lines = data.split("\n")
    # If input ends with newline, last element is empty string; keep as empty line
    # But a trailing newline shouldn't create an extra empty line beyond what's intended.
    # Standard: splitlines handles this better for line counting.
    lines = data.splitlines()
    out = process_lines(lines)
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
