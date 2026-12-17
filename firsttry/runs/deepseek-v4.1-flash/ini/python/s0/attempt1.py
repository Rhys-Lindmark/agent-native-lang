import sys

def valid_name(s: str) -> bool:
    if not s:
        return False
    for ch in s:
        if not (ch.isalnum() and ch.isascii() or ch in "_.-"):
            return False
    return True

def main():
    lines = sys.stdin.read().splitlines()
    sections = {}
    current = None
    err = None
    query_start = None

    for i, raw in enumerate(lines):
        if raw == "---":
            query_start = i + 1
            break
        line = raw.strip()
        if line == "":
            continue
        if line[0] in ";#":
            continue
        if line.startswith("[") and line.endswith("]"):
            name = line[1:-1].strip()
            if not valid_name(name):
                err = i + 1
                break
            if name not in sections:
                sections[name] = {}
            current = name
            continue
        if "=" in line:
            if current is None:
                err = i + 1
                break
            key, _, value = line.partition("=")
            key = key.strip()
            value = value.strip()
            if not valid_name(key):
                err = i + 1
                break
            sections[current][key] = value
            continue
        err = i + 1
        break

    if err is not None:
        sys.stdout.write(f"ERR {err}\n")
        return

    if query_start is None:
        return

    out = []
    for raw in lines[query_start:]:
        parts = raw.split(" ")
        cmd = parts[0]
        if cmd == "GET":
            sec, key = parts[1], parts[2]
            if sec in sections and key in sections[sec]:
                out.append(sections[sec][key])
            else:
                out.append("MISSING")
        elif cmd == "KEYS":
            sec = parts[1]
            if sec not in sections:
                out.append("MISSING")
            else:
                keys = sorted(sections[sec].keys(), key=lambda k: k.encode())
                if keys:
                    out.append(" ".join(keys))
                else:
                    out.append("(none)")
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")

main()
