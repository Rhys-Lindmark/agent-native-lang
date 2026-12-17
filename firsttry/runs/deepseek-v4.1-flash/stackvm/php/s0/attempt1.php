<?php

$lines = file('php://stdin', FILE_IGNORE_NEW_LINES);
if ($lines === false) $lines = [];

$instructions = []; // list of [opcode, operands..., lineIndex]
$labels = [];       // name => instruction index
$labelDefined = []; // name => true, for duplicate check

$errors = [];

// First pass: parse lines into labels and instructions
$pendingLabel = null; // label waiting for next instruction
foreach ($lines as $raw) {
    // strip comment
    $hash = strpos($raw, '#');
    if ($hash !== false) $raw = substr($raw, 0, $hash);
    $line = trim($raw);
    if ($line === '') continue;

    if (preg_match('/^([A-Za-z_][A-Za-z0-9_]*):$/', $line, $m)) {
        $name = $m[1];
        if (isset($labelDefined[$name])) {
            $errors[] = 'ERR duplicate label';
        } else {
            $labelDefined[$name] = true;
            $pendingLabel = $name;
        }
        continue;
    }

    $parts = preg_split('/\s+/', $line);
    $op = $parts[0];
    $args = array_slice($parts, 1);

    $idx = count($instructions);
    $instructions[] = [$op, $args];
    if ($pendingLabel !== null) {
        $labels[$pendingLabel] = $idx;
        $pendingLabel = null;
    }
}

// Validate labels referenced
$validOps = [
    'push' => 1, 'add' => 0, 'sub' => 0, 'mul' => 0, 'div' => 0, 'mod' => 0,
    'lt' => 0, 'eq' => 0, 'dup' => 0, 'swap' => 0, 'over' => 0, 'drop' => 0,
    'print' => 0, 'jmp' => 1, 'jz' => 1, 'call' => 1, 'ret' => 0, 'halt' => 0,
];

if (empty($errors)) {
    foreach ($instructions as $ins) {
        $op = $ins[0];
        $args = $ins[1];
        if (!isset($validOps[$op]) || count($args) !== $validOps[$op]) {
            $errors[] = 'ERR bad instruction';
            break;
        }
        if ($op === 'push') {
            if (!preg_match('/^-?\d+$/', $args[0])) {
                $errors[] = 'ERR bad instruction';
                break;
            }
        }
        if ($op === 'jmp' || $op === 'jz' || $op === 'call') {
            if (!isset($labels[$args[0]])) {
                $errors[] = 'ERR unknown label';
                break;
            }
        }
    }
}

if (!empty($errors)) {
    echo $errors[0] . "\n";
    exit(0);
}

// Execution
$stack = [];
$callStack = [];
$pc = 0;
$n = count($instructions);
$steps = 0;
$output = [];
$runtimeError = null;

while ($pc < $n) {
    if ($steps >= 100000) {
        $runtimeError = 'ERR step limit';
        break;
    }
    $steps++;
    $ins = $instructions[$pc];
    $op = $ins[0];
    $args = $ins[1];
    $next = $pc + 1;

    switch ($op) {
        case 'push':
            $stack[] = (int)$args[0];
            break;
        case 'add':
            if (count($stack) < 2) { $runtimeError = 'ERR stack underflow'; break; }
            $b = array_pop($stack);
            $a = array_pop($stack);
            $stack[] = $a + $b;
            break;
        case 'sub':
            if (count($stack) < 2) { $runtimeError = 'ERR stack underflow'; break; }
            $b = array_pop($stack);
            $a = array_pop($stack);
            $stack[] = $a - $b;
            break;
        case 'mul':
            if (count($stack) < 2) { $runtimeError = 'ERR stack underflow'; break; }
            $b = array_pop($stack);
            $a = array_pop($stack);
            $stack[] = $a * $b;
            break;
        case 'div':
            if (count($stack) < 2) { $runtimeError = 'ERR stack underflow'; break; }
            $b = array_pop($stack);
            $a = array_pop($stack);
            if ($b === 0) { $runtimeError = 'ERR division by zero'; break; }
            // truncated toward zero
            $q = intdiv($a, $b);
            $stack[] = $q;
            break;
        case 'mod':
            if (count($stack) < 2) { $runtimeError = 'ERR stack underflow'; break; }
            $b = array_pop($stack);
            $a = array_pop($stack);
            if ($b === 0) { $runtimeError = 'ERR division by zero'; break; }
            $r = $a - intdiv($a, $b) * $b;
            $stack[] = $r;
            break;
        case 'lt':
            if (count($stack) < 2) { $runtimeError = 'ERR stack underflow'; break; }
            $b = array_pop($stack);
            $a = array_pop($stack);
            $stack[] = ($a < $b) ? 1 : 0;
            break;
        case 'eq':
            if (count($stack) < 2) { $runtimeError = 'ERR stack underflow'; break; }
            $b = array_pop($stack);
            $a = array_pop($stack);
            $stack[] = ($a === $b) ? 1 : 0;
            break;
        case 'dup':
            if (count($stack) < 1) { $runtimeError = 'ERR stack underflow'; break; }
            $stack[] = $stack[count($stack) - 1];
            break;
        case 'swap':
            if (count($stack) < 2) { $runtimeError = 'ERR stack underflow'; break; }
            $top = count($stack) - 1;
            $tmp = $stack[$top];
            $stack[$top] = $stack[$top - 1];
            $stack[$top - 1] = $tmp;
            break;
        case 'over':
            if (count($stack) < 2) { $runtimeError = 'ERR stack underflow'; break; }
            $stack[] = $stack[count($stack) - 2];
            break;
        case 'drop':
            if (count($stack) < 1) { $runtimeError = 'ERR stack underflow'; break; }
            array_pop($stack);
            break;
        case 'print':
            if (count($stack) < 1) { $runtimeError = 'ERR stack underflow'; break; }
            $output[] = (string)array_pop($stack);
            break;
        case 'jmp':
            $next = $labels[$args[0]];
            break;
        case 'jz':
            if (count($stack) < 1) { $runtimeError = 'ERR stack underflow'; break; }
            $v = array_pop($stack);
            if ($v === 0) $next = $labels[$args[0]];
            break;
        case 'call':
            if (count($callStack) >= 1000) { $runtimeError = 'ERR call depth'; break; }
            $callStack[] = $pc + 1;
            $next = $labels[$args[0]];
            break;
        case 'ret':
            if (count($callStack) < 1) { $runtimeError = 'ERR return without call'; break; }
            $next = array_pop($callStack);
            break;
        case 'halt':
            $pc = $n;
            continue;
    }

    if ($runtimeError !== null) break;
    $pc = $next;
}

foreach ($output as $o) echo $o . "\n";
if ($runtimeError !== null) echo $runtimeError . "\n";

exit(0);
