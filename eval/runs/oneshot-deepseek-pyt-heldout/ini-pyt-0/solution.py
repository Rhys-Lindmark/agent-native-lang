import sys

NAME_CHARS = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_.-")

def is_valid_name(s: str) -> bool:
    if len(s) == 0:
        return False
    return all(c in NAME_CHARS for c in s)

def parse_config(lines):
    """
    lines: list of raw config lines (without trailing newline ideally, but we strip \n)
    Returns (sections, error_line) where sections is dict section->dict key->value,
    error_line is 1-based line number or None.
    """
    sections = {}
    current = None
    for i, raw in enumerate(lines, start=1):
        # remove trailing newline characters only
        line = raw.rstrip("\r\n")
        stripped = line.strip(" \t")
        if stripped == "":
            continue
        if stripped[0] in ";#":
            continue
        if stripped.startswith("[") and stripped.endswith("]"):
            name = stripped[1:-1].strip(" \t")
            if not is_valid_name(name):
                return None, i
            if name not in sections:
                sections[name] = {}
            current = name
            continue
        if "=" in stripped:
            if current is None:
                return None, i
            key, value = stripped.split("=", 1)
            key = key.strip(" \t")
            value = value.strip(" \t")
            if not is_valid_name(key):
                return None, i
            sections[current][key] = value
            continue
        return None, i
    return sections, None

def process_input(data: str):
    # split into lines preserving order; final trailing newline shouldn't create extra line
    all_lines = data.split("\n")
    # If data ends with \n, split gives trailing empty string; that's not a real line
    if all_lines and all_lines[-1] == "" and data.endswith("\n"):
        all_lines = all_lines[:-1]
    # But if data is empty, all_lines = [''] -> treat as empty input (no lines)
    if data == "":
        all_lines = []

    # find '---' line exactly
    sep_index = None
    for idx, ln in enumerate(all_lines):
        if ln == "---":
            sep_index = idx
            break

    if sep_index is None:
        config_lines = all_lines
        query_lines = []
    else:
        config_lines = all_lines[:sep_index]
        query_lines = all_lines[sep_index+1:]

    sections, err = parse_config(config_lines)
    out = []
    if err is not None:
        out.append(f"ERR {err}")
        return "\n".join(out) + ("\n" if out else "")

    # if no separator, no queries, print nothing
    if sep_index is None:
        return ""

    for q in query_lines:
        if q == "":
            # well-formed queries always have tokens; but an empty line could appear?
            # Task says query lines are well-formed, tokens separated by one space.
            # We'll treat empty as no-op? Better: assume not present. But be safe: skip.
            continue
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
                if not keys:
                    out.append("(none)")
                else:
                    out.append(" ".join(keys))
            else:
                out.append("MISSING")
    return "\n".join(out) + ("\n" if out else "")

def selftest():
    # Rule: skip empty/whitespace lines
    s, e = parse_config(["", "   ", "\t"])
    assert e is None and s == {}

    # Rule: comments skipped
    s, e = parse_config(["; comment", "  # comment", "[a]", "k=v"])
    assert e is None and s == {"a": {"k": "v"}}

    # Rule: section header trimmed name
    s, e = parse_config(["[  sec  ]"])
    assert e is None and "sec" in s

    # Rule: entry value may be empty
    s, e = parse_config(["[a]", "k="])
    assert e is None and s["a"]["k"] == ""

    # Rule: value may contain '='
    s, e = parse_config(["[a]", "k=v=w"])
    assert e is None and s["a"]["k"] == "v=w"

    # Rule: key trimmed
    s, e = parse_config(["[a]", "  k  =  v  "])
    assert e is None and s["a"]["k"] == "v"

    # Rule: invalid name in section
    s, e = parse_config(["[bad name]"])
    assert e == 1

    # Rule: invalid name in key
    s, e = parse_config(["[a]", "bad key=1"])
    assert e == 2

    # Rule: entry before section
    s, e = parse_config(["k=v"])
    assert e == 1

    # Rule: invalid line (no '=' and not header/comment/blank)
    s, e = parse_config(["[a]", "not an entry"])
    assert e == 2

    # Rule: repeated section continues same section
    s, e = parse_config(["[a]", "x=1", "[a]", "y=2"])
    assert e is None and s == {"a": {"x": "1", "y": "2"}}

    # Rule: repeated key replaces
    s, e = parse_config(["[a]", "x=1", "x=2"])
    assert e is None and s["a"]["x"] == "2"

    # Rule: error line number counts all input lines
    s, e = parse_config(["; c", "", "[a]", "bad line"])
    assert e == 4

    # Rule: GET existing
    out = process_input("[a]\nk=v\n---\nGET a k\n")
    assert out == "v\n"

    # Rule: GET missing section
    out = process_input("[a]\nk=v\n---\nGET b k\n")
    assert out == "MISSING\n"

    # Rule: GET missing key
    out = process_input("[a]\nk=v\n---\nGET a z\n")
    assert out == "MISSING\n"

    # Rule: GET empty value prints empty line
    out = process_input("[a]\nk=\n---\nGET a k\n")
    assert out == "\n"

    # Rule: KEYS sorted by byte value
    out = process_input("[a]\nz=1\na=2\nm=3\n---\nKEYS a\n")
    assert out == "a m z\n"

    # Rule: KEYS missing section
    out = process_input("[a]\nk=v\n---\nKEYS b\n")
    assert out == "MISSING\n"

    # Rule: KEYS empty section prints (none)
    out = process_input("[a]\n---\nKEYS a\n")
    assert out == "(none)\n"

    # Rule: no separator means no queries and no output if valid
    out = process_input("[a]\nk=v\n")
    assert out == ""

    # Rule: invalid config prints only ERR
    out = process_input("[a]\nbad line\n---\nGET a k\n")
    assert out == "ERR 2\n"

    # Rule: separator found even if later lines look like config
    out = process_input("[a]\nk=v\n---\nGET a k\n")
    assert out == "v\n"

    # Rule: names allow A-Z a-z 0-9 _ . -
    s, e = parse_config(["[A_z.-09]"])
    assert e is None and "A_z.-09" in s

    # Rule: multiple '=' in value keeps all after first
    s, e = parse_config(["[a]", "k==v=="])
    assert e is None and s["a"]["k"] == "=v=="

    # Rule: comment after leading whitespace
    s, e = parse_config(["   ; hi", "\t# there", "[a]"])
    assert e is None and "a" in s

if __name__ == "__main__":
    selftest()
    data = sys.stdin.read()
    sys.stdout.write(process_input(data))
