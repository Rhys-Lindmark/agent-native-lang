import sys


def is_valid_name(name):
    if not name:
        return False
    for ch in name:
        if not (ch.isascii() and (ch.isalnum() or ch in "_.-")):
            return False
    return True


def parse_config(lines):
    """Return (sections, error_line). sections is dict name -> dict key->value.
    error_line is 1-based line number of first invalid line, or None."""
    sections = {}
    order = []  # not strictly needed but keeps deterministic
    current = None
    for idx, raw in enumerate(lines, start=1):
        line = raw.strip(" \t")
        if line == "":
            continue
        if line[0] == ";" or line[0] == "#":
            continue
        if line[0] == "[" and line[-1] == "]" and len(line) >= 2:
            name = line[1:-1].strip(" \t")
            if not is_valid_name(name):
                return sections, idx
            if name not in sections:
                sections[name] = {}
                order.append(name)
            current = name
            continue
        if "=" in line:
            if current is None:
                return sections, idx
            key, _, value = line.partition("=")
            key = key.strip(" \t")
            value = value.strip(" \t")
            if not is_valid_name(key):
                return sections, idx
            sections[current][key] = value
            continue
        return sections, idx
    return sections, None


def run(lines):
    """Process the full input lines; return output string (may be empty)."""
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
        return "ERR %d\n" % err

    out = []
    for q in query_lines:
        q = q.rstrip("\n")
        parts = q.split(" ")
        if parts[0] == "GET":
            sec, key = parts[1], parts[2]
            if sec in sections and key in sections[sec]:
                out.append(sections[sec][key])
            else:
                out.append("MISSING")
        elif parts[0] == "KEYS":
            sec = parts[1]
            if sec in sections:
                keys = sorted(sections[sec].keys())
                if keys:
                    out.append(" ".join(keys))
                else:
                    out.append("(none)")
            else:
                out.append("MISSING")
    if not out:
        return ""
    return "\n".join(out) + "\n"


def selftest():
    # Basic example
    inp = [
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
    ]
    assert run(inp) == "6543\nhost port\nMISSING\n"

    # Error example
    assert run(["[a]", "key value"]) == "ERR 2\n"

    # Empty value
    assert run(["[a]", "k=", "---", "GET a k"]) == "\n"

    # Missing section / key
    assert run(["[a]", "k=v", "---", "GET a z", "KEYS z"]) == "MISSING\nMISSING\n"

    # Empty section KEYS
    assert run(["[a]", "---", "KEYS a"]) == "(none)\n"

    # Name validation
    assert run(["[a b]"]) == "ERR 1\n"
    assert run(["[a]", "k k=v"]) == "ERR 2\n"
    assert run(["[a]", "=v"]) == "ERR 2\n"
    assert run(["[a]", "k=v"]) == ""  # valid, no queries

    # Entry before section
    assert run(["k=v"]) == "ERR 1\n"
    assert run(["x", "k=v"]) == "ERR 1\n"

    # Comment before section is fine
    assert run(["; c", "# c", "[a]", "k=v", "---", "GET a k"]) == "v\n"

    # Whitespace-only line skipped
    assert run(["   ", "\t", "[a]", "k=v", "---", "GET a k"]) == "v\n"

    # Value with '='
    assert run(["[a]", "k=a=b=c", "---", "GET a k"]) == "a=b=c\n"

    # Repeated section merge, repeated key replace
    assert run(["[a]", "x=1", "y=2", "[a]", "x=3", "---", "KEYS a", "GET a x"]) == "x y\n3\n"

    # Keys sorted by byte value
    assert run(["[a]", "b=1", "A=2", "a=3", "---", "KEYS a"]) == "A a b\n"

    # Section name trimmed
    assert run(["[ a ]", "k=v", "---", "GET a k"]) == "v\n"

    # Key/value trimmed
    assert run(["[a]", "  k  =  v  ", "---", "GET a k"]) == "v\n"

    # Valid names with allowed chars
    assert run(["[A_z.0-9]", "K_1.2-3=v", "---", "GET A_z.0-9 K_1.2-3"]) == "v\n"

    # Invalid section name char
    assert run(["[a$]"]) == "ERR 1\n"

    # Error line number counts all lines including comments/blanks
    assert run(["; c", "", "[a]", "bad line"]) == "ERR 4\n"

    # No separator, valid config -> no output
    assert run(["[a]", "k=v"]) == ""

    # No separator, invalid config -> error
    assert run(["[a]", "bad"]) == "ERR 2\n"

    # Empty input
    assert run([]) == ""

    # "---" as first line: empty config, then queries
    assert run(["---", "KEYS a"]) == "MISSING\n"

    # Header with empty name invalid
    assert run(["[]"]) == "ERR 1\n"

    # Header extra brackets: "[a]b" is not a header, no '=' -> invalid
    assert run(["[a]b"]) == "ERR 1\n"

    # Section with key then error later
    assert run(["[a]", "k=v", "bad"]) == "ERR 3\n"


if __name__ == "__main__":
    data = sys.stdin.read()
    lines = data.split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    out = run(lines)
    sys.stdout.write(out)
