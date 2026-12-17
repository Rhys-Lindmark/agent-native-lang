<?php

function wrapParagraph($lines, $W) {
    $words = [];
    foreach ($lines as $line) {
        foreach (preg_split('/[ \n]+/', $line) as $w) {
            if ($w !== '') $words[] = $w;
        }
    }
    if (empty($words)) return [];

    $out = [];
    $cur = '';

    foreach ($words as $word) {
        if ($cur === '') {
            // Empty current line: place word (may need cutting)
            if (strlen($word) <= $W) {
                $cur = $word;
            } else {
                // cut into pieces of exactly W
                $pos = 0;
                $len = strlen($word);
                while ($pos + $W < $len) {
                    $out[] = substr($word, $pos, $W);
                    $pos += $W;
                }
                $cur = substr($word, $pos);
            }
        } else {
            // Try to append with single space
            if (strlen($cur) + 1 + strlen($word) <= $W) {
                $cur .= ' ' . $word;
            } else {
                $out[] = $cur;
                if (strlen($word) <= $W) {
                    $cur = $word;
                } else {
                    $pos = 0;
                    $len = strlen($word);
                    while ($pos + $W < $len) {
                        $out[] = substr($word, $pos, $W);
                        $pos += $W;
                    }
                    $cur = substr($word, $pos);
                }
            }
        }
    }
    if ($cur !== '') $out[] = $cur;
    return $out;
}

$input = file_get_contents('php://stdin');
$lines = explode("\n", $input);

$first = $lines[0] ?? '';

if (!preg_match('/^[1-9][0-9]{0,2}$/', $first)) {
    echo "ERR\n";
    exit(0);
}
$W = (int)$first;
if ($W > 200) {
    echo "ERR\n";
    exit(0);
}

// Remaining lines form the text
$rest = array_slice($lines, 1);

// Group into paragraphs: runs of lines containing at least one word, separated by blank (no-word) lines
$paragraphs = [];
$current = [];
$hasWord = false;

foreach ($rest as $line) {
    // Does line contain a word?
    $containsWord = false;
    // A word is maximal run of chars other than space and newline
    // Check if there's any non-space, non-newline char
    if (preg_match('/[^ \n]/', $line)) {
        $containsWord = true;
    }
    if ($containsWord) {
        $current[] = $line;
        $hasWord = true;
    } else {
        if ($hasWord) {
            $paragraphs[] = $current;
            $current = [];
            $hasWord = false;
        }
    }
}
if ($hasWord) {
    $paragraphs[] = $current;
}

$outputParts = [];
foreach ($paragraphs as $p) {
    $wrapped = wrapParagraph($p, $W);
    $outputParts[] = implode("\n", $wrapped);
}

if (!empty($outputParts)) {
    echo implode("\n\n", $outputParts) . "\n";
}

exit(0);
