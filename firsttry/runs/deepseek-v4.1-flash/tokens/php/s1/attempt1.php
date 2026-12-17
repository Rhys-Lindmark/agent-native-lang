<?php

$lines = file('php://stdin', FILE_IGNORE_NEW_LINES);

foreach ($lines as $line) {
    // skip empty or only spaces/tabs
    if (preg_match('/^[ \t]*$/', $line)) {
        continue;
    }

    $result = tokenize($line);
    echo $result . "\n";
}

exit(0);

function tokenize(string $line): string {
    $tokens = [];
    $len = strlen($line);
    $i = 0;
    $col = 1;

    while ($i < $len) {
        $c = $line[$i];

        // skip spaces and tabs
        if ($c === ' ' || $c === "\t") {
            $i++;
            $col++;
            continue;
        }

        // ID
        if (ctype_alpha($c) || $c === '_') {
            $start = $i;
            $i++;
            while ($i < $len && (ctype_alnum($line[$i]) || $line[$i] === '_')) {
                $i++;
            }
            $text = substr($line, $start, $i - $start);
            $tokens[] = "ID:$text";
            $col += ($i - $start);
            continue;
        }

        // INT
        if (ctype_digit($c)) {
            $start = $i;
            $i++;
            while ($i < $len && ctype_digit($line[$i])) {
                $i++;
            }
            // error if immediately followed by letter or _
            if ($i < $len && (ctype_alpha($line[$i]) || $line[$i] === '_')) {
                return "ERR $col";
            }
            $text = substr($line, $start, $i - $start);
            $tokens[] = "INT:$text";
            $col += ($i - $start);
            continue;
        }

        // STR
        if ($c === '"') {
            $startCol = $col;
            $start = $i;
            $i++;
            $col++;
            $ok = false;
            while ($i < $len) {
                $ch = $line[$i];
                if ($ch === '\\') {
                    // escape
                    if ($i + 1 >= $len) {
                        return "ERR $col";
                    }
                    $next = $line[$i + 1];
                    if ($next !== '"' && $next !== '\\' && $next !== 'n' && $next !== 't') {
                        return "ERR $col";
                    }
                    $i += 2;
                    $col += 2;
                } elseif ($ch === '"') {
                    $i++;
                    $col++;
                    $ok = true;
                    break;
                } else {
                    $i++;
                    $col++;
                }
            }
            if (!$ok) {
                return "ERR $startCol";
            }
            $text = substr($line, $start, $i - $start);
            $tokens[] = "STR:$text";
            continue;
        }

        // OP
        $two = ($i + 1 < $len) ? substr($line, $i, 2) : '';
        $twoCharOps = ['==', '!=', '<=', '>=', '&&', '||'];
        if (in_array($two, $twoCharOps, true)) {
            $tokens[] = "OP:$two";
            $i += 2;
            $col += 2;
            continue;
        }
        $singleOps = ['+', '-', '*', '/', '<', '>', '=', '!', '(', ')', '{', '}', ';'];
        if (in_array($c, $singleOps, true)) {
            $tokens[] = "OP:$c";
            $i++;
            $col++;
            continue;
        }

        // any other character is an error
        return "ERR $col";
    }

    return implode(' ', $tokens);
}
