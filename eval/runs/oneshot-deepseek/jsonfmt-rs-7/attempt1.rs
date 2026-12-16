use std::io::{self, Read, Write};

#[derive(Debug, Clone)]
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

    fn advance(&mut self) -> Option<u8> {
        let b = self.peek();
        if b.is_some() {
            self.pos += 1;
        }
        b
    }

    fn skip_ws(&mut self) {
        while let Some(b) = self.peek() {
            match b {
                b' ' | b'\t' | b'\r' | b'\n' => {
                    self.pos += 1;
                }
                _ => break,
            }
        }
    }

    fn parse_value(&mut self) -> Result<Value, ()> {
        self.skip_ws();
        match self.peek() {
            Some(b'{') => self.parse_object(),
            Some(b'[') => self.parse_array(),
            Some(b'"') => {
                let s = self.parse_string()?;
                Ok(Value::String(s))
            }
            Some(b't') => {
                self.expect_literal(b"true")?;
                Ok(Value::Bool(true))
            }
            Some(b'f') => {
                self.expect_literal(b"false")?;
                Ok(Value::Bool(false))
            }
            Some(b'n') => {
                self.expect_literal(b"null")?;
                Ok(Value::Null)
            }
            Some(b'-') | Some(b'0'..=b'9') => self.parse_number(),
            _ => Err(()),
        }
    }

    fn expect_literal(&mut self, lit: &[u8]) -> Result<(), ()> {
        for &c in lit {
            if self.advance() != Some(c) {
                return Err(());
            }
        }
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
                while let Some(b'0'..=b'9') = self.peek() {
                    self.pos += 1;
                }
            }
            _ => return Err(()),
        }
        if self.peek() == Some(b'.') {
            self.pos += 1;
            match self.peek() {
                Some(b'0'..=b'9') => {
                    self.pos += 1;
                    while let Some(b'0'..=b'9') = self.peek() {
                        self.pos += 1;
                    }
                }
                _ => return Err(()),
            }
        }
        if let Some(b'e') | Some(b'E') = self.peek() {
            self.pos += 1;
            if let Some(b'+') | Some(b'-') = self.peek() {
                self.pos += 1;
            }
            match self.peek() {
                Some(b'0'..=b'9') => {
                    self.pos += 1;
                    while let Some(b'0'..=b'9') = self.peek() {
                        self.pos += 1;
                    }
                }
                _ => return Err(()),
            }
        }
        let s = std::str::from_utf8(&self.bytes[start..self.pos]).map_err(|_| ())?;
        Ok(Value::Number(s.to_string()))
    }

    fn parse_string(&mut self) -> Result<String, ()> {
        // assumes current char is '"'
        self.pos += 1;
        let mut out = String::new();
        loop {
            let b = match self.advance() {
                Some(b) => b,
                None => return Err(()),
            };
            match b {
                b'"' => return Ok(out),
                b'\\' => {
                    let e = match self.advance() {
                        Some(e) => e,
                        None => return Err(()),
                    };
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
                                // expect low surrogate
                                if self.advance() != Some(b'\\') {
                                    return Err(());
                                }
                                if self.advance() != Some(b'u') {
                                    return Err(());
                                }
                                let lo = self.parse_hex4()?;
                                if !(0xDC00..=0xDFFF).contains(&lo) {
                                    return Err(());
                                }
                                let c = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00);
                                out.push(char::from_u32(c).ok_or(())?);
                            } else if (0xDC00..=0xDFFF).contains(&cp) {
                                return Err(());
                            } else {
                                out.push(char::from_u32(cp).ok_or(())?);
                            }
                        }
                        _ => return Err(()),
                    }
                }
                0x00..=0x1F => return Err(()),
                _ => {
                    // UTF-8 handling: b is a byte. We need to collect the whole char.
                    // Since we already consumed b, we need to figure out how many more bytes.
                    let len = utf8_len(b);
                    if len == 0 {
                        return Err(());
                    }
                    let mut buf = [0u8; 4];
                    buf[0] = b;
                    for i in 1..len {
                        match self.advance() {
                            Some(c) => buf[i] = c,
                            None => return Err(()),
                        }
                    }
                    let s = std::str::from_utf8(&buf[..len]).map_err(|_| ())?;
                    out.push_str(s);
                }
            }
        }
    }

    fn parse_hex4(&mut self) -> Result<u32, ()> {
        let mut v: u32 = 0;
        for _ in 0..4 {
            let b = self.advance().ok_or(())?;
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
            match self.advance() {
                Some(b',') => {
                    self.skip_ws();
                    // trailing comma check: next must not be ']'
                    if self.peek() == Some(b']') {
                        return Err(());
                    }
                    continue;
                }
                Some(b']') => return Ok(Value::Array(items)),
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
            if self.advance() != Some(b':') {
                return Err(());
            }
            let v = self.parse_value()?;
            // last wins: remove existing key
            if let Some(idx) = members.iter().position(|(k, _)| k == &key) {
                members.remove(idx);
            }
            members.push((key, v));
            self.skip_ws();
            match self.advance() {
                Some(b',') => {
                    self.skip_ws();
                    if self.peek() == Some(b'}') {
                        return Err(());
                    }
                    continue;
                }
                Some(b'}') => return Ok(Value::Object(members)),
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

fn utf16_key(s: &str) -> Vec<u16> {
    s.encode_utf16().collect()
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
                return;
            }
            out.push_str("[\n");
            let inner = indent + 2;
            for (i, item) in items.iter().enumerate() {
                for _ in 0..inner {
                    out.push(' ');
                }
                write_value(out, item, inner);
                if i + 1 < items.len() {
                    out.push(',');
                }
                out.push('\n');
            }
            for _ in 0..indent {
                out.push(' ');
            }
            out.push(']');
        }
        Value::Object(members) => {
            if members.is_empty() {
                out.push_str("{}");
                return;
            }
            let mut sorted: Vec<&(String, Value)> = members.iter().collect();
            sorted.sort_by(|a, b| utf16_key(&a.0).cmp(&utf16_key(&b.0)));
            out.push_str("{\n");
            let inner = indent + 2;
            for (i, (k, val)) in sorted.iter().enumerate() {
                for _ in 0..inner {
                    out.push(' ');
                }
                write_string(out, k);
                out.push_str(": ");
                write_value(out, val, inner);
                if i + 1 < sorted.len() {
                    out.push(',');
                }
                out.push('\n');
            }
            for _ in 0..indent {
                out.push(' ');
            }
            out.push('}');
        }
    }
}

fn main() {
    let mut input = Vec::new();
    if io::stdin().read_to_end(&mut input).is_err() {
        println!("ERR");
        return;
    }
    let result = (|| -> Result<Value, ()> {
        let mut p = Parser::new(&input);
        p.skip_ws();
        let v = p.parse_value()?;
        p.skip_ws();
        if p.pos != input.len() {
            return Err(());
        }
        Ok(v)
    })();

    let mut out = String::new();
    match result {
        Ok(v) => {
            write_value(&mut out, &v, 0);
            out.push('\n');
        }
        Err(()) => {
            out.push_str("ERR\n");
        }
    }
    let stdout = io::stdout();
    let mut lock = stdout.lock();
    let _ = lock.write_all(out.as_bytes());
}
