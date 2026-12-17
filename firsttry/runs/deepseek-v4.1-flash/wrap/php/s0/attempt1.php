<?php
// Read all of stdin
$input = stream_get_contents(STDIN);

// Split into lines, keeping structure
$lines = preg_split("/\r\n|\n|\r/", $input);

// First line is width
$firstLine = array_shift($lines);

if ($firstLine === null || !preg_match('/^[1-9][0-9]*$/', $firstLine)) {
    echo "ERR\n";
    exit(0);
}
$W = (int)$firstLine;
if ($W < 1 || $W > 200) {
    echo "ERR\n";
    exit(0);
}

// Parse paragraphs: a paragraph is a run of lines containing at least one word
$paragraphs = [];
$currentWords = [];
foreach ($lines as $line) {
    // Extract words: maximal runs of non-space, non-newline chars
    $words = preg_split('/[ \t]+/', trim($line), -1, PREG_SPLIT_NO_EMPTY);
    // Note: newlines already removed by split; also handle other whitespace? Task says space and newline only.
    // Use space specifically: split on spaces only
    $words = preg_split('/ +/', $line, -1, PREG_SPLIT_NO_EMPTY);
    if (count($words) === 0) {
        if (count($currentWords) > 0) {
            $paragraphs[] = $currentWords;
            $currentWords = [];
        }
    } else {
        foreach ($words as $w) {
            $currentWords[] = $w;
        }
    }
}
if (count($currentWords) > 0) {
    $paragraphs[] = $currentWords;
}

if (count($paragraphs) === 0) {
    exit(0);
}

$output = [];

foreach ($paragraphs as $pIndex => $words) {
    if ($pIndex > 0) {
        $output[] = '';
    }
    $curLine = '';
    foreach ($words as $word) {
        $len = strlen($word);
        if ($len > $W) {
            // Long word handling
            if ($curLine !== '') {
                $output[] = $curLine;
                $curLine = '';
            }
            // Cut into pieces of exactly W
            while (strlen($word) > $W) {
                $output[] = substr($word, 0, $W);
                $word = substr($word, $W);
            }
            // Remainder (may be empty if exact multiple? Task: remainder if any, shorter than W begins next line)
            // If word length was exact multiple of W, after loop $word is '' -> curLine stays ''
            // Actually if original len is multiple of W, last chunk was exactly W, remainder none.
            $curLine = $word; // could be '' or shorter than W
        } else {
            if ($curLine === '') {
                $curLine = $word;
            } else {
                if (strlen($curLine) + 1 + $len <= $W) {
                    $curLine .= ' ' . $word;
                } else {
                    $output[] = $curLine;
                    $curLine = $word;
                }
            }
        }
    }
    if ($curLine !== '') {
        $output[] = $curLine;
    }
}

// Output
foreach ($output as $line) {
    echo $line . "\n";
}

exit(0);
