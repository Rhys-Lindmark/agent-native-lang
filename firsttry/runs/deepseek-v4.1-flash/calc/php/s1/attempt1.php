<?php

declare(strict_types=1);

final class Parser
{
    private string $s;
    private int $pos = 0;
    private int $len;

    public function __construct(string $s)
    {
        $this->s = $s;
        $this->len = strlen($s);
    }

    public function parse(): ?array
    {
        $this->skipSpaces();
        if ($this->pos >= $this->len) {
            return null;
        }
        $node = $this->parseExpr();
        if ($node === null) {
            return null;
        }
        $this->skipSpaces();
        if ($this->pos !== $this->len) {
            return null;
        }
        return $node;
    }

    private function skipSpaces(): void
    {
        while ($this->pos < $this->len && $this->s[$this->pos] === ' ') {
            $this->pos++;
        }
    }

    private function peek(): ?string
    {
        $this->skipSpaces();
        return $this->pos < $this->len ? $this->s[$this->pos] : null;
    }

    private function parseExpr(): ?array
    {
        $left = $this->parseTerm();
        if ($left === null) {
            return null;
        }
        while (true) {
            $c = $this->peek();
            if ($c === '+' || $c === '-') {
                $this->pos++;
                $right = $this->parseTerm();
                if ($right === null) {
                    return null;
                }
                $left = [$c, $left, $right];
            } else {
                break;
            }
        }
        return $left;
    }

    private function parseTerm(): ?array
    {
        $left = $this->parseUnary();
        if ($left === null) {
            return null;
        }
        while (true) {
            $c = $this->peek();
            if ($c === '*' || $c === '/' || $c === '%') {
                $this->pos++;
                $right = $this->parseUnary();
                if ($right === null) {
                    return null;
                }
                $left = [$c, $left, $right];
            } else {
                break;
            }
        }
        return $left;
    }

    private function parseUnary(): ?array
    {
        $c = $this->peek();
        if ($c === '-') {
            $this->pos++;
            $operand = $this->parseUnary();
            if ($operand === null) {
                return null;
            }
            return ['neg', $operand];
        }
        return $this->parseAtom();
    }

    private function parseAtom(): ?array
    {
        $c = $this->peek();
        if ($c === null) {
            return null;
        }
        if ($c === '(') {
            $this->pos++;
            $inner = $this->parseExpr();
            if ($inner === null) {
                return null;
            }
            if ($this->peek() !== ')') {
                return null;
            }
            $this->pos++;
            return $inner;
        }
        if ($c >= '0' && $c <= '9') {
            $start = $this->pos;
            while ($this->pos < $this->len && $this->s[$this->pos] >= '0' && $this->s[$this->pos] <= '9') {
                $this->pos++;
            }
            return ['num', substr($this->s, $start, $this->pos - $start)];
        }
        return null;
    }
}

final class EvalError extends Exception
{
}

function bigAbs(string $a): string
{
    return $a[0] === '-' ? substr($a, 1) : $a;
}

function bigCmp(string $a, string $b): int
{
    $negA = $a[0] === '-';
    $negB = $b[0] === '-';
    $absA = bigAbs($a);
    $absB = bigAbs($b);
    if ($negA !== $negB) {
        return $negA ? -1 : 1;
    }
    $cmp = bigCmpAbs($absA, $absB);
    return $negA ? -$cmp : $cmp;
}

function bigCmpAbs(string $a, string $b): int
{
    $la = strlen($a);
    $lb = strlen($b);
    if ($la !== $lb) {
        return $la < $lb ? -1 : 1;
    }
    return $a <=> $b;
}

function bigAddAbs(string $a, string $b): string
{
    $i = strlen($a) - 1;
    $j = strlen($b) - 1;
    $carry = 0;
    $res = '';
    while ($i >= 0 || $j >= 0 || $carry) {
        $da = $i >= 0 ? (int)$a[$i] : 0;
        $db = $j >= 0 ? (int)$b[$j] : 0;
        $sum = $da + $db + $carry;
        $res = ($sum % 10) . $res;
        $carry = intdiv($sum, 10);
        $i--;
        $j--;
    }
    return $res;
}

function bigSubAbs(string $a, string $b): string
{
    $i = strlen($a) - 1;
    $j = strlen($b) - 1;
    $borrow = 0;
    $res = '';
    while ($i >= 0) {
        $da = (int)$a[$i] - $borrow;
        $db = $j >= 0 ? (int)$b[$j] : 0;
        if ($da < $db) {
            $da += 10;
            $borrow = 1;
        } else {
            $borrow = 0;
        }
        $res = ($da - $db) . $res;
        $i--;
        $j--;
    }
    $res = ltrim($res, '0');
    return $res === '' ? '0' : $res;
}

function bigAdd(string $a, string $b): string
{
    $negA = $a[0] === '-';
    $negB = $b[0] === '-';
    $absA = bigAbs($a);
    $absB = bigAbs($b);
    if ($negA === $negB) {
        $sum = bigAddAbs($absA, $absB);
        return ($negA && $sum !== '0') ? '-' . $sum : $sum;
    }
    $cmp = bigCmpAbs($absA, $absB);
    if ($cmp === 0) {
        return '0';
    }
    if ($cmp > 0) {
        $diff = bigSubAbs($absA, $absB);
        return $negA ? '-' . $diff : $diff;
    }
    $diff = bigSubAbs($absB, $absA);
    return $negB ? '-' . $diff : $diff;
}

function bigNeg(string $a): string
{
    if ($a === '0') {
        return '0';
    }
    return $a[0] === '-' ? substr($a, 1) : '-' . $a;
}

function bigSub(string $a, string $b): string
{
    return bigAdd($a, bigNeg($b));
}

function bigMul(string $a, string $b): string
{
    $neg = ($a[0] === '-') !== ($b[0] === '-');
    $absA = bigAbs($a);
    $absB = bigAbs($b);
    if ($absA === '0' || $absB === '0') {
        return '0';
    }
    $la = strlen($absA);
    $lb = strlen($absB);
    $res = array_fill(0, $la + $lb, 0);
    for ($i = $la - 1; $i >= 0; $i--) {
        for ($j = $lb - 1; $j >= 0; $j--) {
            $mul = (int)$absA[$i] * (int)$absB[$j] + $res[$i + $j + 1];
            $res[$i + $j + 1] = $mul % 10;
            $res[$i + $j] += intdiv($mul, 10);
        }
    }
    $str = implode('', $res);
    $str = ltrim($str, '0');
    if ($str === '') {
        return '0';
    }
    return $neg ? '-' . $str : $str;
}

function bigDivMod(string $a, string $b): array
{
    if ($b === '0') {
        throw new EvalError('div0');
    }
    $negA = $a[0] === '-';
    $negB = $b[0] === '-';
    $absA = bigAbs($a);
    $absB = bigAbs($b);
    if (bigCmpAbs($absA, $absB) < 0) {
        $q = '0';
        $r = $absA;
    } else {
        $q = '';
        $r = '0';
        $len = strlen($absA);
        for ($i = 0; $i < $len; $i++) {
            $r = $r === '0' ? $absA[$i] : $r . $absA[$i];
            $r = ltrim($r, '0');
            if ($r === '') {
                $r = '0';
            }
            $digit = 0;
            while (bigCmpAbs($r, $absB) >= 0) {
                $r = bigSubAbs($r, $absB);
                $digit++;
            }
            $q .= (string)$digit;
        }
        $q = ltrim($q, '0');
        if ($q === '') {
            $q = '0';
        }
    }
    $qNeg = ($negA !== $negB) && $q !== '0';
    $rNeg = $negA && $r !== '0';
    $qFinal = $qNeg ? '-' . $q : $q;
    $rFinal = $rNeg ? '-' . $r : $r;
    return [$qFinal, $rFinal];
}

function evaluate(array $node): string
{
    switch ($node[0]) {
        case 'num':
            return $node[1];
        case 'neg':
            return bigNeg(evaluate($node[1]));
        case '+':
            return bigAdd(evaluate($node[1]), evaluate($node[2]));
        case '-':
            return bigSub(evaluate($node[1]), evaluate($node[2]));
        case '*':
            return bigMul(evaluate($node[1]), evaluate($node[2]));
        case '/':
            $a = evaluate($node[1]);
            $b = evaluate($node[2]);
            [$q, ] = bigDivMod($a, $b);
            return $q;
        case '%':
            $a = evaluate($node[1]);
            $b = evaluate($node[2]);
            [, $r] = bigDivMod($a, $b);
            return $r;
    }
    throw new EvalError('unknown');
}

$stdin = fopen('php://stdin', 'r');
$stdout = fopen('php://stdout', 'w');

while (($line = fgets($stdin)) !== false) {
    $trimmed = trim($line);
    if ($trimmed === '') {
        continue;
    }
    $parser = new Parser($trimmed);
    $ast = $parser->parse();
    if ($ast === null) {
        fwrite($stdout, "ERR parse\n");
        continue;
    }
    try {
        $result = evaluate($ast);
        fwrite($stdout, $result . "\n");
    } catch (EvalError $e) {
        if ($e->getMessage() === 'div0') {
            fwrite($stdout, "ERR div0\n");
        } else {
            fwrite($stdout, "ERR parse\n");
        }
    }
}

exit(0);
