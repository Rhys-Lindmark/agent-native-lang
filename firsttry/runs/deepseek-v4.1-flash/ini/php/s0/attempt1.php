<?php

$lines = [];
while (($line = fgets(STDIN)) !== false) {
    $lines[] = rtrim($line, "\r\n");
}

$sections = [];
$currentSection = null;
$errorLine = null;
$queryStart = null;

for ($i = 0; $i < count($lines); $i++) {
    $lineNo = $i + 1;
    $raw = $lines[$i];

    if ($raw === '---') {
        $queryStart = $i + 1;
        break;
    }

    $trimmed = trim($raw, " \t");

    if ($trimmed === '') {
        continue;
    }

    $firstChar = $trimmed[0];
    if ($firstChar === ';' || $firstChar === '#') {
        continue;
    }

    // Section header?
    if (preg_match('/^\[(.*)\]$/s', $trimmed, $m)) {
        $name = trim($m[1], " \t");
        if (!preg_match('/^[A-Za-z0-9_.\-]+$/', $name)) {
            $errorLine = $lineNo;
            break;
        }
        if (!isset($sections[$name])) {
            $sections[$name] = [];
        }
        $currentSection = $name;
        continue;
    }

    // Entry?
    $eqPos = strpos($trimmed, '=');
    if ($eqPos !== false) {
        if ($currentSection === null) {
            $errorLine = $lineNo;
            break;
        }
        $key = trim(substr($trimmed, 0, $eqPos), " \t");
        $value = trim(substr($trimmed, $eqPos + 1), " \t");
        if (!preg_match('/^[A-Za-z0-9_.\-]+$/', $key)) {
            $errorLine = $lineNo;
            break;
        }
        $sections[$currentSection][$key] = $value;
        continue;
    }

    // Anything else is invalid
    $errorLine = $lineNo;
    break;
}

if ($errorLine !== null) {
    echo "ERR $errorLine\n";
    exit(0);
}

if ($queryStart === null) {
    exit(0);
}

for ($i = $queryStart; $i < count($lines); $i++) {
    $q = $lines[$i];
    if ($q === '') continue;
    $parts = explode(' ', $q);
    $cmd = $parts[0];

    if ($cmd === 'GET') {
        $section = $parts[1];
        $key = $parts[2];
        if (isset($sections[$section]) && array_key_exists($key, $sections[$section])) {
            echo $sections[$section][$key] . "\n";
        } else {
            echo "MISSING\n";
        }
    } elseif ($cmd === 'KEYS') {
        $section = $parts[1];
        if (!isset($sections[$section])) {
            echo "MISSING\n";
        } else {
            $keys = array_keys($sections[$section]);
            if (count($keys) === 0) {
                echo "(none)\n";
            } else {
                sort($keys, SORT_STRING);
                echo implode(' ', $keys) . "\n";
            }
        }
    }
}

exit(0);
