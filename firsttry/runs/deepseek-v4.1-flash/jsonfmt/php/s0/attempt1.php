<?php

declare(strict_types=1);

final class JsonParser
{
    private string $s;
    private int $len;
    private int $pos = 0;

    public function __construct(string $input)
    {
        $this->s = $input;
        $this->len = strlen($input);
    }

    public function parse(): mixed
    {
        $this->skipWs();
        $value = $this->parseValue();
        $this->skipWs();
        if ($this->pos !== $this->len) {
            throw new RuntimeException('trailing');
        }
        return $value;
    }

    private function skipWs(): void
    {
        while ($this->pos < $this->len) {
            $c = $this->s[$this->pos];
            if ($c === ' ' || $c === "\t" || $c === "\n" || $c === "\r") {
                $this->pos++;
            } else {
                break;
            }
        }
    }

    private function parseValue(): mixed
    {
        if ($this->pos >= $this->len) {
            throw new RuntimeException('eof');
        }
        $c = $this->s[$this->pos];
        switch ($c) {
            case '{':
                return $this->parseObject();
            case '[':
                return $this->parseArray();
            case '"':
                return $this->parseString();
            case 't':
                $this->expect('true');
                return true;
            case 'f':
                $this->expect('false');
                return false;
            case 'n':
                $this->expect('null');
                return null;
            default:
                if ($c === '-' || ($c >= '0' && $c <= '9')) {
                    return $this->parseNumber();
                }
                throw new RuntimeException('bad value');
        }
    }

    private function expect(string $word): void
    {
        if (substr($this->s, $this->pos, strlen($word)) !== $word) {
            throw new RuntimeException('expected ' . $word);
        }
        $this->pos += strlen($word);
    }

    private function parseObject(): array
    {
        $this->pos++; // {
        $this->skipWs();
        $result = [];
        if ($this->pos < $this->len && $this->s[$this->pos] === '}') {
            $this->pos++;
            return ['type' => 'object', 'value' => $result];
        }
        while (true) {
            $this->skipWs();
            if ($this->pos >= $this->len || $this->s[$this->pos] !== '"') {
                throw new RuntimeException('key');
            }
            $key = $this->parseString();
            $this->skipWs();
            if ($this->pos >= $this->len || $this->s[$this->pos] !== ':') {
                throw new RuntimeException('colon');
            }
            $this->pos++;
            $this->skipWs();
            $value = $this->parseValue();
            $result[$key] = $value;
            $this->skipWs();
            if ($this->pos >= $this->len) {
                throw new RuntimeException('eof obj');
            }
            $c = $this->s[$this->pos];
            if ($c === ',') {
                $this->pos++;
                $this->skipWs();
                if ($this->pos < $this->len && $this->s[$this->pos] === '}') {
                    throw new RuntimeException('trailing comma');
                }
                continue;
            }
            if ($c === '}') {
                $this->pos++;
                return ['type' => 'object', 'value' => $result];
            }
            throw new RuntimeException('obj sep');
        }
    }

    private function parseArray(): array
    {
        $this->pos++; // [
        $this->skipWs();
        $result = [];
        if ($this->pos < $this->len && $this->s[$this->pos] === ']') {
            $this->pos++;
            return ['type' => 'array', 'value' => $result];
        }
        while (true) {
            $this->skipWs();
            $result[] = $this->parseValue();
            $this->skipWs();
            if ($this->pos >= $this->len) {
                throw new RuntimeException('eof arr');
            }
            $c = $this->s[$this->pos];
            if ($c === ',') {
                $this->pos++;
                $this->skipWs();
                if ($this->pos < $this->len && $this->s[$this->pos] === ']') {
                    throw new RuntimeException('trailing comma');
                }
                continue;
            }
            if ($c === ']') {
                $this->pos++;
                return ['type' => 'array', 'value' => $result];
            }
            throw new RuntimeException('arr sep');
        }
    }

    private function parseString(): string
    {
        $this->pos++; // opening quote
        $buf = '';
        while (true) {
            if ($this->pos >= $this->len) {
                throw new RuntimeException('eof str');
            }
            $c = $this->s[$this->pos];
            $o = ord($c);
            if ($c === '"') {
                $this->pos++;
                return $buf;
            }
            if ($o < 0x20) {
                throw new RuntimeException('control in string');
            }
            if ($c === '\\') {
                $this->pos++;
                if ($this->pos >= $this->len) {
                    throw new RuntimeException('eof esc');
                }
                $e = $this->s[$this->pos];
                switch ($e) {
                    case '"': $buf .= '"'; $this->pos++; break;
                    case '\\': $buf .= '\\'; $this->pos++; break;
                    case '/': $buf .= '/'; $this->pos++; break;
                    case 'b': $buf .= "\x08"; $this->pos++; break;
                    case 'f': $buf .= "\x0C"; $this->pos++; break;
                    case 'n': $buf .= "\n"; $this->pos++; break;
                    case 'r': $buf .= "\r"; $this->pos++; break;
                    case 't': $buf .= "\t"; $this->pos++; break;
                    case 'u':
                        $this->pos++;
                        $cp = $this->readHex4();
                        if ($cp >= 0xD800 && $cp <= 0xDBFF) {
                            // try low surrogate
                            if ($this->pos + 1 < $this->len && $this->s[$this->pos] === '\\' && $this->s[$this->pos + 1] === 'u') {
                                $save = $this->pos;
                                $this->pos += 2;
                                $lo = $this->readHex4();
                                if ($lo >= 0xDC00 && $lo <= 0xDFFF) {
                                    $cp = 0x10000 + (($cp - 0xD800) << 10) + ($lo - 0xDC00);
                                    $buf .= $this->encodeUtf8($cp);
                                } else {
                                    // unpaired high; restore and emit surrogate
                                    $this->pos = $save;
                                    $buf .= $this->encodeSurrogate($cp);
                                }
                            } else {
                                $buf .= $this->encodeSurrogate($cp);
                            }
                        } elseif ($cp >= 0xDC00 && $cp <= 0xDFFF) {
                            $buf .= $this->encodeSurrogate($cp);
                        } else {
                            $buf .= $this->encodeUtf8($cp);
                        }
                        break;
                    default:
                        throw new RuntimeException('bad escape');
                }
            } else {
                $buf .= $c;
                $this->pos++;
            }
        }
    }

    private function readHex4(): int
    {
        if ($this->pos + 4 > $this->len) {
            throw new RuntimeException('hex eof');
        }
        $h = substr($this->s, $this->pos, 4);
        if (!preg_match('/^[0-9a-fA-F]{4}$/', $h)) {
            throw new RuntimeException('hex');
        }
        $this->pos += 4;
        return hexdec($h);
    }

    private function encodeSurrogate(int $cp): string
    {
        // We'll store as a special marker sequence: use UTF-8 encoding of a private-use
        // representation? Better: store raw surrogate as UTF-8 of codepoint? Invalid in UTF-8.
        // Instead, we'll store a placeholder: "\x00" + chr? Hmm.
        // Simplest: store as UTF-8 of the surrogate codepoint? That's invalid UTF-8 (CESU-8).
        // But we need to re-encode later. We'll use a sentinel: chr(0xED) style? Let's store
        // as a marker string: "\x01S" . dechex? That risks collision.
        // Better approach: encode unpaired surrogates as UTF-8-like 3-byte sequence (CESU-8).
        // Then when re-encoding, we detect surrogate range in decoded codepoints.
        // CESU-8 encoding of surrogate: 0xED 0xA0-0xBF 0x80-0xBF.
        // We can encode surrogate as standard 3-byte UTF-8 (which is invalid but we control).
        $b1 = 0xE0 | ($cp >> 12);
        $b2 = 0x80 | (($cp >> 6) & 0x3F);
        $b3 = 0x80 | ($cp & 0x3F);
        return chr($b1) . chr($b2) . chr($b3);
    }

    private function encodeUtf8(int $cp): string
    {
        if ($cp < 0x80) {
            return chr($cp);
        }
        if ($cp < 0x800) {
            return chr(0xC0 | ($cp >> 6)) . chr(0x80 | ($cp & 0x3F));
        }
        if ($cp < 0x10000) {
            return chr(0xE0 | ($cp >> 12)) . chr(0x80 | (($cp >> 6) & 0x3F)) . chr(0x80 | ($cp & 0x3F));
        }
        return chr(0xF0 | ($cp >> 18)) . chr(0x80 | (($cp >> 12) & 0x3F)) . chr(0x80 | (($cp >> 6) & 0x3F)) . chr(0x80 | ($cp & 0x3F));
    }

    private function parseNumber(): array
    {
        $start = $this->pos;
        if ($this->pos < $this->len && $this->s[$this->pos] === '-') {
            $this->pos++;
        }
        if ($this->pos >= $this->len) {
            throw new RuntimeException('num eof');
        }
        if ($this->s[$this->pos] === '0') {
            $this->pos++;
        } elseif ($this->s[$this->pos] >= '1' && $this->s[$this->pos] <= '9') {
            $this->pos++;
            while ($this->pos < $this->len && $this->s[$this->pos] >= '0' && $this->s[$this->pos] <= '9') {
                $this->pos++;
            }
        } else {
            throw new RuntimeException('num');
        }
        if ($this->pos < $this->len && $this->s[$this->pos] === '.') {
            $this->pos++;
            if ($this->pos >= $this->len || $this->s[$this->pos] < '0' || $this->s[$this->pos] > '9') {
                throw new RuntimeException('frac');
            }
            while ($this->pos < $this->len && $this->s[$this->pos] >= '0' && $this->s[$this->pos] <= '9') {
                $this->pos++;
            }
        }
        if ($this->pos < $this->len && ($this->s[$this->pos] === 'e' || $this->s[$this->pos] === 'E')) {
            $this->pos++;
            if ($this->pos < $this->len && ($this->s[$this->pos] === '+' || $this->s[$this->pos] === '-')) {
                $this->pos++;
            }
            if ($this->pos >= $this->len || $this->s[$this->pos] < '0' || $this->s[$this->pos] > '9') {
                throw new RuntimeException('exp');
            }
            while ($this->pos < $this->len && $this->s[$this->pos] >= '0' && $this->s[$this->pos] <= '9') {
                $this->pos++;
            }
        }
        $text = substr($this->s, $start, $this->pos - $start);
        return ['type' => 'number', 'text' => $text];
    }
}

function utf16SortKey(string $s): array
{
    // Convert UTF-8 string to array of UTF-16 code units.
    $units = [];
    $i = 0;
    $len = strlen($s);
    while ($i < $len) {
        $b = ord($s[$i]);
        if ($b < 0x80) {
            $units[] = $b;
            $i++;
        } elseif (($b & 0xE0) === 0xC0) {
            $cp = (($b & 0x1F) << 6) | (ord($s[$i + 1]) & 0x3F);
            $units[] = $cp;
            $i += 2;
        } elseif (($b & 0xF0) === 0xE0) {
            $cp = (($b & 0x0F) << 12) | ((ord($s[$i + 1]) & 0x3F) << 6) | (ord($s[$i + 2]) & 0x3F);
            if ($cp >= 0xD800 && $cp <= 0xDFFF) {
                // surrogate (from our CESU-8 encoding)
                $units[] = $cp;
            } else {
                $units[] = $cp;
            }
            $i += 3;
        } elseif (($b & 0xF8) === 0xF0) {
            $cp = (($b & 0x07) << 18) | ((ord($s[$i + 1]) & 0x3F) << 12) | ((ord($s[$i + 2]) & 0x3F) << 6) | (ord($s[$i + 3]) & 0x3F);
            $cp -= 0x10000;
            $units[] = 0xD800 + ($cp >> 10);
            $units[] = 0xDC00 + ($cp & 0x3FF);
            $i += 4;
        } else {
            // invalid, shouldn't happen
            $units[] = $b;
            $i++;
        }
    }
    return $units;
}

function cmpUtf16(string $a, string $b): int
{
    $ua = utf16SortKey($a);
    $ub = utf16SortKey($b);
    $n = min(count($ua), count($ub));
    for ($i = 0; $i < $n; $i++) {
        if ($ua[$i] !== $ub[$i]) {
            return $ua[$i] <=> $ub[$i];
        }
    }
    return count($ua) <=> count($ub);
}

function encodeString(string $s): string
{
    $out = '"';
    $i = 0;
    $len = strlen($s);
    while ($i < $len) {
        $b = ord($s[$i]);
        if ($b === 0x22) {
            $out .= '\\"';
            $i++;
        } elseif ($b === 0x5C) {
            $out .= '\\\\';
            $i++;
        } elseif ($b === 0x0A) {
            $out .= '\\n';
            $i++;
        } elseif ($b === 0x09) {
            $out .= '\\t';
            $i++;
        } elseif ($b === 0x0D) {
            $out .= '\\r';
            $i++;
        } elseif ($b < 0x20) {
            $out .= sprintf('\\u%04x', $b);
            $i++;
        } elseif ($b < 0x80) {
            $out .= $s[$i];
            $i++;
        } elseif (($b & 0xE0) === 0xC0) {
            $cp = (($b & 0x1F) << 6) | (ord($s[$i + 1]) & 0x3F);
            $out .= substr($s, $i, 2);
            $i += 2;
        } elseif (($b & 0xF0) === 0xE0) {
            $cp = (($b & 0x0F) << 12) | ((ord($s[$i + 1]) & 0x3F) << 6) | (ord($s[$i + 2]) & 0x3F);
            if ($cp >= 0xD800 && $cp <= 0xDFFF) {
                // unpaired surrogate (from CESU-8)
                $out .= sprintf('\\u%04x', $cp);
            } else {
                $out .= substr($s, $i, 3);
            }
            $i += 3;
        } elseif (($b & 0xF8) === 0xF0) {
            $out .= substr($s, $i, 4);
            $i += 4;
        } else {
            // invalid byte
            $out .= sprintf('\\u%04x', $b);
            $i++;
        }
    }
    $out .= '"';
    return $out;
}

function render(mixed $node, int $indent): string
{
    $pad = str_repeat('  ', $indent);
    $padInner = str_repeat('  ', $indent + 1);
    $t = $node['type'];
    if ($t === 'object') {
        $obj = $node['value'];
        if (count($obj) === 0) {
            return '{}';
        }
        $keys = array_keys($obj);
        usort($keys, 'cmpUtf16');
        $lines = [];
        foreach ($keys as $k) {
            $lines[] = $padInner . encodeString((string)$k) . ': ' . render($obj[$k], $indent + 1);
        }
        return "{\n" . implode(",\n", $lines) . "\n" . $pad . "}";
    }
    if ($t === 'array') {
        $arr = $node['value'];
        if (count($arr) === 0) {
            return '[]';
        }
        $lines = [];
        foreach ($arr as $v) {
            $lines[] = $padInner . render($v, $indent + 1);
        }
        return "[\n" . implode(",\n", $lines) . "\n" . $pad . "]";
    }
    if ($t === 'number') {
        return $node['text'];
    }
    if ($t === 'string') {
        return encodeString($node['value']);
    }
    if ($node === true) return 'true';
    if ($node === false) return 'false';
    if ($node === null) return 'null';
    // shouldn't reach
    throw new RuntimeException('render');
}

// Wrap primitives in nodes for render consistency
function wrap(mixed $v): mixed
{
    if (is_array($v) && isset($v['type'])) {
        return $v;
    }
    if ($v === true) return true;
    if ($v === false) return false;
    if ($v === null) return null;
    return $v;
}

// Adjust parser to return wrapped primitives
// Actually parser returns mixed with arrays for obj/arr and scalars for others.
// render handles both.

$input = stream_get_contents(STDIN);
if ($input === false) {
    $input = '';
}

try {
    $parser = new JsonParser($input);
    $value = $parser->parse();
    // render expects nodes for obj/arr; scalars handled directly
    $out = render($value, 0);
    fwrite(STDOUT, $out . "\n");
} catch (Throwable $e) {
    fwrite(STDOUT, "ERR\n");
}
exit(0);
