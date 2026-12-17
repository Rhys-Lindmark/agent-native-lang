use std::io::{self, Read};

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

    fn skip_ws(&mut self) {
        while let Some(b) = self.peek() {
            if b == b' ' || b == b'\t' || b == b'\r' || b == b'\n' {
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
                Ok(Value::String(s))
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
            Some(b'-') | Some(b'0'..=b'9') => self.parse_number(),
            _ => Err(()),
        }
    }

    fn expect_lit(&mut self, lit: &[u8]) -> Result<(), ()> {
        if self.bytes.len() >= self.pos + lit.len()
            && &self.bytes[self.pos..self.pos + lit.len()] == lit
        {
            self.pos += lit.len();
            Ok(())
        } else {
            Err(())
        }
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
                if let Some(b) = self.peek() {
                    if b.is_ascii_digit() {
                        return Err(());
                    }
                }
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
        // fraction
        if self.peek() == Some(b'.') {
            self.pos += 1;
            match self.peek() {
                Some(b'0'..=b'9') => {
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
        }
        // exponent
        if let Some(b) = self.peek() {
            if b == b'e' || b == b'E' {
                self.pos += 1;
                if let Some(b) = self.peek() {
                    if b == b'+' || b == b'-' {
                        self.pos += 1;
                    }
                }
                match self.peek() {
                    Some(b'0'..=b'9') => {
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
            let b = self.peek().ok_or(())?;
            if b == b'"' {
                self.pos += 1;
                return Ok(out);
            } else if b == b'\\' {
                self.pos += 1;
                let esc = self.peek().ok_or(())?;
                self.pos += 1;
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
                                if self.peek() == Some(b'u') {
                                    self.pos += 1;
                                    let lo = self.parse_hex4()?;
                                    if (0xDC00..=0xDFFF).contains(&lo) {
                                        let c = 0x10000
                                            + ((cp - 0xD800) << 10)
                                            + (lo - 0xDC00);
                                        out.push(char::from_u32(c).ok_or(())?);
                                    } else {
                                        // unpaired high surrogate
                                        out.push('\u{FFFD}'); // placeholder; handled later
                                        // Actually we must preserve as unpaired surrogate
                                        // But Rust char cannot hold surrogates.
                                        // We'll handle differently: store surrogate marker.
                                        return Err(());
                                    }
                                } else {
                                    return Err(());
                                }
                            } else {
                                return Err(());
                            }
                        } else if (0xDC00..=0xDFFF).contains(&cp) {
                            return Err(());
                        } else {
                            out.push(char::from_u32(cp).ok_or(())?);
                        }
                    }
                    _ => return Err(()),
                }
            } else if b < 0x20 {
                return Err(());
            } else if b < 0x80 {
                out.push(b as char);
                self.pos += 1;
            } else {
                // multi-byte UTF-8
                let start = self.pos;
                let len = utf8_len(b).ok_or(())?;
                if self.pos + len > self.bytes.len() {
                    return Err(());
                }
                let s = std::str::from_utf8(&self.bytes[start..start + len])
                    .map_err(|_| ())?;
                out.push_str(s);
                self.pos += len;
            }
        }
    }

    fn parse_hex4(&mut self) -> Result<u32, ()> {
        let mut v = 0u32;
        for _ in 0..4 {
            let b = self.peek().ok_or(())?;
            let d = match b {
                b'0'..=b'9' => (b - b'0') as u32,
                b'a'..=b'f' => (b - b'a' + 10) as u32,
                b'A'..=b'F' => (b - b'A' + 10) as u32,
                _ => return Err(()),
            };
            v = v * 16 + d;
            self.pos += 1;
        }
        Ok(v)
    }

    fn parse_array(&mut self) -> Result<Value, ()> {
        self.pos += 1; // '['
        self.skip_ws();
        let mut items = Vec::new();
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
        self.skip_ws();
        let mut members: Vec<(String, Value)> = Vec::new();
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
            let val = self.parse_value()?;
            // last wins
            if let Some(existing) = members.iter_mut().find(|(k, _)| *k == key) {
                existing.1 = val;
            } else {
                members.push((key, val));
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

fn escape_string(s: &str, out: &mut String) {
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

fn sort_key(s: &str) -> Vec<u16> {
    s.encode_utf16().collect()
}

fn render(v: &Value, indent: usize, out: &mut String) {
    match v {
        Value::Null => out.push_str("null"),
        Value::Bool(true) => out.push_str("true"),
        Value::Bool(false) => out.push_str("false"),
        Value::Number(n) => out.push_str(n),
        Value::String(s) => escape_string(s, out),
        Value::Array(items) => {
            if items.is_empty() {
                out.push_str("[]");
            } else {
                out.push_str("[\n");
                for (i, item) in items.iter().enumerate() {
                    for _ in 0..(indent + 1) * 2 {
                        out.push(' ');
                    }
                    render(item, indent + 1, out);
                    if i + 1 < items.len() {
                        out.push(',');
                    }
                    out.push('\n');
                }
                for _ in 0..indent * 2 {
                    out.push(' ');
                }
                out.push(']');
            }
        }
        Value::Object(members) => {
            if members.is_empty() {
                out.push_str("{}");
            } else {
                let mut sorted: Vec<&(String, Value)> = members.iter().collect();
                sorted.sort_by(|a, b| sort_key(&a.0).cmp(&sort_key(&b.0)));
                out.push_str("{\n");
                for (i, (k, val)) in sorted.iter().enumerate() {
                    for _ in 0..(indent + 1) * 2 {
                        out.push(' ');
                    }
                    escape_string(k, out);
                    out.push_str(": ");
                    render(val, indent + 1, out);
                    if i + 1 < sorted.len() {
                        out.push(',');
                    }
                    out.push('\n');
                }
                for _ in 0..indent * 2 {
                    out.push(' ');
                }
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
    let mut parser = Parser::new(&input);
    let result = parser.parse_value();
    match result {
        Ok(v) => {
            parser.skip_ws();
            if parser.pos != input.len() {
                println!("ERR");
                return;
            }
            let mut out = String::new();
            render(&v, 0, &mut out);
            out.push('\n');
            print!("{}", out);
        }
        Err(_) => {
            println!("ERR");
        }
    }
}
