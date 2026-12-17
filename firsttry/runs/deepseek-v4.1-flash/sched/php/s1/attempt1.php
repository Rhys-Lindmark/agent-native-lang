<?php

/**
 * Priority scheduler simulation.
 * Reads commands from stdin, writes results to stdout.
 */

final class Scheduler
{
    /**
     * @var array<string, array{priority:int, seq:int}> name => [priority, seq]
     */
    private array $waiting = [];

    /**
     * @var SplPriorityQueue<int, string> max-heap on priority, ties broken by seq (min seq first)
     */
    private SplPriorityQueue $heap;

    /**
     * @var array<string, int> name => seq assigned when it became eligible
     */
    private array $seqOf = [];

    private int $nextSeq = 0;

    public function __construct()
    {
        $this->heap = new SplPriorityQueue();
        // Higher priority first; for equal priority, lower seq first.
        // SplPriorityQueue compares priority with compare(); we encode combined key.
        $this->heap->setExtractFlags(SplPriorityQueue::EXTR_BOTH);
    }

    /**
     * Encode (priority, seq) into a single comparable value.
     * We want: max priority wins; for equal priority, min seq wins.
     * Since seq fits in int and priority can be up to ~1e9 + 2e9*20000 ~ 4e13,
     * we can't simply combine into a 64-bit int reliably with negative priorities.
     * Instead, use a custom comparator via a wrapper class? SplPriorityQueue only
     * supports int/float/string priorities compared with standard comparison.
     *
     * Alternative: use arrays and a manual binary heap. Let's do that for correctness.
     */
    // We'll replace SplPriorityQueue with a manual binary heap below.
}

/**
 * Manual binary heap where each node is [priority, seq, name].
 * Comparison: higher priority first; if equal, lower seq first.
 */
final class TaskHeap
{
    /** @var array<int, array{0:int,1:int,2:string}> */
    private array $data = [];

    private function less(array $a, array $b): bool
    {
        // returns true if $a should come before $b (higher priority)
        if ($a[0] !== $b[0]) {
            return $a[0] > $b[0];
        }
        return $a[1] < $b[1];
    }

    private function swap(int $i, int $j): void
    {
        $tmp = $this->data[$i];
        $this->data[$i] = $this->data[$j];
        $this->data[$j] = $tmp;
    }

    private function siftUp(int $i): void
    {
        while ($i > 0) {
            $parent = ($i - 1) >> 1;
            if ($this->less($this->data[$i], $this->data[$parent])) {
                $this->swap($i, $parent);
                $i = $parent;
            } else {
                break;
            }
        }
    }

    private function siftDown(int $i): void
    {
        $n = count($this->data);
        while (true) {
            $left = 2 * $i + 1;
            $right = 2 * $i + 2;
            $best = $i;
            if ($left < $n && $this->less($this->data[$left], $this->data[$best])) {
                $best = $left;
            }
            if ($right < $n && $this->less($this->data[$right], $this->data[$best])) {
                $best = $right;
            }
            if ($best === $i) {
                break;
            }
            $this->swap($i, $best);
            $i = $best;
        }
    }

    public function push(int $priority, int $seq, string $name): void
    {
        $this->data[] = [$priority, $seq, $name];
        $this->siftUp(count($this->data) - 1);
    }

    public function isEmpty(): bool
    {
        return count($this->data) === 0;
    }

    /** @return array{0:int,1:int,2:string}|null */
    public function peek(): ?array
    {
        return $this->data[0] ?? null;
    }

    /** @return array{0:int,1:int,2:string}|null */
    public function pop(): ?array
    {
        if (count($this->data) === 0) {
            return null;
        }
        $top = $this->data[0];
        $last = array_pop($this->data);
        if (count($this->data) > 0) {
            $this->data[0] = $last;
            $this->siftDown(0);
        }
        return $top;
    }
}

/**
 * Scheduler using manual heap.
 */
final class SchedulerImpl
{
    /** @var array<string, array{priority:int, seq:int}> */
    private array $waiting = [];

    private TaskHeap $heap;

    private int $nextSeq = 0;

    public function __construct()
    {
        $this->heap = new TaskHeap();
    }

    private function addToHeap(string $name, int $priority): void
    {
        $seq = $this->nextSeq++;
        $this->waiting[$name] = ['priority' => $priority, 'seq' => $seq];
        $this->heap->push($priority, $seq, $name);
    }

    public function add(string $name, int $priority): string
    {
        if (isset($this->waiting[$name])) {
            return 'ERR';
        }
        $this->addToHeap($name, $priority);
        return 'OK';
    }

    public function run(): string
    {
        while (!$this->heap->isEmpty()) {
            $top = $this->heap->pop();
            $name = $top[2];
            if (isset($this->waiting[$name])
                && $this->waiting[$name]['priority'] === $top[0]
                && $this->waiting[$name]['seq'] === $top[1]
            ) {
                unset($this->waiting[$name]);
                return $name;
            }
            // stale entry, skip
        }
        return 'IDLE';
    }

    public function peek(): string
    {
        while (!$this->heap->isEmpty()) {
            $top = $this->heap->peek();
            $name = $top[2];
            if (isset($this->waiting[$name])
                && $this->waiting[$name]['priority'] === $top[0]
                && $this->waiting[$name]['seq'] === $top[1]
            ) {
                return $name;
            }
            $this->heap->pop();
        }
        return 'IDLE';
    }

    public function boost(string $name, int $d): string
    {
        if (!isset($this->waiting[$name])) {
            return 'ERR';
        }
        $newPriority = $this->waiting[$name]['priority'] + $d;
        // Remove old entry logically (lazy deletion)
        unset($this->waiting[$name]);
        $this->addToHeap($name, $newPriority);
        return 'OK';
    }

    public function count(): string
    {
        return (string) count($this->waiting);
    }
}

$scheduler = new SchedulerImpl();

$stdin = fopen('php://stdin', 'r');
$stdout = fopen('php://stdout', 'w');

while (($line = fgets($stdin)) !== false) {
    $line = rtrim($line, "\r\n");
    if ($line === '') {
        continue;
    }
    $parts = explode(' ', $line);
    $cmd = $parts[0];
    switch ($cmd) {
        case 'ADD':
            $name = $parts[1];
            $p = (int) $parts[2];
            fwrite($stdout, $scheduler->add($name, $p) . "\n");
            break;
        case 'RUN':
            fwrite($stdout, $scheduler->run() . "\n");
            break;
        case 'PEEK':
            fwrite($stdout, $scheduler->peek() . "\n");
            break;
        case 'BOOST':
            $name = $parts[1];
            $d = (int) $parts[2];
            fwrite($stdout, $scheduler->boost($name, $d) . "\n");
            break;
        case 'COUNT':
            fwrite($stdout, $scheduler->count() . "\n");
            break;
    }
}

exit(0);
