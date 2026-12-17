<?php

declare(strict_types=1);

function tokenizeLine(string $line): string
{
    $len = strlen($line);
    $i = 0;
    $tokens = [];

    while ($i < $len) {
        $c = $line[$i];

        // Skip spaces and tabs
        if ($c === ' ' || $c === "\t") {
            $i++;
            continue;
        }

        // ID: letter or _ then letters, digits, _
        if (($c >= 'A' && $c <= 'Z') || ($c >= 'a' && $c <= 'z') || $c === '_') {
            $start = $i;
            $i++;
            while ($i < $len) {
                $d = $line[$i];
                if (($d >= 'A' && $d <= 'Z') || ($d >= 'a' && $d <= 'z') || ($d >= '0' && $d <= '9') || $d === '_') {
                    $i++;
                } else {
                    break;
                }
            }
            $tokens[] = 'ID:' . substr($line, $start, $i - $start);
            continue;
        }

        // INT: digits; error if immediately followed by letter or _
        if ($c >= '0' && $c <= '9') {
            $start = $i;
            $i++;
            while ($i < $len && $line[$i] >= '0' && $line[$i] <= '9') {
                $i++;
            }
            if ($i < $len) {
                $d = $line[$i];
                if (($d >= 'A' && $d <= 'Z') || ($d >= 'a' && $d <= 'z') || $d === '_') {
                    return 'ERR ' . ($start + 1);
                }
            }
            $tokens[] = 'INT:' . substr($line, $start, $i - $start);
            continue;
        }

        // STR
        if ($c === '"') {
            $start = $i;
            $i++;
            $closed = false;
            while ($i < $len) {
                $d = $line[$i];
                if ($d === '\\') {
                    if ($i + 1 >= $len) {
                        // backslash at end without escape char: error at backslash column
                        return 'ERR ' . ($i + 1);
                    }
                    $next = $line[$i + 1];
                    if ($next === '"' || $next === '\\' || $next === 'n' || $next === 't') {
                        $i += 2;
                    } else {
                        return 'ERR ' . ($i + 1);
                    }
                } elseif ($d === '"') {
                    $i++;
                    $closed = true;
                    break;
                } else {
                    $i++;
                }
            }
            if (!$closed) {
                return 'ERR ' . ($start + 1);
            }
            $tokens[] = 'STR:' . substr($line, $start, $i - $start);
            continue;
        }

        // OP: longest match among == != <= >= && || and single chars
        $two = substr($line, $i, 2);
        if (in_array($two, ['==', '!=', '<=', '>=', '&&', '||'], true)) {
            $tokens[] = 'OP:' . $two;
            $i += 2;
            continue;
        }
        if (strpos('+-*/<>=!(){};', $c) !== false) {
            $tokens[] = 'OP:' . $c;
            $i++;
            continue;
        }

        // Any other character is an error at its column
        return 'ERR ' . ($i + 1);
    }

    return implode(' ', $tokens);
}

$stdin = fopen('php://stdin', 'r');
if ($stdin === false) {
    exit(0);
}

while (($line = fgets($stdin)) !== false) {
    // Strip trailing newline characters
    $line = rtrim($line, "\r\n");

    // Skip lines that are empty or contain only spaces and tabs
    if (trim($line, " \t") === '') {
        continue;
    }

    echo tokenizeLine($line), "\n";
}

fclose($stdin);
exit(0);
