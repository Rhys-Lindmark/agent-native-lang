<?php

$stdin = fopen('php://stdin', 'r');
$stdout = fopen('php://stdout', 'w');

while (($line = fgets($stdin)) !== false) {
    $line = rtrim($line, "\r\n");
    if ($line === '') {
        continue;
    }
    $cmd = $line[0];
    $rest = substr($line, 2);
    
    if ($cmd === 'E') {
        $out = '';
        $len = strlen($rest);
        $i = 0;
        while ($i < $len) {
            $ch = $rest[$i];
            $j = $i + 1;
            while ($j < $len && $rest[$j] === $ch) {
                $j++;
            }
            $out .= ($j - $i) . $ch;
            $i = $j;
        }
        fwrite($stdout, $out . "\n");
    } elseif ($cmd === 'D') {
        $len = strlen($rest);
        $i = 0;
        $out = '';
        $valid = true;
        while ($i < $len) {
            $start = $i;
            // read digits
            while ($i < $len && $rest[$i] >= '0' && $rest[$i] <= '9') {
                $i++;
            }
            $digitCount = $i - $start;
            if ($digitCount === 0) {
                $valid = false;
                break;
            }
            if ($rest[$start] === '0') {
                // leading zero or just "0"
                $valid = false;
                break;
            }
            // must have a letter next
            if ($i >= $len) {
                $valid = false;
                break;
            }
            $letter = $rest[$i];
            if (!(($letter >= 'A' && $letter <= 'Z') || ($letter >= 'a' && $letter <= 'z'))) {
                $valid = false;
                break;
            }
            $i++;
            $countStr = substr($rest, $start, $digitCount);
            $count = (int)$countStr;
            $out .= str_repeat($letter, $count);
        }
        if ($valid) {
            fwrite($stdout, $out . "\n");
        } else {
            fwrite($stdout, "ERR\n");
        }
    }
}

exit(0);
