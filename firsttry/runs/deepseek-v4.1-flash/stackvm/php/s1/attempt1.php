<?php

function parseProgram($input) {
    $lines = explode("\n", $input);
    $instructions = [];
    $labels = [];
    $labelOrder = [];
    
    foreach ($lines as $lineNum => $rawLine) {
        // Strip comment
        $pos = strpos($rawLine, '#');
        if ($pos !== false) {
            $rawLine = substr($rawLine, 0, $pos);
        }
        $line = trim($rawLine);
        if ($line === '') continue;
        
        // Check if it's a label definition
        if (preg_match('/^([A-Za-z_][A-Za-z0-9_]*):$/', $line, $m)) {
            $name = $m[1];
            if (isset($labels[$name])) {
                return ['error' => 'ERR duplicate label'];
            }
            $labels[$name] = count($instructions);
            continue;
        }
        
        // It's an instruction
        $parts = preg_split('/\s+/', $line);
        if ($parts === false || count($parts) === 0) continue;
        $instructions[] = $parts;
    }
    
    // Validate instructions
    $validOps = [
        'push' => 1, 'add' => 0, 'sub' => 0, 'mul' => 0,
        'div' => 0, 'mod' => 0, 'lt' => 0, 'eq' => 0,
        'dup' => 0, 'swap' => 0, 'over' => 0, 'drop' => 0,
        'print' => 0, 'jmp' => 1, 'jz' => 1, 'call' => 1,
        'ret' => 0, 'halt' => 0,
    ];
    
    foreach ($instructions as $i => $parts) {
        $op = $parts[0];
        if (!isset($validOps[$op])) {
            return ['error' => 'ERR bad instruction'];
        }
        $expected = $validOps[$op];
        $actual = count($parts) - 1;
        if ($actual !== $expected) {
            return ['error' => 'ERR bad instruction'];
        }
        if ($op === 'push') {
            if (!preg_match('/^-?\d+$/', $parts[1])) {
                return ['error' => 'ERR bad instruction'];
            }
        }
    }
    
    // Check labels
    foreach ($instructions as $parts) {
        $op = $parts[0];
        if ($op === 'jmp' || $op === 'jz' || $op === 'call') {
            if (!isset($labels[$parts[1]])) {
                return ['error' => 'ERR unknown label'];
            }
        }
    }
    
    return ['instructions' => $instructions, 'labels' => $labels];
}

function runProgram($instructions, $labels) {
    $stack = [];
    $callStack = [];
    $pc = 0;
    $steps = 0;
    $output = [];
    $n = count($instructions);
    
    $push = function($v) use (&$stack) { $stack[] = $v; };
    $pop = function() use (&$stack) {
        if (empty($stack)) return null;
        return array_pop($stack);
    };
    
    while ($pc < $n) {
        $steps++;
        if ($steps > 100000) {
            $output[] = 'ERR step limit';
            return $output;
        }
        
        $parts = $instructions[$pc];
        $op = $parts[0];
        
        switch ($op) {
            case 'push':
                $push((int)$parts[1]);
                $pc++;
                break;
            case 'add':
            case 'sub':
            case 'mul':
            case 'div':
            case 'mod':
            case 'lt':
            case 'eq':
                if (count($stack) < 2) {
                    $output[] = 'ERR stack underflow';
                    return $output;
                }
                $b = array_pop($stack);
                $a = array_pop($stack);
                switch ($op) {
                    case 'add': $push($a + $b); break;
                    case 'sub': $push($a - $b); break;
                    case 'mul': $push($a * $b); break;
                    case 'div':
                        if ($b == 0) { $output[] = 'ERR division by zero'; return $output; }
                        // Truncate toward zero
                        $q = intdiv($a, $b);
                        $push($q);
                        break;
                    case 'mod':
                        if ($b == 0) { $output[] = 'ERR division by zero'; return $output; }
                        // Remainder with sign of a
                        $q = intdiv($a, $b);
                        $push($a - $q * $b);
                        break;
                    case 'lt': $push($a < $b ? 1 : 0); break;
                    case 'eq': $push($a == $b ? 1 : 0); break;
                }
                $pc++;
                break;
            case 'dup':
                if (count($stack) < 1) { $output[] = 'ERR stack underflow'; return $output; }
                $push($stack[count($stack)-1]);
                $pc++;
                break;
            case 'swap':
                if (count($stack) < 2) { $output[] = 'ERR stack underflow'; return $output; }
                $t = $stack[count($stack)-1];
                $stack[count($stack)-1] = $stack[count($stack)-2];
                $stack[count($stack)-2] = $t;
                $pc++;
                break;
            case 'over':
                if (count($stack) < 2) { $output[] = 'ERR stack underflow'; return $output; }
                $push($stack[count($stack)-2]);
                $pc++;
                break;
            case 'drop':
                if (count($stack) < 1) { $output[] = 'ERR stack underflow'; return $output; }
                array_pop($stack);
                $pc++;
                break;
            case 'print':
                if (count($stack) < 1) { $output[] = 'ERR stack underflow'; return $output; }
                $output[] = (string)array_pop($stack);
                $pc++;
                break;
            case 'jmp':
                $pc = $labels[$parts[1]];
                break;
            case 'jz':
                if (count($stack) < 1) { $output[] = 'ERR stack underflow'; return $output; }
                $v = array_pop($stack);
                if ($v == 0) {
                    $pc = $labels[$parts[1]];
                } else {
                    $pc++;
                }
                break;
            case 'call':
                if (count($callStack) >= 1000) {
                    $output[] = 'ERR call depth';
                    return $output;
                }
                $callStack[] = $pc + 1;
                $pc = $labels[$parts[1]];
                break;
            case 'ret':
                if (empty($callStack)) {
                    $output[] = 'ERR return without call';
                    return $output;
                }
                $pc = array_pop($callStack);
                break;
            case 'halt':
                return $output;
        }
    }
    
    return $output;
}

$input = stream_get_contents(STDIN);
$parsed = parseProgram($input);

if (isset($parsed['error'])) {
    echo $parsed['error'] . "\n";
    exit(0);
}

$output = runProgram($parsed['instructions'], $parsed['labels']);
foreach ($output as $line) {
    echo $line . "\n";
}
exit(0);
