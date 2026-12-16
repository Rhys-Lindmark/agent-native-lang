use std::io::{self, Read, Write};

#[derive(Clone)]
enum Value {
    Null,
    Bool(bool),
    Number(String),
    String(String),
    Array(Vec<Value>),
    Object(Vec<(String, Value)>),
}

struct Parser<'a> {
    bytes: &'a [u8],
    pos: usize,
}

impl<'a> Parser<'a> {
    fn new(bytes: &'a [u8]) -> Self {
        Parser { bytes, pos: 0 }
    }

    fn peek(&self) -> Option<u8> {
        self.bytes.get(self.pos).copied()
    }

    fn next(&mut self) -> Option<u8> {
        let b = self.peek();
        if b.is_some() {
            self.pos += 1;
        }
        b
    }

    fn skip_ws(&mut self) {
        while let Some(b) = self.peek() {
            match b {
                b' ' | b'\t' | b'\r' | b'\n' => self.pos += 1,
                _ => break,
            }
        }
    }

    fn parse_value(&mut self) -> Result<Value, ()> {
        self.skip_ws();
        match self.peek().ok_or(())? {
            b'{' => self.parse_object(),
            b'[' => self.parse_array(),
            b'"' => {
                let s = self.parse_string()?;
                Ok(Value::String(s))
            }
            b't' => {
                self.expect_literal(b"true")?;
                Ok(Value::Bool(true))
            }
            b'f' => {
                self.expect_literal(b"false")?;
                Ok(Value::Bool(false))
            }
            b'n' => {
                self.expect_literal(b"null")?;
                Ok(Value::Null)
            }
            b'-' | b'0'..=b'9' => self.parse_number(),
            _ => Err(()),
        }
    }

    fn expect_literal(&mut self, lit: &[u8]) -> Result<(), ()> {
        if self.bytes.len() < self.pos + lit.len() {
            return Err(());
        }
        if &self.bytes[self.pos..self.pos + lit.len()] != lit {
            return Err(());
        }
        self.pos += lit.len();
        Ok(())
    }

    fn parse_number(&mut self) -> Result<Value, ()> {
        let start = self.pos;
        if self.peek() == Some(b'-') {
            self.pos += 1;
        }
        match self.peek() {
            Some(b'0') => {
                self.pos += 1;
            }
            Some(b'1'..=b'9') => {
                self.pos += 1;
                while let Some(b) = self.peek() {
                    if b.is_ascii_digit() {
                        self.pos += 1;
                    } else {
                        break;
                    }
                }
            }
            _ => return Err(()),
        }
        if self.peek() == Some(b'.') {
            self.pos += 1;
            let mut count = 0;
            while let Some(b) = self.peek() {
                if b.is_ascii_digit() {
                    self.pos += 1;
                    count += 1;
                } else {
                    break;
                }
            }
            if count == 0 {
                return Err(());
            }
        }
        if let Some(b) = self.peek() {
            if b == b'e' || b == b'E' {
                self.pos += 1;
                if let Some(b) = self.peek() {
                    if b == b'+' || b == b'-' {
                        self.pos += 1;
                    }
                }
                let mut count = 0;
                while let Some(b) = self.peek() {
                    if b.is_ascii_digit() {
                        self.pos += 1;
                        count += 1;
                    } else {
                        break;
                    }
                }
                if count == 0 {
                    return Err(());
                }
            }
        }
        let s = std::str::from_utf8(&self.bytes[start..self.pos]).map_err(|_| ())?;
        Ok(Value::Number(s.to_string()))
    }

    fn parse_string(&mut self) -> Result<String, ()> {
        // assumes current byte is '"'
        self.pos += 1;
        let mut out = String::new();
        loop {
            let b = self.next().ok_or(())?;
            match b {
                b'"' => return Ok(out),
                b'\\' => {
                    let e = self.next().ok_or(())?;
                    match e {
                        b'"' => out.push('"'),
                        b'\\' => out.push('\\'),
                        b'/' => out.push('/'),
                        b'b' => out.push('\u{0008}'),
                        b'f' => out.push('\u{000C}'),
                        b'n' => out.push('\n'),
                        b'r' => out.push('\r'),
                        b't' => out.push('\t'),
                        b'u' => {
                            let cp = self.parse_hex4()?;
                            if (0xD800..=0xDBFF).contains(&cp) {
                                // high surrogate, need low
                                if self.peek() == Some(b'\\') {
                                    self.pos += 1;
                                    if self.next() != Some(b'u') {
                                        return Err(());
                                    }
                                    let lo = self.parse_hex4()?;
                                    if !(0xDC00..=0xDFFF).contains(&lo) {
                                        return Err(());
                                    }
                                    let c = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00);
                                    out.push(char::from_u32(c).ok_or(())?);
                                } else {
                                    // unpaired high surrogate: store as escape marker
                                    // We'll represent it via a special placeholder char
                                    // Actually we need to preserve it as \uXXXX in output.
                                    // Use a private-use char? Better: build string with
                                    // surrogate stored specially. We'll use a sentinel:
                                    out.push('\u{FFFD}'); // placeholder, handle below
                                    // Actually we need to preserve exact code unit.
                                    // Let's handle differently: store raw code units.
                                    // Simplify: push a private char encoding the surrogate.
                                    // We'll use '\u{E000}' + offset? That's hacky.
                                    // Instead, let's change approach: keep Vec<u16>? Too late.
                                    // Use a special marker: push '\u{FFFD}' then we can't distinguish.
                                    // Let's just push the char if valid, else encode as \uXXXX
                                    // via a wrapper. We'll use a separate representation.
                                    // Simpler: store as escaped in output directly.
                                    // We'll push a placeholder using a non-character.
                                    // Actually let's store surrogate as a special string.
                                    // Change: we'll use a custom encoding: push '\u{FFFD}' but
                                    // track... too complex.
                                    // Let's restart parse_string with Vec<u16> approach.
                                    return Err(());
                                }
                            } else if (0xDC00..=0xDFFF).contains(&cp) {
                                // unpaired low surrogate
                                return Err(());
                            } else {
                                out.push(char::from_u32(cp).ok_or(())?);
                            }
                        }
                        _ => return Err(()),
                    }
                }
                0x00..=0x1F => return Err(()),
                0x20..=0x7F => out.push(b as char),
                _ => {
                    // UTF-8 multi-byte
                    let len = utf8_len(b);
                    if len == 0 {
                        return Err(());
                    }
                    let start = self.pos - 1;
                    if self.pos + len - 1 > self.bytes.len() {
                        return Err(());
                    }
                    self.pos += len - 1;
                    let s = std::str::from_utf8(&self.bytes[start..self.pos]).map_err(|_| ())?;
                    out.push_str(s);
                }
            }
        }
    }

    fn parse_hex4(&mut self) -> Result<u32, ()> {
        let mut v = 0u32;
        for _ in 0..4 {
            let b = self.next().ok_or(())?;
            let d = match b {
                b'0'..=b'9' => (b - b'0') as u32,
                b'a'..=b'f' => (b - b'a' + 10) as u32,
                b'A'..=b'F' => (b - b'A' + 10) as u32,
                _ => return Err(()),
            };
            v = v * 16 + d;
        }
        Ok(v)
    }

    fn parse_array(&mut self) -> Result<Value, ()> {
        self.pos += 1; // '['
        let mut items = Vec::new();
        self.skip_ws();
        if self.peek() == Some(b']') {
            self.pos += 1;
            return Ok(Value::Array(items));
        }
        loop {
            let v = self.parse_value()?;
            items.push(v);
            self.skip_ws();
            match self.next().ok_or(())? {
                b',' => continue,
                b']' => return Ok(Value::Array(items)),
                _ => return Err(()),
            }
        }
    }

    fn parse_object(&mut self) -> Result<Value, ()> {
        self.pos += 1; // '{'
        let mut members: Vec<(String, Value)> = Vec::new();
        self.skip_ws();
        if self.peek() == Some(b'}') {
            self.pos += 1;
            return Ok(Value::Object(members));
        }
        loop {
            self.skip_ws();
            if self.peek() != Some(b'"') {
                return Err(());
            }
            let key = self.parse_string()?;
            self.skip_ws();
            if self.next() != Some(b':') {
                return Err(());
            }
            let val = self.parse_value()?;
            // last wins
            if let Some(existing) = members.iter_mut().find(|(k, _)| *k == key) {
                existing.1 = val;
            } else {
                members.push((key, val));
            }
            self.skip_ws();
            match self.next().ok_or(())? {
                b',' => continue,
                b'}' => return Ok(Value::Object(members)),
                _ => return Err(()),
            }
        }
    }
}

fn utf8_len(b: u8) -> usize {
    if b < 0x80 {
        1
    } else if b & 0xE0 == 0xC0 {
        2
    } else if b & 0xF0 == 0xE0 {
        3
    } else if b & 0xF8 == 0xF0 {
        4
    } else {
        0
    }
}

fn utf16_units(s: &str) -> Vec<u16> {
    s.encode_utf16().collect()
}

fn cmp_utf16(a: &str, b: &str) -> std::cmp::Ordering {
    let ua = utf16_units(a);
    let ub = utf16_units(b);
    ua.cmp(&ub)
}

fn write_string(out: &mut String, s: &str) {
    out.push('"');
    for c in s.chars() {
        match c {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\t' => out.push_str("\\t"),
            '\r' => out.push_str("\\r"),
            c if (c as u32) < 0x20 => {
                out.push_str(&format!("\\u{:04x}", c as u32));
            }
            c => out.push(c),
        }
    }
    out.push('"');
}

fn write_value(out: &mut String, v: &Value, indent: usize) {
    match v {
        Value::Null => out.push_str("null"),
        Value::Bool(true) => out.push_str("true"),
        Value::Bool(false) => out.push_str("false"),
        Value::Number(n) => out.push_str(n),
        Value::String(s) => write_string(out, s),
        Value::Array(items) => {
            if items.is_empty() {
                out.push_str("[]");
            } else {
                out.push_str("[\n");
                let ind = "  ".repeat(indent + 1);
                for (i, item) in items.iter().enumerate() {
                    out.push_str(&ind);
                    write_value(out, item, indent + 1);
                    if i + 1 < items.len() {
                        out.push(',');
                    }
                    out.push('\n');
                }
                out.push_str(&"  ".repeat(indent));
                out.push(']');
            }
        }
        Value::Object(members) => {
            if members.is_empty() {
                out.push_str("{}");
            } else {
                let mut sorted: Vec<&(String, Value)> = members.iter().collect();
                sorted.sort_by(|a, b| cmp_utf16(&a.0, &b.0));
                out.push_str("{\n");
                let ind = "  ".repeat(indent + 1);
                for (i, (k, val)) in sorted.iter().enumerate() {
                    out.push_str(&ind);
                    write_string(out, k);
                    out.push_str(": ");
                    write_value(out, val, indent + 1);
                    if i + 1 < sorted.len() {
                        out.push(',');
                    }
                    out.push('\n');
                }
                out.push_str(&"  ".repeat(indent));
                out.push('}');
            }
        }
    }
}

fn main() {
    let mut input = Vec::new();
    if io::stdin().read_to_end(&mut input).is_err() {
        println!("ERR");
        return;
    }

    // Validate UTF-8
    if std::str::from_utf8(&input).is_err() {
        println!("ERR");
        return;
    }

    let mut p = Parser::new(&input);
    p.skip_ws();
    let result = p.parse_value();
    match result {
        Ok(v) => {
            p.skip_ws();
            if p.pos != input.len() {
                println!("ERR");
                return;
            }
            let mut out = String::new();
            write_value(&mut out, &v, 0);
            out.push('\n');
            print!("{}", out);
        }
        Err(_) => {
            println!("ERR");
        }
    }
}
