<?php

$lines = [];
while (($line = fgets(STDIN)) !== false) {
    $lines[] = rtrim($line, "\r\n");
}

$sepIndex = null;
foreach ($lines as $i => $line) {
    if ($line === '---') {
        $sepIndex = $i;
        break;
    }
}

$configLines = $sepIndex === null ? $lines : array_slice($lines, 0, $sepIndex);
$queryLines = $sepIndex === null ? [] : array_slice($lines, $sepIndex + 1);

$sections = []; // name => ['keys' => [key => value], 'order' => []]
$currentSection = null;
$valid = true;
$errorLine = 0;

function isValidName(string $name): bool {
    return $name !== '' && preg_match('/^[A-Za-z0-9_.\-]+$/', $name) === 1;
}

foreach ($configLines as $idx => $rawLine) {
    $lineNo = $idx + 1;
    $trimmed = trim($rawLine, " \t");

    if ($trimmed === '') {
        continue;
    }

    $firstChar = $trimmed[0];
    if ($firstChar === ';' || $firstChar === '#') {
        continue;
    }

    // Section header?
    if ($firstChar === '[') {
        if (substr($trimmed, -1) === ']' && strlen($trimmed) >= 2) {
            $name = trim(substr($trimmed, 1, -1), " \t");
            if (isValidName($name)) {
                if (!isset($sections[$name])) {
                    $sections[$name] = ['keys' => []];
                }
                $currentSection = $name;
                continue;
            }
        }
        $valid = false;
        $errorLine = $lineNo;
        break;
    }

    // Entry?
    $eqPos = strpos($trimmed, '=');
    if ($eqPos !== false) {
        if ($currentSection === null) {
            $valid = false;
            $errorLine = $lineNo;
            break;
        }
        $key = trim(substr($trimmed, 0, $eqPos), " \t");
        $value = trim(substr($trimmed, $eqPos + 1), " \t");
        if (!isValidName($key)) {
            $valid = false;
            $errorLine = $lineNo;
            break;
        }
        $sections[$currentSection]['keys'][$key] = $value;
        continue;
    }

    // Invalid line
    $valid = false;
    $errorLine = $lineNo;
    break;
}

if (!$valid) {
    echo "ERR $errorLine\n";
    exit(0);
}

foreach ($queryLines as $qline) {
    $qline = trim($qline, " \t");
    if ($qline === '') {
        continue;
    }
    $parts = explode(' ', $qline);
    $cmd = $parts[0];

    if ($cmd === 'GET') {
        $section = $parts[1];
        $key = $parts[2];
        if (isset($sections[$section]) && array_key_exists($key, $sections[$section]['keys'])) {
            echo $sections[$section]['keys'][$key] . "\n";
        } else {
            echo "MISSING\n";
        }
    } elseif ($cmd === 'KEYS') {
        $section = $parts[1];
        if (!isset($sections[$section])) {
            echo "MISSING\n";
        } else {
            $keys = array_keys($sections[$section]['keys']);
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
