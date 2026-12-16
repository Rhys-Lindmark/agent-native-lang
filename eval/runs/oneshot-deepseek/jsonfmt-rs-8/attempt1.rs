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

    fn next(&mut self) -> Option<u8> {
        let b = self.bytes.get(self.pos).copied();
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

    fn parse_value(&mut self) -> Option<Value> {
        self.skip_ws();
        let b = self.peek()?;
        match b {
            b'n' => {
                self.expect_lit(b"null")?;
                Some(Value::Null)
            }
            b't' => {
                self.expect_lit(b"true")?;
                Some(Value::Bool(true))
            }
            b'f' => {
                self.expect_lit(b"false")?;
                Some(Value::Bool(false))
            }
            b'"' => {
                let s = self.parse_string()?;
                Some(Value::String(s))
            }
            b'[' => {
                self.pos += 1;
                self.parse_array()
            }
            b'{' => {
                self.pos += 1;
                self.parse_object()
            }
            b'-' | b'0'..=b'9' => self.parse_number(),
            _ => None,
        }
    }

    fn expect_lit(&mut self, lit: &[u8]) -> Option<()> {
        if self.bytes.len() >= self.pos + lit.len()
            && &self.bytes[self.pos..self.pos + lit.len()] == lit
        {
            self.pos += lit.len();
            Some(())
        } else {
            None
        }
    }

    fn parse_array(&mut self) -> Option<Value> {
        let mut items = Vec::new();
        self.skip_ws();
        if self.peek() == Some(b']') {
            self.pos += 1;
            return Some(Value::Array(items));
        }
        loop {
            let v = self.parse_value()?;
            items.push(v);
            self.skip_ws();
            match self.next()? {
                b',' => continue,
                b']' => return Some(Value::Array(items)),
                _ => return None,
            }
        }
    }

    fn parse_object(&mut self) -> Option<Value> {
        let mut members: Vec<(String, Value)> = Vec::new();
        self.skip_ws();
        if self.peek() == Some(b'}') {
            self.pos += 1;
            return Some(Value::Object(members));
        }
        loop {
            self.skip_ws();
            if self.peek() != Some(b'"') {
                return None;
            }
            let key = self.parse_string()?;
            self.skip_ws();
            if self.next()? != b':' {
                return None;
            }
            let v = self.parse_value()?;
            // last wins
            if let Some(existing) = members.iter_mut().find(|(k, _)| *k == key) {
                existing.1 = v;
            } else {
                members.push((key, v));
            }
            self.skip_ws();
            match self.next()? {
                b',' => continue,
                b'}' => return Some(Value::Object(members)),
                _ => return None,
            }
        }
    }

    fn parse_number(&mut self) -> Option<Value> {
        let start = self.pos;
        if self.peek() == Some(b'-') {
            self.pos += 1;
        }
        // int part
        match self.peek()? {
            b'0' => {
                self.pos += 1;
                if let Some(b) = self.peek() {
                    if b.is_ascii_digit() {
                        return None;
                    }
                }
            }
            b'1'..=b'9' => {
                self.pos += 1;
                while let Some(b) = self.peek() {
                    if b.is_ascii_digit() {
                        self.pos += 1;
                    } else {
                        break;
                    }
                }
            }
            _ => return None,
        }
        // frac
        if self.peek() == Some(b'.') {
            self.pos += 1;
            match self.peek()? {
                b'0'..=b'9' => {}
                _ => return None,
            }
            while let Some(b) = self.peek() {
                if b.is_ascii_digit() {
                    self.pos += 1;
                } else {
                    break;
                }
            }
        }
        // exp
        if let Some(b) = self.peek() {
            if b == b'e' || b == b'E' {
                self.pos += 1;
                if let Some(sign) = self.peek() {
                    if sign == b'+' || sign == b'-' {
                        self.pos += 1;
                    }
                }
                match self.peek()? {
                    b'0'..=b'9' => {}
                    _ => return None,
                }
                while let Some(b) = self.peek() {
                    if b.is_ascii_digit() {
                        self.pos += 1;
                    } else {
                        break;
                    }
                }
            }
        }
        let s = std::str::from_utf8(&self.bytes[start..self.pos]).ok()?;
        Some(Value::Number(s.to_string()))
    }

    fn parse_string(&mut self) -> Option<String> {
        // expects current byte to be '"'
        if self.next()? != b'"' {
            return None;
        }
        let mut out = String::new();
        loop {
            let b = self.next()?;
            match b {
                b'"' => return Some(out),
                b'\\' => {
                    let esc = self.next()?;
                    match esc {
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
                                    if self.next()? != b'u' {
                                        return None;
                                    }
                                    let lo = self.parse_hex4()?;
                                    if !(0xDC00..=0xDFFF).contains(&lo) {
                                        return None;
                                    }
                                    let c = 0x10000
                                        + ((cp as u32 - 0xD800) << 10)
                                        + (lo as u32 - 0xDC00);
                                    out.push(char::from_u32(c)?);
                                } else {
                                    return None;
                                }
                            } else if (0xDC00..=0xDFFF).contains(&cp) {
                                return None;
                            } else {
                                out.push(char::from_u32(cp as u32)?);
                            }
                        }
                        _ => return None,
                    }
                }
                0x00..=0x1F => return None,
                0x20..=0x7F => out.push(b as char),
                _ => {
                    // UTF-8 multibyte
                    let len = utf8_len(b)?;
                    let start = self.pos - 1;
                    if start + len > self.bytes.len() {
                        return None;
                    }
                    self.pos = start + len;
                    let s = std::str::from_utf8(&self.bytes[start..start + len]).ok()?;
                    out.push_str(s);
                }
            }
        }
    }

    fn parse_hex4(&mut self) -> Option<u16> {
        let mut v: u16 = 0;
        for _ in 0..4 {
            let b = self.next()?;
            let d = match b {
                b'0'..=b'9' => b - b'0',
                b'a'..=b'f' => b - b'a' + 10,
                b'A'..=b'F' => b - b'A' + 10,
                _ => return None,
            };
            v = v * 16 + d as u16;
        }
        Some(v)
    }
}

fn utf8_len(b: u8) -> Option<usize> {
    if b < 0x80 {
        Some(1)
    } else if b & 0xE0 == 0xC0 {
        Some(2)
    } else if b & 0xF0 == 0xE0 {
        Some(3)
    } else if b & 0xF8 == 0xF0 {
        Some(4)
    } else {
        None
    }
}

fn parse(input: &[u8]) -> Option<Value> {
    let mut p = Parser::new(input);
    p.skip_ws();
    let v = p.parse_value()?;
    p.skip_ws();
    if p.pos != input.len() {
        return None;
    }
    Some(v)
}

fn sort_key(s: &str) -> Vec<u16> {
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
        Value::Number(s) => out.push_str(s),
        Value::String(s) => write_string(out, s),
        Value::Array(items) => {
            if items.is_empty() {
                out.push_str("[]");
                return;
            }
            out.push_str("[\n");
            let inner_indent = indent + 2;
            for (i, item) in items.iter().enumerate() {
                for _ in 0..inner_indent {
                    out.push(' ');
                }
                write_value(out, item, inner_indent);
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
            sorted.sort_by(|a, b| sort_key(&a.0).cmp(&sort_key(&b.0)));
            out.push_str("{\n");
            let inner_indent = indent + 2;
            for (i, (k, val)) in sorted.iter().enumerate() {
                for _ in 0..inner_indent {
                    out.push(' ');
                }
                write_string(out, k);
                out.push_str(": ");
                write_value(out, val, inner_indent);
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
    match parse(&input) {
        Some(v) => {
            let mut out = String::new();
            write_value(&mut out, &v, 0);
            out.push('\n');
            let _ = io::stdout().write_all(out.as_bytes());
        }
        None => {
            println!("ERR");
        }
    }
}
