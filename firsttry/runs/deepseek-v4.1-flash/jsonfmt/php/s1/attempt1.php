<?php

function err() {
    echo "ERR\n";
    exit(0);
}

class Parser {
    private string $s;
    private int $i;
    private int $n;

    public function __construct(string $s) {
        $this->s = $s;
        $this->i = 0;
        $this->n = strlen($s);
    }

    private function skipWs(): void {
        while ($this->i < $this->n) {
            $c = $this->s[$this->i];
            if ($c === ' ' || $c === "\t" || $c === "\r" || $c === "\n") {
                $this->i++;
            } else {
                break;
            }
        }
    }

    public function parse(): mixed {
        $this->skipWs();
        if ($this->i >= $this->n) err();
        $v = $this->parseValue();
        $this->skipWs();
        if ($this->i !== $this->n) err();
        return $v;
    }

    private function parseValue(): mixed {
        if ($this->i >= $this->n) err();
        $c = $this->s[$this->i];
        if ($c === '{') return $this->parseObject();
        if ($c === '[') return $this->parseArray();
        if ($c === '"') return $this->parseString();
        if ($c === 't') {
            if ($this->match("true")) return true;
            err();
        }
        if ($c === 'f') {
            if ($this->match("false")) return false;
            err();
        }
        if ($c === 'n') {
            if ($this->match("null")) return null;
            err();
        }
        if ($c === '-' || ($c >= '0' && $c <= '9')) return $this->parseNumber();
        err();
    }

    private function match(string $lit): bool {
        if (substr($this->s, $this->i, strlen($lit)) === $lit) {
            $this->i += strlen($lit);
            return true;
        }
        return false;
    }

    private function parseObject(): array {
        $this->i++; // consume {
        $members = []; // list of [key, value]
        $this->skipWs();
        if ($this->i < $this->n && $this->s[$this->i] === '}') {
            $this->i++;
            return ['type' => 'object', 'members' => []];
        }
        while (true) {
            $this->skipWs();
            if ($this->i >= $this->n || $this->s[$this->i] !== '"') err();
            $key = $this->parseString();
            $this->skipWs();
            if ($this->i >= $this->n || $this->s[$this->i] !== ':') err();
            $this->i++;
            $this->skipWs();
            $val = $this->parseValue();
            $members[] = [$key, $val];
            $this->skipWs();
            if ($this->i >= $this->n) err();
            $c = $this->s[$this->i];
            if ($c === ',') {
                $this->i++;
                continue;
            }
            if ($c === '}') {
                $this->i++;
                break;
            }
            err();
        }
        return ['type' => 'object', 'members' => $members];
    }

    private function parseArray(): array {
        $this->i++; // consume [
        $items = [];
        $this->skipWs();
        if ($this->i < $this->n && $this->s[$this->i] === ']') {
            $this->i++;
            return ['type' => 'array', 'items' => []];
        }
        while (true) {
            $this->skipWs();
            $items[] = $this->parseValue();
            $this->skipWs();
            if ($this->i >= $this->n) err();
            $c = $this->s[$this->i];
            if ($c === ',') {
                $this->i++;
                continue;
            }
            if ($c === ']') {
                $this->i++;
                break;
            }
            err();
        }
        return ['type' => 'array', 'items' => $items];
    }

    private function parseString(): string {
        // assumes current char is '"'
        $this->i++;
        $out = '';
        while (true) {
            if ($this->i >= $this->n) err();
            $c = $this->s[$this->i];
            $o = ord($c);
            if ($c === '"') {
                $this->i++;
                return $out;
            }
            if ($o < 0x20) err();
            if ($c === '\\') {
                $this->i++;
                if ($this->i >= $this->n) err();
                $e = $this->s[$this->i];
                switch ($e) {
                    case '"': $out .= '"'; $this->i++; break;
                    case '\\': $out .= '\\'; $this->i++; break;
                    case '/': $out .= '/'; $this->i++; break;
                    case 'b': $out .= "\x08"; $this->i++; break;
                    case 'f': $out .= "\x0c"; $this->i++; break;
                    case 'n': $out .= "\n"; $this->i++; break;
                    case 'r': $out .= "\r"; $this->i++; break;
                    case 't': $out .= "\t"; $this->i++; break;
                    case 'u':
                        $this->i++;
                        $cp = $this->readHex4();
                        if ($cp >= 0xD800 && $cp <= 0xDBFF) {
                            // high surrogate, need low
                            if ($this->i + 1 < $this->n && $this->s[$this->i] === '\\' && $this->s[$this->i + 1] === 'u') {
                                $this->i += 2;
                                $lo = $this->readHex4();
                                if ($lo >= 0xDC00 && $lo <= 0xDFFF) {
                                    $cp = 0x10000 + (($cp - 0xD800) << 10) + ($lo - 0xDC00);
                                    $out .= mb_chr($cp, 'UTF-8');
                                } else {
                                    // unpaired high surrogate
                                    $out .= '\\u' . sprintf('%04x', $cp);
                                    $this->i -= 6; // put back the \u and hex we consumed for lo? 
                                    // Actually we consumed \uXXXX for lo; we need to treat it as next escape.
                                    // Simpler: rewind to before the '\\u' of low surrogate.
                                    // We advanced 6 chars total (2 for \u + 4 hex). Rewind 6.
                                    // But we already read lo. Let's just handle: output high surrogate escape, then
                                    // process lo as separate escape by rewinding.
                                    // We'll rewind to position of '\\' of the low surrogate.
                                    $this->i -= 6;
                                }
                            } else {
                                $out .= '\\u' . sprintf('%04x', $cp);
                            }
                        } elseif ($cp >= 0xDC00 && $cp <= 0xDFFF) {
                            // unpaired low surrogate
                            $out .= '\\u' . sprintf('%04x', $cp);
                        } else {
                            $out .= mb_chr($cp, 'UTF-8');
                        }
                        break;
                    default:
                        err();
                }
            } else {
                $out .= $c;
                $this->i++;
            }
        }
    }

    private function readHex4(): int {
        if ($this->i + 4 > $this->n) err();
        $h = substr($this->s, $this->i, 4);
        if (!preg_match('/^[0-9a-fA-F]{4}$/', $h)) err();
        $this->i += 4;
        return hexdec($h);
    }

    private function parseNumber(): string {
        $start = $this->i;
        if ($this->s[$this->i] === '-') {
            $this->i++;
            if ($this->i >= $this->n) err();
        }
        $c = $this->s[$this->i];
        if ($c === '0') {
            $this->i++;
        } elseif ($c >= '1' && $c <= '9') {
            $this->i++;
            while ($this->i < $this->n && $this->s[$this->i] >= '0' && $this->s[$this->i] <= '9') $this->i++;
        } else {
            err();
        }
        if ($this->i < $this->n && $this->s[$this->i] === '.') {
            $this->i++;
            if ($this->i >= $this->n || $this->s[$this->i] < '0' || $this->s[$this->i] > '9') err();
            while ($this->i < $this->n && $this->s[$this->i] >= '0' && $this->s[$this->i] <= '9') $this->i++;
        }
        if ($this->i < $this->n && ($this->s[$this->i] === 'e' || $this->s[$this->i] === 'E')) {
            $this->i++;
            if ($this->i < $this->n && ($this->s[$this->i] === '+' || $this->s[$this->i] === '-')) $this->i++;
            if ($this->i >= $this->n || $this->s[$this->i] < '0' || $this->s[$this->i] > '9') err();
            while ($this->i < $this->n && $this->s[$this->i] >= '0' && $this->s[$this->i] <= '9') $this->i++;
        }
        return substr($this->s, $start, $this->i - $start);
    }
}

function encodeString(string $s): string {
    $out = '"';
    $len = strlen($s);
    for ($k = 0; $k < $len; $k++) {
        $c = $s[$k];
        $o = ord($c);
        if ($c === '"') $out .= '\\"';
        elseif ($c === '\\') $out .= '\\\\';
        elseif ($c === "\n") $out .= '\\n';
        elseif ($c === "\t") $out .= '\\t';
        elseif ($c === "\r") $out .= '\\r';
        elseif ($o < 0x20) $out .= '\\u' . sprintf('%04x', $o);
        else $out .= $c;
    }
    $out .= '"';
    return $out;
}

function utf16Key(string $s): array {
    // convert UTF-8 string to array of UTF-16 code units
    $units = [];
    $len = strlen($s);
    $k = 0;
    while ($k < $len) {
        $cp = mb_ord(mb_substr($s, $k, 1, 'UTF-8'), 'UTF-8');
        // Better: decode manually. Use mb_str_split? Simpler: iterate bytes.
        $k++;
    }
    return $units;
}

function compareUtf16(string $a, string $b): int {
    $ua = toUtf16($a);
    $ub = toUtf16($b);
    $n = min(count($ua), count($ub));
    for ($k = 0; $k < $n; $k++) {
        if ($ua[$k] !== $ub[$k]) return $ua[$k] < $ub[$k] ? -1 : 1;
    }
    return count($ua) - count($ub) < 0 ? -1 : (count($ua) === count($ub) ? 0 : 1);
}

function toUtf16(string $s): array {
    $units = [];
    $len = strlen($s);
    $k = 0;
    while ($k < $len) {
        $b0 = ord($s[$k]);
        if ($b0 < 0x80) {
            $units[] = $b0;
            $k++;
        } elseif (($b0 & 0xE0) === 0xC0) {
            $b1 = ord($s[$k + 1]);
            $units[] = (($b0 & 0x1F) << 6) | ($b1 & 0x3F);
            $k += 2;
        } elseif (($b0 & 0xF0) === 0xE0) {
            $b1 = ord($s[$k + 1]);
            $b2 = ord($s[$k + 2]);
            $units[] = (($b0 & 0x0F) << 12) | (($b1 & 0x3F) << 6) | ($b2 & 0x3F);
            $k += 3;
        } else {
            $b1 = ord($s[$k + 1]);
            $b2 = ord($s[$k + 2]);
            $b3 = ord($s[$k + 3]);
            $cp = (($b0 & 0x07) << 18) | (($b1 & 0x3F) << 12) | (($b2 & 0x3F) << 6) | ($b3 & 0x3F);
            $cp -= 0x10000;
            $units[] = 0xD800 + ($cp >> 10);
            $units[] = 0xDC00 + ($cp & 0x3FF);
            $k += 4;
        }
    }
    return $units;
}

function render($v, int $indent): string {
    $pad = str_repeat('  ', $indent);
    $inner = str_repeat('  ', $indent + 1);
    if ($v === null) return 'null';
    if ($v === true) return 'true';
    if ($v === false) return 'false';
    if (is_string($v)) return encodeString($v);
    if (is_array($v) && isset($v['type'])) {
        if ($v['type'] === 'object') {
            $members = $v['members'];
            if (count($members) === 0) return '{}';
            // last wins
            $map = [];
            foreach ($members as $m) {
                $map[$m[0]] = $m[1];
            }
            $keys = array_keys($map);
            usort($keys, 'compareUtf16');
            $lines = [];
            $last = count($keys) - 1;
            for ($idx = 0; $idx <= $last; $idx++) {
                $key = $keys[$idx];
                $line = $inner . encodeString($key) . ': ' . render($map[$key], $indent + 1);
                if ($idx < $last) $line .= ',';
                $lines[] = $line;
            }
            return "{\n" . implode("\n", $lines) . "\n" . $pad . "}";
        } else {
            $items = $v['items'];
            if (count($items) === 0) return '[]';
            $lines = [];
            $last = count($items) - 1;
            for ($idx = 0; $idx <= $last; $idx++) {
                $line = $inner . render($items[$idx], $indent + 1);
                if ($idx < $last) $line .= ',';
                $lines[] = $line;
            }
            return "[\n" . implode("\n", $lines) . "\n" . $pad . "]";
        }
    }
    // number
    return (string)$v;
}

$input = stream_get_contents(STDIN);
$p = new Parser($input);
$v = $p->parse();
echo render($v, 0) . "\n";
exit(0);
