<?php
declare(strict_types=1);

function err(): void {
    fwrite(STDOUT, "ERR\n");
    exit(0);
}

$input = stream_get_contents(STDIN);
if ($input === false) err();

// Parse first line: G V
$nlPos = strpos($input, "\n");
if ($nlPos === false) err();
$firstLine = substr($input, 0, $nlPos);
$rest = substr($input, $nlPos + 1);

$hl = explode(' ', $firstLine);
if (count($hl) !== 2) err();
[$gName, $vName] = $hl;
if ($gName === '' || $vName === '') err();

// Parse CSV from $rest
$records = [];
$len = strlen($rest);
$i = 0;
$curField = '';
$curRecord = [];
$inQuotes = false;
$fieldStarted = false; // whether current field has begun (for quote rules)
$quotedField = false;

$flushField = function() use (&$curField, &$curRecord, &$quotedField, &$fieldStarted) {
    $curRecord[] = $curField;
    $curField = '';
    $quotedField = false;
    $fieldStarted = false;
};

$flushRecord = function() use (&$curRecord, &$records) {
    // skip single empty field record (empty line)
    if (count($curRecord) === 1 && $curRecord[0] === '') {
        $curRecord = [];
        return;
    }
    $records[] = $curRecord;
    $curRecord = [];
};

while ($i < $len) {
    $c = $rest[$i];
    if ($inQuotes) {
        if ($c === '"') {
            if ($i + 1 < $len && $rest[$i + 1] === '"') {
                $curField .= '"';
                $i += 2;
                continue;
            } else {
                // closing quote
                $inQuotes = false;
                $i++;
                // must be followed by comma, newline, or end
                if ($i < $len) {
                    $nc = $rest[$i];
                    if ($nc !== ',' && $nc !== "\n") err();
                }
                continue;
            }
        } else {
            $curField .= $c;
            $i++;
            continue;
        }
    } else {
        if ($c === '"') {
            // quote must start at beginning of field
            if ($fieldStarted) err();
            $inQuotes = true;
            $quotedField = true;
            $fieldStarted = true;
            $i++;
            continue;
        } elseif ($c === ',') {
            $flushField();
            $i++;
            continue;
        } elseif ($c === "\n") {
            $flushField();
            $flushRecord();
            $i++;
            continue;
        } else {
            $curField .= $c;
            $fieldStarted = true;
            $i++;
            continue;
        }
    }
}

if ($inQuotes) err();

// End of input: if there's pending content, flush
if ($fieldStarted || $curField !== '' || count($curRecord) > 0) {
    $flushField();
    $flushRecord();
}

if (count($records) === 0) err(); // must have header

// Header
$header = $records[0];
$hCount = count($header);
$seen = [];
$gIdx = -1;
$vIdx = -1;
foreach ($header as $idx => $name) {
    if (isset($seen[$name])) err();
    $seen[$name] = true;
    if ($name === $gName) $gIdx = $idx;
    if ($name === $vName) $vIdx = $idx;
}
if ($gIdx === -1 || $vIdx === -1) err();
if ($gIdx === $vIdx) err(); // names distinct covers this, but be safe

$sums = [];
$dataCount = 0;
$n = count($records);
for ($r = 1; $r < $n; $r++) {
    $rec = $records[$r];
    if (count($rec) !== $hCount) err();
    $v = $rec[$vIdx];
    // integer: optional -, then digits
    $vlen = strlen($v);
    if ($vlen === 0) err();
    $start = 0;
    if ($v[0] === '-') {
        if ($vlen === 1) err();
        $start = 1;
    }
    for ($k = $start; $k < $vlen; $k++) {
        $ch = $v[$k];
        if ($ch < '0' || $ch > '9') err();
    }
    $val = (int)$v;
    $g = $rec[$gIdx];
    if (!isset($sums[$g])) $sums[$g] = 0;
    $sums[$g] += $val;
    $dataCount++;
}

if ($dataCount === 0) {
    exit(0);
}

$keys = array_keys($sums);
usort($keys, function($a, $b) {
    return strcmp((string)$a, (string)$b);
});

$out = '';
foreach ($keys as $k) {
    $out .= $k . "\t" . $sums[$k] . "\n";
}
fwrite(STDOUT, $out);
exit(0);
