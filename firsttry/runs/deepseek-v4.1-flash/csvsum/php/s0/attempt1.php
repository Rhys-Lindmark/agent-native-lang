<?php
declare(strict_types=1);

function fail(): void {
    echo "ERR\n";
    exit(0);
}

// Read all stdin
$input = stream_get_contents(STDIN);
if ($input === false) fail();

// Parse first line: "G V"
$pos = 0;
$len = strlen($input);

// Read first line (up to \n)
$nl = strpos($input, "\n");
if ($nl === false) {
    $firstLine = $input;
    $pos = $len;
} else {
    $firstLine = substr($input, 0, $nl);
    $pos = $nl + 1;
}

// First line must be exactly "G V" - two names separated by one space
// Names must be non-empty and contain no spaces? Task says "names ... separated by one space"
// We'll split on single space; must be exactly 2 parts, both non-empty.
$parts = explode(' ', $firstLine);
if (count($parts) !== 2 || $parts[0] === '' || $parts[1] === '') fail();
[$G, $V] = $parts;

// Now parse CSV records from $pos onward
// We'll parse records one at a time. A record ends at unquoted newline or EOF.
// Empty line (single empty field) is skipped.

$records = []; // list of arrays of fields

$i = $pos;
$n = $len;

function parseRecord(string $input, int &$i, int $n): ?array {
    // Returns array of fields, or null on EOF with nothing read (and no newline)
    // Returns [] for empty line? No - we handle empty line detection: a record that is
    // a single empty field is an empty line (zero chars before newline).
    // We'll return the fields array; caller checks if it's [''] and came from empty line.
    // Actually: a record that is a single empty field is an empty line. But also
    // a line with just "" (quoted empty) is a single empty field but not an empty line?
    // Task says "A record that is a single empty field (an empty line) is skipped."
    // So only literally empty line (no characters) is skipped. A line `""` is a record
    // with one field which is empty string - not skipped.
    // We'll distinguish by raw length.

    if ($i >= $n) return null; // EOF

    $fields = [];
    $fieldStart = $i;

    while (true) {
        // Parse one field starting at $i
        if ($i < $n && $input[$i] === '"') {
            // Quoted field
            $i++; // skip opening quote
            $buf = '';
            while (true) {
                if ($i >= $n) fail(); // unterminated quote
                $c = $input[$i];
                if ($c === '"') {
                    if ($i + 1 < $n && $input[$i + 1] === '"') {
                        $buf .= '"';
                        $i += 2;
                    } else {
                        $i++; // closing quote
                        break;
                    }
                } else {
                    $buf .= $c;
                    $i++;
                }
            }
            // After closing quote, must be comma, newline, or EOF
            if ($i < $n) {
                $c = $input[$i];
                if ($c === ',') {
                    $fields[] = $buf;
                    $i++;
                    continue; // next field
                } elseif ($c === "\n") {
                    $fields[] = $buf;
                    $i++;
                    return $fields;
                } else {
                    fail(); // invalid char after closing quote
                }
            } else {
                $fields[] = $buf;
                return $fields; // EOF
            }
        } else {
            // Unquoted field: read until comma or newline or EOF
            $buf = '';
            while ($i < $n) {
                $c = $input[$i];
                if ($c === ',') break;
                if ($c === "\n") break;
                if ($c === '"') fail(); // quote inside unquoted field
                $buf .= $c;
                $i++;
            }
            $fields[] = $buf;
            if ($i >= $n) {
                return $fields; // EOF
            }
            $c = $input[$i];
            if ($c === ',') {
                $i++;
                continue; // next field
            } elseif ($c === "\n") {
                $i++;
                return $fields;
            }
        }
    }
}

$header = null;
$dataRecords = [];

while (true) {
    $startPos = $i;
    $rec = parseRecord($input, $i, $n);
    if ($rec === null) break; // EOF

    // Determine if this was an empty line: raw content between startPos and i-1 (excluding newline)
    // Actually easier: if rec is [''] and the raw segment was just "\n" (i.e., startPos+1 == i and input[startPos]=="\n")
    // But parseRecord consumed the newline. Let's check: if rec === [''] and the length consumed was 1 (just newline).
    // Hmm, but a record could be `""` which is [''] but consumed 3 chars.
    // Let's track raw length.
    $rawLen = $i - $startPos;
    $isNewline = ($rawLen >= 1 && $input[$i - 1] === "\n");
    $contentLen = $isNewline ? $rawLen - 1 : $rawLen;

    if ($contentLen === 0 && count($rec) === 1 && $rec[0] === '') {
        // empty line, skip
        continue;
    }

    if ($header === null) {
        $header = $rec;
        // Validate header: distinct names, include G and V
        $seen = [];
        foreach ($header as $h) {
            if (isset($seen[$h])) fail();
            $seen[$h] = true;
        }
        if (!isset($seen[$G]) || !isset($seen[$V])) fail();
        continue;
    }

    // Data record: must have same number of fields as header
    if (count($rec) !== count($header)) fail();
    $dataRecords[] = $rec;
}

if ($header === null) {
    // No header at all -> invalid? Task says first record is header.
    // If input is completely empty, there's no header. Is that invalid?
    // "The first record is the header." If no records, probably invalid -> ERR.
    // But "Print nothing if there are no data records." implies header exists.
    // Empty input: no header -> ERR.
    fail();
}

// Find column indices
$gi = array_search($G, $header, true);
$vi = array_search($V, $header, true);
if ($gi === false || $vi === false) fail();

// Process data records
$sums = [];
foreach ($dataRecords as $rec) {
    $gval = $rec[$gi];
    $vval = $rec[$vi];
    // V must be integer: optional -, then digits
    if (!preg_match('/^-?\d+$/', $vval)) fail();
    // Convert to int (may overflow? PHP int is 64-bit; task doesn't specify bounds, assume fits)
    $num = (int)$vval;
    if (!isset($sums[$gval])) $sums[$gval] = 0;
    $sums[$gval] += $num;
}

if (empty($dataRecords)) {
    // Print nothing
    exit(0);
}

// Sort by group value ascending byte order
$keys = array_keys($sums);
usort($keys, function ($a, $b) {
    return strcmp((string)$a, (string)$b);
});

foreach ($keys as $k) {
    echo $k . "\t" . $sums[$k] . "\n";
}

exit(0);
