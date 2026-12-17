import sys
from collections import OrderedDict


def solve(lines):
    """
    Process LRU cache commands.
    lines: iterable of strings (input lines).
    Returns list of output strings (GET results).
    """
    it = iter(lines)
    try:
        capacity_line = next(it)
    except StopIteration:
        return []
    capacity = int(capacity_line.strip())
    cache = OrderedDict()
    output = []
    for line in it:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        if not parts:
            continue
        cmd = parts[0]
        if cmd == "GET":
            k = parts[1]
            if k in cache:
                v = cache[k]
                cache.move_to_end(k)
                output.append(str(v))
            else:
                output.append("-1")
        elif cmd == "PUT":
            k = parts[1]
            v = parts[2]
            if capacity == 0:
                continue
            if k in cache:
                cache[k] = v
                cache.move_to_end(k)
            else:
                cache[k] = v
                if len(cache) > capacity:
                    cache.popitem(last=False)
        else:
            raise ValueError(f"Unknown command: {cmd}")
    return output


def selftest():
    # Rule: basic example
    inp = [
        "2",
        "PUT a 1",
        "PUT b 2",
        "GET a",
        "PUT c 3",
        "GET b",
        "GET c",
    ]
    assert solve(inp) == ["1", "-1", "3"]

    # Rule: GET miss returns -1
    assert solve(["2", "GET x"]) == ["-1"]

    # Rule: PUT overwrites value
    assert solve(["2", "PUT a 1", "PUT a 2", "GET a"]) == ["2"]

    # Rule: hit makes key most recently used (evicts LRU)
    # capacity 2: put a, put b, get a (a is MRU), put c -> evicts b
    assert solve(["2", "PUT a 1", "PUT b 2", "GET a", "PUT c 3", "GET b", "GET a", "GET c"]) == [
        "1",
        "-1",
        "1",
        "3",
    ]

    # Rule: PUT makes key most recently used (even if overwriting)
    # capacity 2: put a, put b, put a 9 (a is MRU now), put c -> evicts b
    assert solve(["2", "PUT a 1", "PUT b 2", "PUT a 9", "PUT c 3", "GET b", "GET a", "GET c"]) == [
        "-1",
        "9",
        "3",
    ]

    # Rule: capacity 0 stores nothing
    assert solve(["0", "PUT a 1", "GET a", "PUT b 2", "GET b"]) == ["-1", "-1"]

    # Rule: capacity 1 eviction
    assert solve(["1", "PUT a 1", "PUT b 2", "GET a", "GET b"]) == ["-1", "2"]

    # Rule: capacity 1 overwrite keeps single key
    assert solve(["1", "PUT a 1", "PUT a 2", "GET a"]) == ["2"]

    # Rule: multiple evictions
    assert solve(
        [
            "2",
            "PUT a 1",
            "PUT b 2",
            "PUT c 3",
            "GET a",
            "GET b",
            "GET c",
        ]
    ) == ["-1", "2", "3"]

    # Rule: GET on empty cache
    assert solve(["5", "GET a", "GET b"]) == ["-1", "-1"]

    # Rule: empty input (only capacity line)
    assert solve(["3"]) == []

    # Rule: no input at all
    assert solve([]) == []


def main():
    data = sys.stdin.read().splitlines()
    out = solve(data)
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
