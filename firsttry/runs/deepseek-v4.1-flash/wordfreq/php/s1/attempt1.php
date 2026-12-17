<?php
$input = stream_get_contents(STDIN);
$lines = explode("\n", $input);
$k = (int)trim($lines[0] ?? '0');
$text = implode("\n", array_slice($lines, 1));

$counts = [];
$len = strlen($text);
$current = '';
for ($i = 0; $i < $len; $i++) {
    $c = $text[$i];
    $o = ord($c);
    if ($o >= 65 && $o <= 90) {
        $current .= chr($o + 32);
    } elseif (($o >= 97 && $o <= 122) || ($o >= 48 && $o <= 57)) {
        $current .= $c;
    } else {
        if ($current !== '') {
            $counts[$current] = ($counts[$current] ?? 0) + 1;
            $current = '';
        }
    }
}
if ($current !== '') {
    $counts[$current] = ($counts[$current] ?? 0) + 1;
}

$words = array_keys($counts);
usort($words, function($a, $b) use ($counts) {
    if ($counts[$a] !== $counts[$b]) return $counts[$b] <=> $counts[$a];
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
