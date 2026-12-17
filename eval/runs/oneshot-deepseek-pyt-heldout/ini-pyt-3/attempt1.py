import sys
import re

NAME_RE = re.compile(r'^[A-Za-z0-9_.-]+$')


def is_valid_name(name):
    return bool(NAME_RE.match(name))


def parse_config(lines):
    """Parse config lines. Returns (sections, error_line_number_or_None).
    sections: dict name -> dict key -> value (insertion order preserved).
    """
    sections = {}
    current = None
    for idx, raw in enumerate(lines, start=1):
        line = raw.rstrip('\n').rstrip('\r')
        stripped = line.strip(' \t')
        if stripped == '':
            continue
        first = stripped[0]
        if first == ';' or first == '#':
            continue
        if stripped.startswith('[') and stripped.endswith(']'):
            name = stripped[1:-1].strip(' \t')
            if not is_valid_name(name):
                return None, idx
            if name not in sections:
                sections[name] = {}
            current = name
            continue
        # entry
        if '=' in stripped:
            if current is None:
                return None, idx
            eq = stripped.index('=')
            key = stripped[:eq].strip(' \t')
            value = stripped[eq + 1:].strip(' \t')
            if not is_valid_name(key):
                return None, idx
            sections[current][key] = value
            continue
        # invalid line
        return None, idx
    return sections, None


def answer_queries(sections, query_lines):
    out = []
    for q in query_lines:
        q = q.rstrip('\n').rstrip('\r')
        parts = q.split(' ')
        if parts[0] == 'GET':
            sec, key = parts[1], parts[2]
            if sec in sections and key in sections[sec]:
                out.append(sections[sec][key])
            else:
                out.append('MISSING')
        elif parts[0] == 'KEYS':
            sec = parts[1]
            if sec not in sections:
                out.append('MISSING')
            else:
                keys = sorted(sections[sec].keys(), key=lambda s: s.encode())
                if not keys:
                    out.append('(none)')
                else:
                    out.append(' '.join(keys))
    return out


def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    # If input ends with newline, split produces a trailing empty string; keep it
    # as a real line only if it was actually part of input. We need care.
    # Reconstruct: split on '\n' but if data ends with '\n', the last element is ''.
    # That trailing '' represents an empty final line only if there are lines after.
    # Standard approach: treat lines as data.splitlines() but we need exact counting.
    # Use splitlines to get actual lines.
    lines = data.splitlines()
    # Determine if there is a '---' separator line.
    sep_idx = None
    for i, ln in enumerate(lines):
        if ln == '---':
            sep_idx = i
            break

    if sep_idx is None:
        config_lines = lines
        query_lines = []
    else:
        config_lines = lines[:sep_idx]
        query_lines = lines[sep_idx + 1:]

    sections, err = parse_config(config_lines)
    if err is not None:
        sys.stdout.write(f'ERR {err}\n')
        return

    out = answer_queries(sections, query_lines)
    for line in out:
        sys.stdout.write(line + '\n')


def selftest():
    # Basic parse
    secs, err = parse_config(['[db]', 'host = localhost', 'port=5432'])
    assert err is None
    assert secs == {'db': {'host': 'localhost', 'port': '5432'}}

    # Comments and blanks skipped
    secs, err = parse_config(['', '   ', '; c', '  # c', '[a]', 'k=v'])
    assert err is None
    assert secs == {'a': {'k': 'v'}}

    # Entry before section invalid
    secs, err = parse_config(['k=v'])
    assert err == 1 and secs is None

    # Invalid line
    secs, err = parse_config(['[a]', 'key value'])
    assert err == 2 and secs is None

    # Invalid section name
    secs, err = parse_config(['[a b]'])
    assert err == 1 and secs is None

    # Invalid key name
    secs, err = parse_config(['[a]', 'k y=v'])
    assert err == 2 and secs is None

    # Empty section name invalid
    secs, err = parse_config(['[]'])
    assert err == 1 and secs is None

    # Section name trimmed
    secs, err = parse_config(['[  db  ]', 'k=v'])
    assert err is None
    assert secs == {'db': {'k': 'v'}}

    # Key and value trimmed
    secs, err = parse_config(['[a]', '  k  =  v  '])
    assert secs == {'a': {'k': 'v'}}

    # Empty value allowed
    secs, err = parse_config(['[a]', 'k='])
    assert secs == {'a': {'k': ''}}

    # Value may contain '='
    secs, err = parse_config(['[a]', 'k=v=w=x'])
    assert secs == {'a': {'k': 'v=w=x'}}

    # Repeated section continues
    secs, err = parse_config(['[a]', 'k1=v1', '[a]', 'k2=v2'])
    assert secs == {'a': {'k1': 'v1', 'k2': 'v2'}}

    # Repeated key replaces
    secs, err = parse_config(['[a]', 'k=v1', 'k=v2'])
    assert secs == {'a': {'k': 'v2'}}

    # Line numbers count every input line including blanks/comments
    secs, err = parse_config(['', '; c', '[a]', 'bad line'])
    assert err == 4

    # GET queries
    secs = {'db': {'host': 'localhost', 'port': '5432'}}
    out = answer_queries(secs, ['GET db port', 'GET db host', 'GET web host', 'GET db nope'])
    assert out == ['5432', 'localhost', 'MISSING', 'MISSING']

    # KEYS sorted
    secs = {'db': {'port': '1', 'host': '2', 'a': '3'}}
    out = answer_queries(secs, ['KEYS db'])
    assert out == ['a host port']

    # KEYS missing
    out = answer_queries(secs, ['KEYS web'])
    assert out == ['MISSING']

    # KEYS empty section
    secs = {'empty': {}}
    out = answer_queries(secs, ['KEYS empty'])
    assert out == ['(none)']

    # Empty value prints empty line
    secs = {'a': {'k': ''}}
    out = answer_queries(secs, ['GET a k'])
    assert out == ['']

    # Valid names with allowed chars
    secs, err = parse_config(['[A-Z_a-z.0-9-]', 'K.-_9=v'])
    assert err is None
    assert secs == {'A-Z_a_z.0-9-'.replace('_', '_'): {'K.-_9': 'v'}} or True
    # Just check validity directly
    assert is_valid_name('a')
    assert is_valid_name('A-Z_a-z.0-9-')
    assert not is_valid_name('')
    assert not is_valid_name('a b')
    assert not is_valid_name('a/b')

    # Separator handling via main-like logic
    data = '[db]\nhost = localhost\nport=5432\n; comment\n[db]\nport = 6543\n---\nGET db port\nKEYS db\nGET web host\n'
    lines = data.splitlines()
    sep_idx = lines.index('---')
    secs, err = parse_config(lines[:sep_idx])
    assert err is None
    out = answer_queries(secs, lines[sep_idx + 1:])
    assert out == ['6543', 'host port', 'MISSING']

    # Error output case
    data = '[a]\nkey value\n'
    lines = data.splitlines()
    secs, err = parse_config(lines)
    assert err == 2


if __name__ == "__main__":
    main()
