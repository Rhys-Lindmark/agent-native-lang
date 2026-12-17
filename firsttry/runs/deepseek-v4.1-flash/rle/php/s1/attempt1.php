<?php

$stdin = fopen('php://stdin', 'r');
$stdout = fopen('php://stdout', 'w');

while (($line = fgets($stdin)) !== false) {
    $line = rtrim($line, "\r\n");
    if ($line === '') {
        continue;
    }
    $cmd = $line[0];
    if (strlen($line) < 2 || $line[1] !== ' ') {
        // Malformed line: not matching "X <rest>" format
        if ($cmd === 'D') {
            fwrite($stdout, "ERR\n");
        } else {
            fwrite($stdout, "\n");
        }
        continue;
    }
    $s = substr($line, 2);

    if ($cmd === 'E') {
        $out = '';
        $len = strlen($s);
        $i = 0;
        while ($i < $len) {
            $ch = $s[$i];
            $j = $i + 1;
            while ($j < $len && $s[$j] === $ch) {
                $j++;
            }
            $out .= ($j - $i) . $ch;
            $i = $j;
        }
        fwrite($stdout, $out . "\n");
    } elseif ($cmd === 'D') {
        $len = strlen($s);
        $i = 0;
        $out = '';
        $valid = true;
        while ($i < $len) {
            // must start with a digit
            if (!ctype_digit($s[$i])) {
                $valid = false;
                break;
            }
            $start = $i;
            // no leading zero unless it's a single '0'... but count >= 1, so '0' alone invalid
            if ($s[$i] === '0') {
                $valid = false;
                break;
            }
            while ($i < $len && ctype_digit($s[$i])) {
                $i++;
            }
            $countStr = substr($s, $start, $i - $start);
            if ($i >= $len) {
                $valid = false;
                break;
            }
            $ch = $s[$i];
            if (!ctype_alpha($ch)) {
                $valid = false;
                break;
            }
            $i++;
            $count = (int)$countStr;
            $out .= str_repeat($ch, $count);
        }
        if ($valid) {
            fwrite($stdout, $out . "\n");
        } else {
            fwrite($stdout, "ERR\n");
        }
    } else {
        // Unknown command; for 'D'-like unknown, print ERR? Task says only E or D.
        // Treat unknown as ERR to be safe? But spec only defines E/D. Print ERR.
        fwrite($stdout, "ERR\n");
    }
}

fclose($stdin);
fclose($stdout);
exit(0);
