import sys
import heapq


def main():
    heap = []
    waiting = {}  # name -> (priority, seq)
    counter = 0
    out = []

    for raw in sys.stdin:
        line = raw.strip()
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
                counter += 1
                waiting[name] = (p, counter)
                heapq.heappush(heap, (-p, counter, name))
                out.append('OK')
        elif cmd == 'RUN':
            while heap:
                negp, seq, name = heap[0]
                if name in waiting and waiting[name] == (-negp, seq):
                    break
                heapq.heappop(heap)
            if not heap:
                out.append('IDLE')
            else:
                _, _, name = heapq.heappop(heap)
                del waiting[name]
                out.append(name)
        elif cmd == 'PEEK':
            while heap:
                negp, seq, name = heap[0]
                if name in waiting and waiting[name] == (-negp, seq):
                    break
                heapq.heappop(heap)
            if not heap:
                out.append('IDLE')
            else:
                out.append(heap[0][2])
        elif cmd == 'BOOST':
            name = parts[1]
            d = int(parts[2])
            if name not in waiting:
                out.append('ERR')
            else:
                oldp, _ = waiting[name]
                counter += 1
                newp = oldp + d
                waiting[name] = (newp, counter)
                heapq.heappush(heap, (-newp, counter, name))
                out.append('OK')
        elif cmd == 'COUNT':
            out.append(str(len(waiting)))

    sys.stdout.write('\n'.join(out) + ('\n' if out else ''))


if __name__ == '__main__':
    main()
