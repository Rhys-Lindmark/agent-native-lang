use std::io::{self, Read, Write};

#[derive(Clone, Debug)]
enum Value {
    Null,
    Bool(bool),
    Number(String),
    String(String),
    Array(Vec<Value>),
    Object(Vec<(String, Value)>),
}

struct Parser<'a> {
    input: &'a [u8],
    pos: usize,
}

impl<'a> Parser<'a> {
    fn new(input: &'a [u8]) -> Self {
        Parser { input, pos: 0 }
    }

    fn peek(&self) -> Option<u8> {
        self.input.get(self.pos).copied()
    }

    fn advance(&mut self) -> Option<u8> {
        let c = self.peek();
        if c.is_some() {
            self.pos += 1;
        }
        c
    }

    fn skip_ws(&mut self) {
        while let Some(c) = self.peek() {
            if c == b' ' || c == b'\t' || c == b'\r' || c == b'\n' {
                self.pos += 1;
            } else {
                break;
            }
        }
    }

    fn parse_value(&mut self) -> Result<Value, ()> {
        self.skip_ws();
        match self.peek() {
            None => Err(()),
            Some(b'n') => {
                self.expect_lit(b"null")?;
                Ok(Value::Null)
            }
            Some(b't') => {
                self.expect_lit(b"true")?;
                Ok(Value::Bool(true))
            }
            Some(b'f') => {
                self.expect_lit(b"false")?;
                Ok(Value::Bool(false))
            }
            Some(b'"') => {
                let s = self.parse_string()?;
                Ok(Value::String(s))
            }
            Some(b'[') => self.parse_array(),
            Some(b'{') => self.parse_object(),
            Some(b'-') | Some(b'0'..=b'9') => self.parse_number(),
            _ => Err(()),
        }
    }

    fn expect_lit(&mut self, lit: &[u8]) -> Result<(), ()> {
        if self.input.len() - self.pos < lit.len() {
            return Err(());
        }
        if &self.input[self.pos..self.pos + lit.len()] == lit {
            self.pos += lit.len();
            Ok(())
        } else {
            Err(())
        }
    }

    fn parse_array(&mut self) -> Result<Value, ()> {
        self.advance(); // [
        let mut items = Vec::new();
        self.skip_ws();
        if self.peek() == Some(b']') {
            self.advance();
            return Ok(Value::Array(items));
        }
        loop {
            let v = self.parse_value()?;
            items.push(v);
            self.skip_ws();
            match self.peek() {
                Some(b',') => {
                    self.advance();
                }
                Some(b']') => {
                    self.advance();
                    return Ok(Value::Array(items));
                }
                _ => return Err(()),
            }
        }
    }

    fn parse_object(&mut self) -> Result<Value, ()> {
        self.advance(); // {
        let mut members: Vec<(String, Value)> = Vec::new();
        self.skip_ws();
        if self.peek() == Some(b'}') {
            self.advance();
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
            self.advance();
            let v = self.parse_value()?;
            // last wins
            if let Some(slot) = members.iter_mut().find(|(k, _)| *k == key) {
                slot.1 = v;
            } else {
                members.push((key, v));
            }
            self.skip_ws();
            match self.peek() {
                Some(b',') => {
                    self.advance();
                }
                Some(b'}') => {
                    self.advance();
                    return Ok(Value::Object(members));
                }
                _ => return Err(()),
            }
        }
    }

    fn parse_number(&mut self) -> Result<Value, ()> {
        let start = self.pos;
        if self.peek() == Some(b'-') {
            self.advance();
        }
        // int part
        match self.peek() {
            Some(b'0') => {
                self.advance();
                if let Some(c) = self.peek() {
                    if c.is_ascii_digit() {
                        return Err(());
                    }
                }
            }
            Some(b'1'..=b'9') => {
                while let Some(c) = self.peek() {
                    if c.is_ascii_digit() {
                        self.advance();
                    } else {
                        break;
                    }
                }
            }
            _ => return Err(()),
        }
        // frac
        if self.peek() == Some(b'.') {
            self.advance();
            let mut any = false;
            while let Some(c) = self.peek() {
                if c.is_ascii_digit() {
                    self.advance();
                    any = true;
                } else {
                    break;
                }
            }
            if !any {
                return Err(());
            }
        }
        // exp
        if let Some(c) = self.peek() {
            if c == b'e' || c == b'E' {
                self.advance();
                if let Some(c) = self.peek() {
                    if c == b'+' || c == b'-' {
                        self.advance();
                    }
                }
                let mut any = false;
                while let Some(c) = self.peek() {
                    if c.is_ascii_digit() {
                        self.advance();
                        any = true;
                    } else {
                        break;
                    }
                }
                if !any {
                    return Err(());
                }
            }
        }
        let text = std::str::from_utf8(&self.input[start..self.pos])
            .map_err(|_| ())?
            .to_string();
        Ok(Value::Number(text))
    }

    fn parse_string(&mut self) -> Result<String, ()> {
        // assumes peek == '"'
        self.advance();
        let mut out = String::new();
        loop {
            let c = self.advance().ok_or(())?;
            match c {
                b'"' => return Ok(out),
                b'\\' => {
                    let e = self.advance().ok_or(())?;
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
                                // high surrogate, try to read low
                                if self.peek() == Some(b'\\')
                                    && self.input.get(self.pos + 1) == Some(&b'u')
                                {
                                    let save = self.pos;
                                    self.advance(); // backslash
                                    self.advance(); // u
                                    let lo = self.parse_hex4()?;
                                    if (0xDC00..=0xDFFF).contains(&lo) {
                                        let c = 0x10000
                                            + ((cp - 0xD800) << 10)
                                            + (lo - 0xDC00);
                                        out.push(char::from_u32(c).ok_or(())?);
                                    } else {
                                        // unpaired high; emit replacement, reprocess lo
                                        out.push('\u{FFFD}');
                                        self.pos = save;
                                        // continue outer loop; next iteration handles \uXXXX normally
                                    }
                                } else {
                                    out.push('\u{FFFD}');
                                }
                            } else if (0xDC00..=0xDFFF).contains(&cp) {
                                out.push('\u{FFFD}');
                            } else {
                                out.push(char::from_u32(cp).ok_or(())?);
                            }
                        }
                        _ => return Err(()),
                    }
                }
                0x00..=0x1F => return Err(()),
                _ => {
                    // UTF-8 decode: we need to handle multi-byte
                    // c is first byte
                    if c < 0x80 {
                        out.push(c as char);
                    } else {
                        // determine length
                        let len = if c & 0xE0 == 0xC0 {
                            2
                        } else if c & 0xF0 == 0xE0 {
                            3
                        } else if c & 0xF8 == 0xF0 {
                            4
                        } else {
                            return Err(());
                        };
                        let start = self.pos - 1;
                        if start + len > self.input.len() {
                            return Err(());
                        }
                        let slice = &self.input[start..start + len];
                        let s = std::str::from_utf8(slice).map_err(|_| ())?;
                        // ensure it's exactly one char
                        let mut chars = s.chars();
                        let ch = chars.next().ok_or(())?;
                        if chars.next().is_some() {
                            return Err(());
                        }
                        out.push(ch);
                        self.pos = start + len;
                    }
                }
            }
        }
    }

    fn parse_hex4(&mut self) -> Result<u32, ()> {
        let mut v = 0u32;
        for _ in 0..4 {
            let c = self.advance().ok_or(())?;
            let d = match c {
                b'0'..=b'9' => (c - b'0') as u32,
                b'a'..=b'f' => (c - b'a' + 10) as u32,
                b'A'..=b'F' => (c - b'A' + 10) as u32,
                _ => return Err(()),
            };
            v = v * 16 + d;
        }
        Ok(v)
    }
}

fn utf16_cmp(a: &str, b: &str) -> std::cmp::Ordering {
    let mut ai = a.encode_utf16();
    let mut bi = b.encode_utf16();
    loop {
        match (ai.next(), bi.next()) {
            (None, None) => return std::cmp::Ordering::Equal,
            (None, Some(_)) => return std::cmp::Ordering::Less,
            (Some(_), None) => return std::cmp::Ordering::Greater,
            (Some(x), Some(y)) => {
                if x != y {
                    return x.cmp(&y);
                }
            }
        }
    }
}

fn write_string(out: &mut String, s: &str) {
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
            for (i, item) in items.iter().enumerate() {
                for _ in 0..indent + 2 {
                    out.push(' ');
                }
                write_value(out, item, indent + 2);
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
            sorted.sort_by(|a, b| utf16_cmp(&a.0, &b.0));
            out.push_str("{\n");
            for (i, (k, v)) in sorted.iter().enumerate() {
                for _ in 0..indent + 2 {
                    out.push(' ');
                }
                write_string(out, k);
                out.push_str(": ");
                write_value(out, v, indent + 2);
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
    let mut p = Parser::new(&input);
    let result = (|| -> Result<Value, ()> {
        let v = p.parse_value()?;
        p.skip_ws();
        if p.pos != p.input.len() {
            return Err(());
        }
        Ok(v)
    })();

    let stdout = io::stdout();
    let mut lock = stdout.lock();
    match result {
        Ok(v) => {
            let mut out = String::new();
            write_value(&mut out, &v, 0);
            out.push('\n');
            let _ = lock.write_all(out.as_bytes());
        }
        Err(_) => {
            let _ = lock.write_all(b"ERR\n");
        }
    }
}
