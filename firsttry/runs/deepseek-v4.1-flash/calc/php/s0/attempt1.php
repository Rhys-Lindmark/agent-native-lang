<?php

declare(strict_types=1);

final class Parser {
    /** @var list<array{0:string,1:string}> */
    private array $tokens = [];
    private int $pos = 0;

    public function __construct(string $line) {
        $this->tokens = $this->tokenize($line);
    }

    /**
     * @return list<array{0:string,1:string}>
     */
    private function tokenize(string $line): array {
        $tokens = [];
        $len = strlen($line);
        $i = 0;
        while ($i < $len) {
            $c = $line[$i];
            if ($c === ' ' || $c === "\t" || $c === "\r") {
                $i++;
                continue;
            }
            if ($c >= '0' && $c <= '9') {
                $j = $i;
                while ($j < $len && $line[$j] >= '0' && $line[$j] <= '9') {
                    $j++;
                }
                $tokens[] = ['num', substr($line, $i, $j - $i)];
                $i = $j;
                continue;
            }
            if ($c === '+' || $c === '-' || $c === '*' || $c === '/' || $c === '%' || $c === '(' || $c === ')') {
                $tokens[] = ['op', $c];
                $i++;
                continue;
            }
            // invalid char
            throw new RuntimeException('parse');
        }
        return $tokens;
    }

    public function parse(): mixed {
        if (count($this->tokens) === 0) {
            throw new RuntimeException('parse');
        }
        $result = $this->parseExpr();
        if ($this->pos !== count($this->tokens)) {
            throw new RuntimeException('parse');
        }
        return $result;
    }

    private function peek(): ?array {
        return $this->tokens[$this->pos] ?? null;
    }

    private function parseExpr(): mixed {
        $left = $this->parseTerm();
        while (true) {
            $t = $this->peek();
            if ($t !== null && $t[0] === 'op' && ($t[1] === '+' || $t[1] === '-')) {
                $this->pos++;
                $right = $this->parseTerm();
                if ($t[1] === '+') {
                    $left = $left + $right;
                } else {
                    $left = $left - $right;
                }
            } else {
                break;
            }
        }
        return $left;
    }

    private function parseTerm(): mixed {
        $left = $this->parseUnary();
        while (true) {
            $t = $this->peek();
            if ($t !== null && $t[0] === 'op' && ($t[1] === '*' || $t[1] === '/' || $t[1] === '%')) {
                $this->pos++;
                $right = $this->parseUnary();
                if ($t[1] === '*') {
                    $left = $left * $right;
                } elseif ($t[1] === '/') {
                    if ($right == 0) {
                        throw new RuntimeException('div0');
                    }
                    $left = intdiv($left, $right);
                } else {
                    if ($right == 0) {
                        throw new RuntimeException('div0');
                    }
                    $left = $left % $right;
                }
            } else {
                break;
            }
        }
        return $left;
    }

    private function parseUnary(): mixed {
        $t = $this->peek();
        if ($t !== null && $t[0] === 'op' && $t[1] === '-') {
            $this->pos++;
            $v = $this->parseUnary();
            return -$v;
        }
        return $this->parseAtom();
    }

    private function parseAtom(): mixed {
        $t = $this->peek();
        if ($t === null) {
            throw new RuntimeException('parse');
        }
        if ($t[0] === 'num') {
            $this->pos++;
            return (int)$t[1];
        }
        if ($t[0] === 'op' && $t[1] === '(') {
            $this->pos++;
            $v = $this->parseExpr();
            $t2 = $this->peek();
            if ($t2 === null || $t2[0] !== 'op' || $t2[1] !== ')') {
                throw new RuntimeException('parse');
            }
            $this->pos++;
            return $v;
        }
        throw new RuntimeException('parse');
    }
}

function evaluateLine(string $line): string {
    try {
        $p = new Parser($line);
        $v = $p->parse();
        return (string)$v;
    } catch (RuntimeException $e) {
        $msg = $e->getMessage();
        if ($msg === 'div0') {
            return 'ERR div0';
        }
        return 'ERR parse';
    } catch (Throwable $e) {
        return 'ERR parse';
    }
}

$stdin = fopen('php://stdin', 'r');
if ($stdin === false) {
    exit(0);
}
while (($line = fgets($stdin)) !== false) {
    $line = rtrim($line, "\n");
    if (trim($line) === '') {
        continue;
    }
    echo evaluateLine($line), "\n";
}
exit(0);
