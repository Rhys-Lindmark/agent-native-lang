<?php

$accounts = [];

function isPositiveInt(string $s): bool {
    if ($s === '') return false;
    if (!preg_match('/^[+]?\d+$/', $s)) return false;
    $v = (int)$s;
    return $v > 0;
}

$stdin = fopen('php://stdin', 'r');
while (($line = fgets($stdin)) !== false) {
    $line = rtrim($line, "\r\n");
    if (trim($line) === '') continue;
    $parts = preg_split('/\s+/', trim($line));
    $cmd = strtoupper($parts[0] ?? '');

    switch ($cmd) {
        case 'OPEN':
            $name = $parts[1] ?? '';
            if (isset($accounts[$name])) {
                echo "ERR exists\n";
            } else {
                $accounts[$name] = 0;
                echo "OK\n";
            }
            break;

        case 'DEPOSIT':
            $name = $parts[1] ?? '';
            $amt = $parts[2] ?? '';
            if (!isset($accounts[$name])) {
                echo "ERR unknown\n";
            } elseif (!isPositiveInt($amt)) {
                echo "ERR amount\n";
            } else {
                $accounts[$name] += (int)$amt;
                echo "OK\n";
            }
            break;

        case 'WITHDRAW':
            $name = $parts[1] ?? '';
            $amt = $parts[2] ?? '';
            if (!isset($accounts[$name])) {
                echo "ERR unknown\n";
            } elseif (!isPositiveInt($amt)) {
                echo "ERR amount\n";
            } elseif ((int)$amt > $accounts[$name]) {
                echo "ERR insufficient\n";
            } else {
                $accounts[$name] -= (int)$amt;
                echo "OK\n";
            }
            break;

        case 'TRANSFER':
            $from = $parts[1] ?? '';
            $to = $parts[2] ?? '';
            $amt = $parts[3] ?? '';
            if (!isset($accounts[$from]) || !isset($accounts[$to])) {
                echo "ERR unknown\n";
            } elseif ($from === $to) {
                echo "ERR self\n";
            } elseif (!isPositiveInt($amt)) {
                echo "ERR amount\n";
            } elseif ((int)$amt > $accounts[$from]) {
                echo "ERR insufficient\n";
            } else {
                $accounts[$from] -= (int)$amt;
                $accounts[$to] += (int)$amt;
                echo "OK\n";
            }
            break;

        case 'BALANCE':
            $name = $parts[1] ?? '';
            if (!isset($accounts[$name])) {
                echo "ERR unknown\n";
            } else {
                echo $accounts[$name] . "\n";
            }
            break;

        default:
            // Unknown command: no rule specified; do nothing.
            break;
    }
}

$total = array_sum($accounts);
echo "TOTAL $total\n";
exit(0);
