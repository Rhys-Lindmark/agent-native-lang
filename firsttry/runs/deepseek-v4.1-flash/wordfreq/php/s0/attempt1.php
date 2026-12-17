<?php
declare(strict_types=1);

$input = stream_get_contents(STDIN);
if ($input === false) {
    $input = '';
}

$pos = 0;
$len = strlen($input);

// Read first line as k
$lineEnd = strpos($input, "\n");
if ($lineEnd === false) {
    $firstLine = $input;
    $pos = $len;
} else {
    $firstLine = substr($input, 0, $lineEnd);
    $pos = $lineEnd + 1;
}

$firstLine = trim($firstLine);
if ($firstLine === '' || !preg_match('/^-?\d+$/', $firstLine)) {
    echo "ERR\n";
    exit(0);
}
$k = (int)$firstLine;
if ($k < 0) {
    echo "ERR\n";
    exit(0);
}
if ($k > 1000) {
    $k = 1000;
}

$counts = [];
$word = '';
$wordHas = false;

for ($i = $pos; $i < $len; $i++) {
    $c = $input[$i];
    $o = ord($c);
    if ($o >= 65 && $o <= 90) { // A-Z
        $word .= chr($o + 32);
        $wordHas = true;
    } elseif (($o >= 97 && $o <= 122) || ($o >= 48 && $o <= 57)) { // a-z, 0-9
        $word .= $c;
        $wordHas = true;
    } else {
        if ($wordHas) {
            if (isset($counts[$word])) {
                $counts[$word]++;
            } else {
                $counts[$word] = 1;
            }
            $word = '';
            $wordHas = false;
        }
    }
}
if ($wordHas) {
    if (isset($counts[$word])) {
        $counts[$word]++;
    } else {
        $counts[$word] = 1;
    }
}

if ($k === 0 || empty($counts)) {
    exit(0);
}

$words = array_keys($counts);
usort($words, function ($a, $b) use ($counts) {
    if ($counts[$a] !== $counts[$b]) {
        return $counts[$b] <=> $counts[$a];
    }
    return strcmp($a, $b);
});

$limit = min($k, count($words));
$out = '';
for ($i = 0; $i < $limit; $i++) {
    $w = $words[$i];
    $out .= $w . ' ' . $counts[$w] . "\n";
}
echo $out;
exit(0);
