use std::io::{self, Read, Write};

// ---------- JSON value representation ----------
enum Value {
    Null,
    Bool(bool),
    Number(String),
    String(String),
    Array(Vec<Value>),
    Object(Vec<(String, Value)>),
}

// ---------- Parser ----------
struct Parser<'a> {
    s: &'a [u8],
    i: usize,
}

impl<'a> Parser<'a> {
    fn new(s: &'a [u8]) -> Self {
        Parser { s, i: 0 }
    }

    fn peek(&self) -> Option<u8> {
        if self.i < self.s.len() {
            Some(self.s[self.i])
        } else {
            None
        }
    }

    fn skip_ws(&mut self) {
        while let Some(c) = self.peek() {
            if c == b' ' || c == b'\t' || c == b'\r' || c == b'\n' {
                self.i += 1;
            } else {
                break;
            }
        }
    }

    fn parse(&mut self) -> Result<Value, ()> {
        self.skip_ws();
        let v = self.parse_value()?;
        self.skip_ws();
        if self.i != self.s.len() {
            return Err(());
        }
        Ok(v)
    }

    fn parse_value(&mut self) -> Result<Value, ()> {
        match self.peek() {
            None => Err(()),
            Some(b'{') => self.parse_object(),
            Some(b'[') => self.parse_array(),
            Some(b'"') => {
                let s = self.parse_string()?;
                Ok(Value::String(s))
            }
            Some(b't') => {
                self.expect_lit("true")?;
                Ok(Value::Bool(true))
            }
            Some(b'f') => {
                self.expect_lit("false")?;
                Ok(Value::Bool(false))
            }
            Some(b'n') => {
                self.expect_lit("null")?;
                Ok(Value::Null)
            }
            Some(c) if c == b'-' || (c >= b'0' && c <= b'9') => {
                let s = self.parse_number()?;
                Ok(Value::Number(s))
            }
            _ => Err(()),
        }
    }

    fn expect_lit(&mut self, lit: &str) -> Result<(), ()> {
        let bytes = lit.as_bytes();
        if self.i + bytes.len() > self.s.len() {
            return Err(());
        }
        for &b in bytes {
            if self.s[self.i] != b {
                return Err(());
            }
            self.i += 1;
        }
        Ok(())
    }

    fn parse_object(&mut self) -> Result<Value, ()> {
        self.i += 1; // consume '{'
        let mut members: Vec<(String, Value)> = Vec::new();
        self.skip_ws();
        if self.peek() == Some(b'}') {
            self.i += 1;
            return Ok(Value::Object(members));
        }
        loop {
            self.skip_ws();
            if self.peek() != Some(b'"') {
                return Err(());
            }
            let key = self.parse_string()?;
            self.skip_ws();
            if self.peek() != Some(b':') {
                return Err(());
            }
            self.i += 1;
            self.skip_ws();
            let val = self.parse_value()?;
            // last value wins
            if let Some(pos) = members.iter().position(|(k, _)| k == &key) {
                members[pos].1 = val;
            } else {
                members.push((key, val));
            }
            self.skip_ws();
            match self.peek() {
                Some(b',') => {
                    self.i += 1;
                    self.skip_ws();
                    if self.peek() == Some(b'}') {
                        return Err(()); // trailing comma
                    }
                }
                Some(b'}') => {
                    self.i += 1;
                    break;
                }
                _ => return Err(()),
            }
        }
        Ok(Value::Object(members))
    }

    fn parse_array(&mut self) -> Result<Value, ()> {
        self.i += 1; // consume '['
        let mut items: Vec<Value> = Vec::new();
        self.skip_ws();
        if self.peek() == Some(b']') {
            self.i += 1;
            return Ok(Value::Array(items));
        }
        loop {
            self.skip_ws();
            let v = self.parse_value()?;
            items.push(v);
            self.skip_ws();
            match self.peek() {
                Some(b',') => {
                    self.i += 1;
                    self.skip_ws();
                    if self.peek() == Some(b']') {
                        return Err(()); // trailing comma
                    }
                }
                Some(b']') => {
                    self.i += 1;
                    break;
                }
                _ => return Err(()),
            }
        }
        Ok(Value::Array(items))
    }

    fn parse_number(&mut self) -> Result<String, ()> {
        let start = self.i;
        if self.peek() == Some(b'-') {
            self.i += 1;
        }
        // int part
        match self.peek() {
            Some(b'0') => {
                self.i += 1;
            }
            Some(c) if c >= b'1' && c <= b'9' => {
                self.i += 1;
                while let Some(c) = self.peek() {
                    if c >= b'0' && c <= b'9' {
                        self.i += 1;
                    } else {
                        break;
                    }
                }
            }
            _ => return Err(()),
        }
        // frac
        if self.peek() == Some(b'.') {
            self.i += 1;
            let mut cnt = 0;
            while let Some(c) = self.peek() {
                if c >= b'0' && c <= b'9' {
                    self.i += 1;
                    cnt += 1;
                } else {
                    break;
                }
            }
            if cnt == 0 {
                return Err(());
            }
        }
        // exp
        if let Some(c) = self.peek() {
            if c == b'e' || c == b'E' {
                self.i += 1;
                if let Some(c) = self.peek() {
                    if c == b'+' || c == b'-' {
                        self.i += 1;
                    }
                }
                let mut cnt = 0;
                while let Some(c) = self.peek() {
                    if c >= b'0' && c <= b'9' {
                        self.i += 1;
                        cnt += 1;
                    } else {
                        break;
                    }
                }
                if cnt == 0 {
                    return Err(());
                }
            }
        }
        Ok(String::from_utf8_lossy(&self.s[start..self.i]).into_owned())
    }

    fn parse_string(&mut self) -> Result<String, ()> {
        self.i += 1; // consume '"'
        let mut out = String::new();
        loop {
            let c = match self.peek() {
                Some(c) => c,
                None => return Err(()),
            };
            self.i += 1;
            match c {
                b'"' => return Ok(out),
                b'\\' => {
                    let e = match self.peek() {
                        Some(e) => e,
                        None => return Err(()),
                    };
                    self.i += 1;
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
                            if cp >= 0xD800 && cp <= 0xDBFF {
                                // high surrogate: expect low
                                if self.peek() != Some(b'\\') {
                                    return Err(());
                                }
                                self.i += 1;
                                if self.peek() != Some(b'u') {
                                    return Err(());
                                }
                                self.i += 1;
                                let lo = self.parse_hex4()?;
                                if lo < 0xDC00 || lo > 0xDFFF {
                                    return Err(());
                                }
                                let combined = 0x10000
                                    + ((cp - 0xD800) << 10)
                                    + (lo - 0xDC00);
                                out.push(char::from_u32(combined).ok_or(())?);
                            } else if cp >= 0xDC00 && cp <= 0xDFFF {
                                return Err(());
                            } else {
                                out.push(char::from_u32(cp).ok_or(())?);
                            }
                        }
                        _ => return Err(()),
                    }
                }
                c if c < 0x20 => return Err(()),
                c => {
                    // part of a UTF-8 sequence; collect full char
                    let start = self.i - 1;
                    let need = utf8_len(c);
                    if need == 0 || start + need > self.s.len() {
                        return Err(());
                    }
                    let slice = &self.s[start..start + need];
                    let st = std::str::from_utf8(slice).map_err(|_| ())?;
                    out.push_str(st);
                    self.i = start + need;
                }
            }
        }
    }

    fn parse_hex4(&mut self) -> Result<u32, ()> {
        if self.i + 4 > self.s.len() {
            return Err(());
        }
        let mut v: u32 = 0;
        for k in 0..4 {
            let c = self.s[self.i + k];
            let d = match c {
                b'0'..=b'9' => c - b'0',
                b'a'..=b'f' => c - b'a' + 10,
                b'A'..=b'F' => c - b'A' + 10,
                _ => return Err(()),
            };
            v = v * 16 + d as u32;
        }
        self.i += 4;
        Ok(v)
    }
}

fn utf8_len(b: u8) -> usize {
    if b < 0x80 {
        1
    } else if b >= 0xC2 && b <= 0xDF {
        2
    } else if b >= 0xE0 && b <= 0xEF {
        3
    } else if b >= 0xF0 && b <= 0xF4 {
        4
    } else {
        0
    }
}

// ---------- Output ----------
fn write_value(v: &Value, out: &mut String, indent: usize) {
    match v {
        Value::Null => out.push_str("null"),
        Value::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
        Value::Number(n) => out.push_str(n),
        Value::String(s) => write_string(s, out),
        Value::Array(items) => {
            if items.is_empty() {
                out.push_str("[]");
                return;
            }
            out.push('[');
            out.push('\n');
            let inner = indent + 2;
            for (idx, item) in items.iter().enumerate() {
                push_indent(out, inner);
                write_value(item, out, inner);
                if idx + 1 < items.len() {
                    out.push(',');
                }
                out.push('\n');
            }
            push_indent(out, indent);
            out.push(']');
        }
        Value::Object(members) => {
            if members.is_empty() {
                out.push_str("{}");
                return;
            }
            let mut sorted: Vec<&(String, Value)> = members.iter().collect();
            sorted.sort_by(|a, b| cmp_utf16(&a.0, &b.0));
            out.push('{');
            out.push('\n');
            let inner = indent + 2;
            for (idx, (k, val)) in sorted.iter().enumerate() {
                push_indent(out, inner);
                write_string(k, out);
                out.push_str(": ");
                write_value(val, out, inner);
                if idx + 1 < sorted.len() {
                    out.push(',');
                }
                out.push('\n');
            }
            push_indent(out, indent);
            out.push('}');
        }
    }
}

fn push_indent(out: &mut String, n: usize) {
    for _ in 0..n {
        out.push(' ');
    }
}

fn write_string(s: &str, out: &mut String) {
    out.push('"');
    for ch in s.chars() {
        match ch {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\t' => out.push_str("\\t"),
            '\r' => out.push_str("\\r"),
            c if (c as u32) < 0x20 => {
                out.push_str(&format!("\\u{:04x}", c as u32));
            }
            c if (c as u32) >= 0xD800 && (c as u32) <= 0xDFFF => {
                out.push_str(&format!("\\u{:04x}", c as u32));
            }
            c => out.push(c),
        }
    }
    out.push('"');
}

fn cmp_utf16(a: &str, b: &str) -> std::cmp::Ordering {
    let ai = a.encode_utf16().collect::<Vec<u16>>();
    let bi = b.encode_utf16().collect::<Vec<u16>>();
    ai.cmp(&bi)
}

// ---------- Main ----------
fn main() {
    let mut input = Vec::new();
    if io::stdin().read_to_end(&mut input).is_err() {
        println!("ERR");
        return;
    }
    let parser = Parser::new(&input);
    let result = parser.parse();
    match result {
        Ok(v) => {
            let mut out = String::new();
            write_value(&v, &mut out, 0);
            out.push('\n');
            let stdout = io::stdout();
            let mut lock = stdout.lock();
            lock.write_all(out.as_bytes()).ok();
        }
        Err(_) => {
            println!("ERR");
        }
    }
}
