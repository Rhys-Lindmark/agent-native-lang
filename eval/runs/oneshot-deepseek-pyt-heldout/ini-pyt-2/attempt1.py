import sys

ALLOWED = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_.-")


def valid_name(name: str) -> bool:
    if not name:
        return False
    return all(c in ALLOWED for c in name)


def parse_config(lines):
    """Parse config lines. Return (sections, error_line_number_or_None).

    sections: dict section_name -> dict key -> value (insertion order preserved)
    """
    sections = {}
    current = None
    for idx, raw in enumerate(lines, 1):
        stripped = raw.strip()
        if stripped == "":
            continue
        if stripped[0] in (";", "#"):
            continue
        if stripped.startswith("[") and stripped.endswith("]"):
            name = stripped[1:-1].strip()
            if not valid_name(name):
                return sections, idx
            if name not in sections:
                sections[name] = {}
            current = name
            continue
        if "=" in stripped:
            if current is None:
                return sections, idx
            key, _, value = stripped.partition("=")
            key = key.strip()
            value = value.strip()
            if not valid_name(key):
                return sections, idx
            sections[current][key] = value
            continue
        return sections, idx
    return sections, None


def run_queries(sections, query_lines):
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


def process(lines):
    """Process all input lines, return list of output lines."""
    sep_index = None
    for i, line in enumerate(lines):
        if line.rstrip("\n") == "---":
            sep_index = i
            break
    if sep_index is None:
        config_lines = lines
        query_lines = []
    else:
        config_lines = lines[:sep_index]
        query_lines = [l.rstrip("\n") for l in lines[sep_index + 1:]]
    sections, err = parse_config(config_lines)
    if err is not None:
        return ["ERR %d" % err]
    return run_queries(sections, query_lines)


def selftest():
    # Basic parsing and queries
    lines = ["[db]", "host = localhost", "port=5432", "; comment",
             "[db]", "port = 6543", "---", "GET db port", "KEYS db",
             "GET web host"]
    assert process(lines) == ["6543", "host port", "MISSING"]

    # Invalid entry line
    assert process(["[a]", "key value"]) == ["ERR 2"]

    # Empty value -> empty line
    assert process(["[a]", "k=", "---", "GET a k"]) == [""]

    # Value containing '='
    assert process(["[a]", "k = x=y=z", "---", "GET a k"]) == ["x=y=z"]

    # Entry before section
    assert process(["k=v"]) == ["ERR 1"]

    # Invalid section name
    assert process(["[a b]"]) == ["ERR 1"]

    # Invalid key name
    assert process(["[a]", "k k=v"]) == ["ERR 2"]

    # Empty section name invalid
    assert process(["[]"]) == ["ERR 1"]

    # Whitespace-only and comment lines skipped, line numbers count all lines
    assert process(["", "   ", "# c", "; c", "bad line"]) == ["ERR 5"]

    # KEYS on empty section
    assert process(["[a]", "---", "KEYS a"]) == ["(none)"]

    # KEYS missing section
    assert process(["[a]", "k=v", "---", "KEYS b"]) == ["MISSING"]

    # Repeated key replaces value
    assert process(["[a]", "k=1", "k=2", "---", "GET a k"]) == ["2"]

    # Repeated section continues same
    assert process(["[a]", "k=1", "[a]", "j=2", "---", "KEYS a"]) == ["j k"]

    # KEYS sorted by byte value
    assert process(["[a]", "b=1", "A=2", "_=3", "---", "KEYS a"]) == ["A _ b"]

    # No separator: valid config prints nothing
    assert process(["[a]", "k=v"]) == []

    # No separator: invalid config prints error
    assert process(["[a]", "=v"]) == ["ERR 2"]

    # Section name trimmed
    assert process(["[  a  ]", "k=v", "---", "GET a k"]) == ["v"]

    # Key trimmed
    assert process(["[a]", "  k  =  v  ", "---", "GET a k"]) == ["v"]

    # Comment detection after leading whitespace
    assert process(["   ; comment", "   # comment", "[a]", "---", "KEYS a"]) == ["(none)"]

    # Header not ending with ] is invalid
    assert process(["[a"]) == ["ERR 1"]

    # '---' only acts as separator if exact
    assert process(["[a]", "--- ", "k=v", "GET a k"]) == ["ERR 2"]

    # valid_name checks
    assert valid_name("abc") and valid_name("A_1.-") and not valid_name("")
    assert not valid_name("a b") and not valid_name("a=b")


def main():
    data = sys.stdin.read()
    lines = data.splitlines()
    out = process(lines)
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
