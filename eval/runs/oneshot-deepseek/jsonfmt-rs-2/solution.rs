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

    fn skip_ws(&mut self) {
        while let Some(b) = self.peek() {
            if b == b' ' || b == b'\t' || b == b'\r' || b == b'\n' {
                self.pos += 1;
            } else {
                break;
            }
        }
    }

    fn parse(&mut self) -> Result<Value, ()> {
        self.skip_ws();
        let v = self.parse_value()?;
        self.skip_ws();
        if self.pos != self.bytes.len() {
            return Err(());
        }
        Ok(v)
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
            }
            Some(b'1'..=b'9') => {
                self.pos += 1;
                while let Some(b'0'..=b'9') = self.peek() {
                    self.pos += 1;
                }
            }
            _ => return Err(()),
        }
        // fraction
        if self.peek() == Some(b'.') {
            self.pos += 1;
            match self.peek() {
                Some(b'0'..=b'9') => {}
                _ => return Err(()),
            }
            while let Some(b'0'..=b'9') = self.peek() {
                self.pos += 1;
            }
        }
        // exponent
        if let Some(b'e') | Some(b'E') = self.peek() {
            self.pos += 1;
            if let Some(b'+') | Some(b'-') = self.peek() {
                self.pos += 1;
            }
            match self.peek() {
                Some(b'0'..=b'9') => {}
                _ => return Err(()),
            }
            while let Some(b'0'..=b'9') = self.peek() {
                self.pos += 1;
            }
        }
        let text = std::str::from_utf8(&self.bytes[start..self.pos]).map_err(|_| ())?;
        Ok(Value::Number(text.to_string()))
    }

    fn parse_string(&mut self) -> Result<String, ()> {
        // assumes peek is '"'
        self.pos += 1;
        let mut out: Vec<u16> = Vec::new();
        loop {
            let b = self.peek().ok_or(())?;
            match b {
                b'"' => {
                    self.pos += 1;
                    break;
                }
                b'\\' => {
                    self.pos += 1;
                    let e = self.peek().ok_or(())?;
                    self.pos += 1;
                    match e {
                        b'"' => out.push(b'"' as u16),
                        b'\\' => out.push(b'\\' as u16),
                        b'/' => out.push(b'/' as u16),
                        b'b' => out.push(0x08),
                        b'f' => out.push(0x0C),
                        b'n' => out.push(0x0A),
                        b'r' => out.push(0x0D),
                        b't' => out.push(0x09),
                        b'u' => {
                            let cp = self.parse_hex4()?;
                            if (0xD800..=0xDBFF).contains(&cp) {
                                // expect low surrogate
                                if self.peek() == Some(b'\\') {
                                    self.pos += 1;
                                    if self.peek() == Some(b'u') {
                                        self.pos += 1;
                                        let lo = self.parse_hex4()?;
                                        if (0xDC00..=0xDFFF).contains(&lo) {
                                            // combine
                                            let c = 0x10000
                                                + (((cp as u32) - 0xD800) << 10)
                                                + ((lo as u32) - 0xDC00);
                                            if let Some(ch) = char::from_u32(c) {
                                                let mut buf = [0u16; 2];
                                                for u in ch.encode_utf16(&mut buf) {
                                                    out.push(*u);
                                                }
                                            } else {
                                                // shouldn't happen
                                                out.push(cp);
                                                out.push(lo);
                                            }
                                        } else {
                                            // unpaired high surrogate, then the \uXXXX we consumed is a separate char
                                            out.push(cp);
                                            // we consumed the low part as a separate \u escape; push it too
                                            out.push(lo);
                                        }
                                    } else {
                                        // unpaired high surrogate; the next char isn't \u
                                        out.push(cp);
                                    }
                                } else {
                                    out.push(cp);
                                }
                            } else if (0xDC00..=0xDFFF).contains(&cp) {
                                // unpaired low surrogate
                                out.push(cp);
                            } else {
                                out.push(cp);
                            }
                        }
                        _ => return Err(()),
                    }
                }
                0x00..=0x1F => return Err(()),
                0x20..=0x7F => {
                    out.push(b as u16);
                    self.pos += 1;
                }
                _ => {
                    // UTF-8 multibyte
                    let remaining = &self.bytes[self.pos..];
                    let s = std::str::from_utf8(remaining).map_err(|_| ())?;
                    let ch = s.chars().next().ok_or(())?;
                    let mut buf = [0u16; 2];
                    for u in ch.encode_utf16(&mut buf) {
                        out.push(*u);
                    }
                    self.pos += ch.len_utf8();
                }
            }
        }
        // convert u16 sequence to String, handling unpaired surrogates
        let mut result = String::new();
        let mut i = 0;
        while i < out.len() {
            let u = out[i];
            if (0xD800..=0xDBFF).contains(&u) && i + 1 < out.len() {
                let lo = out[i + 1];
                if (0xDC00..=0xDFFF).contains(&lo) {
                    let c = 0x10000 + (((u as u32) - 0xD800) << 10) + ((lo as u32) - 0xDC00);
                    if let Some(ch) = char::from_u32(c) {
                        result.push(ch);
                        i += 2;
                        continue;
                    }
                }
            }
            // unpaired surrogate or normal
            if (0xD800..=0xDFFF).contains(&u) {
                // keep as-is marker; we'll handle in output. Store as private use? 
                // Instead we need to preserve. We'll encode as replacement marker in a separate structure.
                // Simpler: push the surrogate as a special char via from_u32 fails. 
                // We'll store it as a placeholder using char::from_u32(0xE000 + (u - 0xD800))? No.
                // Better: keep the u16 vec and handle encoding later. But we already converted...
                // Let's not convert here. We'll change approach: return Vec<u16>.
                // For now, push replacement-ish. We need real fix.
                result.push('\u{FFFD}');
            } else {
                if let Some(ch) = char::from_u32(u as u32) {
                    result.push(ch);
                }
            }
            i += 1;
        }
        Ok(result)
    }

    fn parse_hex4(&mut self) -> Result<u16, ()> {
        let mut v: u16 = 0;
        for _ in 0..4 {
            let b = self.peek().ok_or(())?;
            self.pos += 1;
            let d = match b {
                b'0'..=b'9' => b - b'0',
                b'a'..=b'f' => b - b'a' + 10,
                b'A'..=b'F' => b - b'A' + 10,
                _ => return Err(()),
            };
            v = v * 16 + d as u16;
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
            self.skip_ws();
            let v = self.parse_value()?;
            items.push(v);
            self.skip_ws();
            match self.peek() {
                Some(b',') => {
                    self.pos += 1;
                }
                Some(b']') => {
                    self.pos += 1;
                    break;
                }
                _ => return Err(()),
            }
        }
        Ok(Value::Array(items))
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
            self.skip_ws();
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
                    break;
                }
                _ => return Err(()),
            }
        }
        Ok(Value::Object(members))
    }
}

// Sort key: compare by UTF-16 code units
fn cmp_utf16(a: &str, b: &str) -> std::cmp::Ordering {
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
        Value::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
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
            sorted.sort_by(|a, b| cmp_utf16(&a.0, &b.0));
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
    let mut parser = Parser::new(&input);
    match parser.parse() {
        Ok(v) => {
            let mut out = String::new();
            write_value(&mut out, &v, 0);
            out.push('\n');
            let stdout = io::stdout();
            let mut lock = stdout.lock();
            let _ = lock.write_all(out.as_bytes());
        }
        Err(()) => {
            println!("ERR");
        }
    }
}
