import sys
import heapq


def solve(lines):
    # waiting: name -> (priority, seq)
    waiting = {}
    # heap entries: (-priority, seq, name)
    heap = []
    # global monotonically increasing sequence number for eligibility ordering
    seq_counter = 0
    out = []

    def push(name, priority, seq):
        heapq.heappush(heap, (-priority, seq, name))

    def clean_top():
        # discard stale heap entries
        while heap:
            negp, seq, name = heap[0]
            if name not in waiting:
                heapq.heappop(heap)
                continue
            w_priority, w_seq = waiting[name]
            if w_seq != seq or w_priority != -negp:
                heapq.heappop(heap)
                continue
            return (negp, seq, name)
        return None

    for line in lines:
        line = line.strip()
        if not line:
            continue
        parts = line.split(' ')
        cmd = parts[0]
        if cmd == 'ADD':
            name = parts[1]
            p = int(parts[2])
            if name in waiting:
                out.append('ERR')
            else:
                seq_counter += 1
                waiting[name] = (p, seq_counter)
                push(name, p, seq_counter)
                out.append('OK')
        elif cmd == 'RUN':
            top = clean_top()
            if top is None:
                out.append('IDLE')
            else:
                negp, seq, name = top
                heapq.heappop(heap)
                del waiting[name]
                out.append(name)
        elif cmd == 'PEEK':
            top = clean_top()
            if top is None:
                out.append('IDLE')
            else:
                out.append(top[2])
        elif cmd == 'BOOST':
            name = parts[1]
            d = int(parts[2])
            if name not in waiting:
                out.append('ERR')
            else:
                old_p, _old_seq = waiting[name]
                seq_counter += 1
                new_p = old_p + d
                waiting[name] = (new_p, seq_counter)
                push(name, new_p, seq_counter)
                out.append('OK')
        elif cmd == 'COUNT':
            out.append(str(len(waiting)))
        else:
            raise ValueError('unknown command: ' + cmd)

    return out


def selftest():
    # Rule: ADD prints OK, duplicate waiting ADD prints ERR
    assert solve(['ADD a 1', 'ADD a 2']) == ['OK', 'ERR']
    # Rule: RUN highest priority
    assert solve(['ADD a 1', 'ADD b 5', 'RUN']) == ['OK', 'OK', 'b']
    # Rule: RUN tie broken by earliest eligible
    assert solve(['ADD a 5', 'ADD b 5', 'RUN', 'RUN']) == ['OK', 'OK', 'a', 'b']
    # Rule: BOOST makes task eligible now (after all currently waiting for ties)
    assert solve(['ADD a 5', 'ADD b 5', 'BOOST a 0', 'RUN', 'RUN']) == ['OK', 'OK', 'OK', 'b', 'a']
    # Rule: BOOST increases priority
    assert solve(['ADD a 1', 'ADD b 2', 'BOOST a 5', 'RUN']) == ['OK', 'OK', 'OK', 'a']
    # Rule: BOOST on missing name -> ERR
    assert solve(['BOOST zz 1']) == ['ERR']
    # Rule: PEEK does not remove
    assert solve(['ADD a 3', 'PEEK', 'COUNT', 'RUN']) == ['OK', 'a', '1', 'a']
    # Rule: RUN on empty -> IDLE
    assert solve(['RUN']) == ['IDLE']
    # Rule: PEEK on empty -> IDLE
    assert solve(['PEEK']) == ['IDLE']
    # Rule: COUNT
    assert solve(['ADD a 1', 'ADD b 2', 'COUNT']) == ['OK', 'OK', '2']
    # Rule: re-ADD after RUN allowed
    assert solve(['ADD a 1', 'RUN', 'ADD a 2', 'RUN']) == ['OK', 'a', 'OK', 'a']
    # Rule: priorities beyond 32-bit via BOOST
    assert solve(['ADD a 1000000000', 'BOOST a 2000000000', 'BOOST a 2000000000', 'RUN']) == ['OK', 'OK', 'OK', 'a']
    # Rule: negative priorities
    assert solve(['ADD a -5', 'ADD b -10', 'RUN']) == ['OK', 'OK', 'a']
    # Rule: BOOST negative
    assert solve(['ADD a 10', 'ADD b 5', 'BOOST b -3', 'RUN']) == ['OK', 'OK', 'OK', 'a']
    # Rule: empty lines skipped
    assert solve(['', 'ADD a 1', '', 'RUN']) == ['OK', 'a']
    # Example from task
    example_in = [
        'ADD a 5',
        'ADD b 9',
        'ADD c 9',
        'PEEK',
        'BOOST b 0',
        'RUN',
        'RUN',
        'COUNT',
        'BOOST zz 1',
    ]
    assert solve(example_in) == ['OK', 'OK', 'OK', 'b', 'OK', 'c', 'b', '1', 'ERR']


if __name__ == "__main__":
    data = sys.stdin.read().splitlines()
    result = solve(data)
    sys.stdout.write('\n'.join(result))
    if result:
        sys.stdout.write('\n')
