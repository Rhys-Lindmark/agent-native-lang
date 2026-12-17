import sys
import heapq

def main():
    input_data = sys.stdin.read().splitlines()
    tasks = {}  # name -> (priority, seq)
    heap = []  # (-priority, seq, name)
    seq_counter = 0
    out_lines = []

    for line in input_data:
        if not line.strip():
            continue
        parts = line.split()
        cmd = parts[0]

        if cmd == "ADD":
            name = parts[1]
            p = int(parts[2])
            if name in tasks:
                out_lines.append("ERR")
            else:
                seq_counter += 1
                tasks[name] = (p, seq_counter)
                heapq.heappush(heap, (-p, seq_counter, name))
                out_lines.append("OK")

        elif cmd == "RUN":
            # clean heap top
            while heap:
                negp, seq, name = heap[0]
                if name in tasks and tasks[name][1] == seq and tasks[name][0] == -negp:
                    break
                else:
                    heapq.heappop(heap)
            if not heap:
                out_lines.append("IDLE")
            else:
                negp, seq, name = heapq.heappop(heap)
                del tasks[name]
                out_lines.append(name)

        elif cmd == "PEEK":
            while heap:
                negp, seq, name = heap[0]
                if name in tasks and tasks[name][1] == seq and tasks[name][0] == -negp:
                    break
                else:
                    heapq.heappop(heap)
            if not heap:
                out_lines.append("IDLE")
            else:
                out_lines.append(heap[0][2])

        elif cmd == "BOOST":
            name = parts[1]
            d = int(parts[2])
            if name not in tasks:
                out_lines.append("ERR")
            else:
                old_p, _ = tasks[name]
                seq_counter += 1
                new_p = old_p + d
                tasks[name] = (new_p, seq_counter)
                heapq.heappush(heap, (-new_p, seq_counter, name))
                out_lines.append("OK")

        elif cmd == "COUNT":
            out_lines.append(str(len(tasks)))

    sys.stdout.write("\n".join(out_lines))

if __name__ == "__main__":
    main()
