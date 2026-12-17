<?php

$accounts = [];

function parseAmount(string $token): ?int {
    if (!preg_match('/^-?\d+$/', $token)) {
        return null;
    }
    $val = (int)$token;
    return $val;
}

$lines = file('php://stdin', FILE_IGNORE_NEW_LINES);
if ($lines === false) {
    $lines = [];
}

foreach ($lines as $line) {
    $line = trim($line);
    if ($line === '') {
        continue;
    }
    $parts = preg_split('/\s+/', $line);
    $cmd = $parts[0];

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
            $amtToken = $parts[2] ?? '';
            if (!isset($accounts[$name])) {
                echo "ERR unknown\n";
                break;
            }
            $amt = parseAmount($amtToken);
            if ($amt === null || $amt <= 0) {
                echo "ERR amount\n";
                break;
            }
            $accounts[$name] += $amt;
            echo "OK\n";
            break;

        case 'WITHDRAW':
            $name = $parts[1] ?? '';
            $amtToken = $parts[2] ?? '';
            if (!isset($accounts[$name])) {
                echo "ERR unknown\n";
                break;
            }
            $amt = parseAmount($amtToken);
            if ($amt === null || $amt <= 0) {
                echo "ERR amount\n";
                break;
            }
            if ($accounts[$name] < $amt) {
                echo "ERR insufficient\n";
                break;
            }
            $accounts[$name] -= $amt;
            echo "OK\n";
            break;

        case 'TRANSFER':
            $from = $parts[1] ?? '';
            $to = $parts[2] ?? '';
            $amtToken = $parts[3] ?? '';
            if (!isset($accounts[$from]) || !isset($accounts[$to])) {
                echo "ERR unknown\n";
                break;
            }
            if ($from === $to) {
                echo "ERR self\n";
                break;
            }
            $amt = parseAmount($amtToken);
            if ($amt === null || $amt <= 0) {
                echo "ERR amount\n";
                break;
            }
            if ($accounts[$from] < $amt) {
                echo "ERR insufficient\n";
                break;
            }
            $accounts[$from] -= $amt;
            $accounts[$to] += $amt;
            echo "OK\n";
            break;

        case 'BALANCE':
            $name = $parts[1] ?? '';
            if (!isset($accounts[$name])) {
                echo "ERR unknown\n";
                break;
            }
            echo $accounts[$name] . "\n";
            break;

        default:
            echo "ERR unknown\n";
            break;
    }
}

$total = array_sum($accounts);
echo "TOTAL $total\n";
exit(0);
