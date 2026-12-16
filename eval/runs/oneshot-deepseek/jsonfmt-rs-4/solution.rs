use std::io::{self, Read};

#[derive(Debug, Clone)]
enum Value {
    Null,
    Bool(bool),
    Number(String),
    Str(String),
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
            Some(b'{') => self.parse_object(),
            Some(b'[') => self.parse_array(),
            Some(b'"') => {
                let s = self.parse_string()?;
                Ok(Value::Str(s))
            }
            Some(b't') => {
                self.expect_lit(b"true")?;
                Ok(Value::Bool(true))
            }
            Some(b'f') => {
                self.expect_lit(b"false")?;
                Ok(Value::Bool(false))
            }
            Some(b'n') => {
                self.expect_lit(b"null")?;
                Ok(Value::Null)
            }
            Some(c) if c == b'-' || (c >= b'0' && c <= b'9') => self.parse_number(),
            _ => Err(()),
        }
    }

    fn expect_lit(&mut self, lit: &[u8]) -> Result<(), ()> {
        if self.bytes.len() - self.pos < lit.len() {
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
        // integer part
        match self.peek() {
            Some(b'0') => {
                self.pos += 1;
                // no leading zeros
                if let Some(c) = self.peek() {
                    if c >= b'0' && c <= b'9' {
                        return Err(());
                    }
                }
            }
            Some(c) if c >= b'1' && c <= b'9' => {
                self.pos += 1;
                while let Some(c) = self.peek() {
                    if c >= b'0' && c <= b'9' {
                        self.pos += 1;
                    } else {
                        break;
                    }
                }
            }
            _ => return Err(()),
        }
        // fraction
        if self.peek() == Some(b'.') {
            self.pos += 1;
            let mut any = false;
            while let Some(c) = self.peek() {
                if c >= b'0' && c <= b'9' {
                    self.pos += 1;
                    any = true;
                } else {
                    break;
                }
            }
            if !any {
                return Err(());
            }
        }
        // exponent
        if let Some(c) = self.peek() {
            if c == b'e' || c == b'E' {
                self.pos += 1;
                if let Some(s) = self.peek() {
                    if s == b'+' || s == b'-' {
                        self.pos += 1;
                    }
                }
                let mut any = false;
                while let Some(c) = self.peek() {
                    if c >= b'0' && c <= b'9' {
                        self.pos += 1;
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
        let text = std::str::from_utf8(&self.bytes[start..self.pos])
            .map_err(|_| ())?
            .to_string();
        Ok(Value::Number(text))
    }

    fn parse_string(&mut self) -> Result<String, ()> {
        // assumes current byte is '"'
        self.pos += 1;
        let mut out = String::new();
        loop {
            let c = self.peek().ok_or(())?;
            if c == b'"' {
                self.pos += 1;
                return Ok(out);
            } else if c == b'\\' {
                self.pos += 1;
                let e = self.peek().ok_or(())?;
                self.pos += 1;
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
                            if self.peek() != Some(b'\\') {
                                return Err(());
                            }
                            self.pos += 1;
                            if self.peek() != Some(b'u') {
                                return Err(());
                            }
                            self.pos += 1;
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
            } else if c < 0x20 {
                return Err(());
            } else {
                // decode a UTF-8 char
                let s = std::str::from_utf8(&self.bytes[self.pos..]).map_err(|_| ())?;
                let ch = s.chars().next().ok_or(())?;
                out.push(ch);
                self.pos += ch.len_utf8();
            }
        }
    }

    fn parse_hex4(&mut self) -> Result<u32, ()> {
        let mut v = 0u32;
        for _ in 0..4 {
            let c = self.peek().ok_or(())?;
            self.pos += 1;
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
            match self.peek() {
                Some(b',') => {
                    self.pos += 1;
                }
                Some(b']') => {
                    self.pos += 1;
                    return Ok(Value::Array(items));
                }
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
            if self.peek() != Some(b':') {
                return Err(());
            }
            self.pos += 1;
            let v = self.parse_value()?;
            // last wins
            if let Some(existing) = members.iter_mut().find(|(k, _)| *k == key) {
                existing.1 = v;
            } else {
                members.push((key, v));
            }
            self.skip_ws();
            match self.peek() {
                Some(b',') => {
                    self.pos += 1;
                }
                Some(b'}') => {
                    self.pos += 1;
                    return Ok(Value::Object(members));
                }
                _ => return Err(()),
            }
        }
    }
}

fn sort_key(s: &str) -> Vec<u16> {
    s.encode_utf16().collect()
}

fn write_value(out: &mut String, v: &Value, indent: usize) {
    match v {
        Value::Null => out.push_str("null"),
        Value::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
        Value::Number(n) => out.push_str(n),
        Value::Str(s) => write_string(out, s),
        Value::Array(items) => {
            if items.is_empty() {
                out.push_str("[]");
                return;
            }
            out.push_str("[\n");
            for (i, item) in items.iter().enumerate() {
                push_indent(out, indent + 1);
                write_value(out, item, indent + 1);
                if i + 1 < items.len() {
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
            sorted.sort_by(|a, b| sort_key(&a.0).cmp(&sort_key(&b.0)));
            out.push_str("{\n");
            for (i, (k, val)) in sorted.iter().enumerate() {
                push_indent(out, indent + 1);
                write_string(out, k);
                out.push_str(": ");
                write_value(out, val, indent + 1);
                if i + 1 < sorted.len() {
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
        out.push_str("  ");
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

fn main() {
    let mut input = Vec::new();
    if io::stdin().read_to_end(&mut input).is_err() {
        println!("ERR");
        return;
    }
    // Validate UTF-8? JSON is UTF-8. We handle byte-level parsing.
    let mut p = Parser::new(&input);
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
