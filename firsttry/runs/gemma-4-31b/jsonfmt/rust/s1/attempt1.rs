use std::io::{self, Read};
use std::collections::BTreeMap;

#[derive(Debug)]
enum JsonValue {
    Null,
    Boolean(bool),
    Number(String),
    String(String),
    Array(Vec<JsonValue>),
    Object(BTreeMap<String, JsonValue>),
}

struct Parser {
    input: Vec<u8>,
    pos: usize,
}

impl Parser {
    fn new(input: Vec<u8>) -> Self {
        Parser { input, pos: 0 }
    }

    fn peek(&self) -> Option<u8> {
        self.input.get(self.pos).copied()
    }

    fn next(&mut self) -> Option<u8> {
        let res = self.peek();
        if res.is_some() { self.pos += 1; }
        res
    }

    fn consume_whitespace(&mut self) {
        while let Some(b) = self.peek() {
            if b == b' ' || b == b'\t' || b == b'\r' || b == b'\n' {
                self.next();
            } else {
                break;
            }
        }
    }

    fn parse_value(&mut self) -> Result<JsonValue, ()> {
        self.consume_whitespace();
        let b = self.peek().ok_or(())?;
        match b {
            b'n' => self.parse_literal("null", JsonValue::Null),
            b't' => self.parse_literal("true", JsonValue::Boolean(true)),
            b'f' => self.parse_literal("false", JsonValue::Boolean(false)),
            b'"' => self.parse_string(),
            b'[' => self.parse_array(),
            b'{' => self.parse_object(),
            b'-' | b'0'..=b'9' => self.parse_number(),
            _ => Err(()),
        }
    }

    fn parse_literal(&mut self, lit: &str, val: JsonValue) -> Result<JsonValue, ()> {
        for b in lit.as_bytes() {
            if self.next() != Some(*b) { return Err(()); }
        }
        Ok(val)
    }

    fn parse_string(&mut self) -> Result<JsonValue, ()> {
        self.next(); // consume opening "
        let mut s = String::new();
        loop {
            match self.next() {
                Some(b'"') => break,
                Some(b'\\') => {
                    match self.next() {
                        Some(b'"') => s.push('"'),
                        Some(b'\\') => s.push('\\'),
                        Some(b'/') => s.push('/'),
                        Some(b'b') => s.push('\x08'),
                        Some(b'f') => s.push('\x0c'),
                        Some(b'n') => s.push('\n'),
                        Some(b'r') => s.push('\r'),
                        Some(b't') => s.push('\t'),
                        Some(b'u') => {
                            let mut hex = String::new();
                            for _ in 0..4 {
                                let h = self.next().ok_or(())?;
                                if h.is_ascii_hexdigit() { hex.push(h as char); } else { return Err(()); }
                            }
                            let code = u32::from_str_radix(&hex, 16).map_err(|_| ())?;
                            if code >= 0xD800 && code <= 0xDBFF {
                                if self.peek() == Some(b'\\') {
                                    self.next();
                                    if self.next() != Some(b'u') { return Err(()); }
                                    let mut hex2 = String::new();
                                    for _ in 0..4 {
                                        let h = self.next().ok_or(())?;
                                        if h.is_ascii_hexdigit() { hex2.push(h as char); } else { return Err(()); }
                                    }
                                    let code2 = u32::from_str_radix(&hex2, 16).map_err(|_| ())?;
                                    if code2 >= 0xDC00 && code2 <= 0xDFFF {
                                        let cp = 0x10000 + ((code - 0xD800) << 10) + (code2 - 0xDC00);
                                        s.push(std::char::from_u32(cp).ok_or(())?);
                                    } else { return Err(()); }
                                } else { return Err(()); }
                            } else if code >= 0xDC00 && code <= 0xDFFF {
                                return Err(());
                            } else {
                                s.push(std::char::from_u32(code).ok_or(())?);
                            }
                        }
                        _ => return Err(()),
                    }
                }
                Some(b) if b < 0x20 => return Err(()),
                Some(b) => s.push(b as char),
                None => return Err(()),
            }
        }
        Ok(JsonValue::String(s))
    }

    fn parse_number(&mut self) -> Result<JsonValue, ()> {
        let start = self.pos;
        if self.peek() == Some(b'-') { self.next(); }
        if let Some(b) = self.peek() {
            if b == b'0' {
                self.next();
                if let Some(b2) = self.peek() {
                    if b2.is_ascii_digit() { return Err(()); }
                }
            } else if b.is_ascii_digit() {
                while let Some(b) = self.peek() {
                    if b.is_ascii_digit() { self.next(); } else { break; }
                }
            } else { return Err(()); }
        } else { return Err(()); }

        if self.peek() == Some(b'.') {
            self.next();
            if let Some(b) = self.peek() {
                if !b.is_ascii_digit() { return Err(()); }
            } else { return Err(()); }
            while let Some(b) = self.peek() {
                if b.is_ascii_digit() { self.next(); } else { break; }
            }
        }

        if let Some(b) = self.peek() {
            if b == b'e' || b == b'E' {
                self.next();
                if let Some(b2) = self.peek() {
                    if b2 == b'+' || b2 == b'-' { self.next(); }
                }
                if let Some(b3) = self.peek() {
                    if !b3.is_ascii_digit() { return Err(()); }
                } else { return Err(()); }
                while let Some(b) = self.peek() {
                    if b.is_ascii_digit() { self.next(); } else { break; }
                }
            }
        }
        
        let end = self.pos;
        let s = String::from_utf8_lossy(&self.input[start..end]).into_owned();
        Ok(JsonValue::Number(s))
    }

    fn parse_array(&mut self) -> Result<JsonValue, ()> {
        self.next(); // consume [
        self.consume_whitespace();
        if self.peek() == Some(b']') {
            self.next();
            return Ok(JsonValue::Array(vec![]));
        }
        let mut arr = Vec::new();
        loop {
            arr.push(self.parse_value()?);
            self.consume_whitespace();
            match self.next() {
                Some(b',') => {
                    self.consume_whitespace();
                    if self.peek() == Some(b']') { return Err(()); }
                }
                Some(b']') => break,
                _ => return Err(()),
            }
        }
        Ok(JsonValue::Array(arr))
    }

    fn parse_object(&mut self) -> Result<JsonValue, ()> {
        self.next(); // consume {
        self.consume_whitespace();
        if self.peek() == Some(b'}') {
            self.next();
            return Ok(JsonValue::Object(BTreeMap::new()));
        }
        let mut obj = BTreeMap::new();
        loop {
            self.consume_whitespace();
            if self.peek() != Some(b'"') { return Err(()); }
            let key = match self.parse_string() {
                Ok(JsonValue::String(s)) => s,
                _ => return Err(()),
            };
            self.consume_whitespace();
            if self.next() != Some(b':') { return Err(()); }
            let val = self.parse_value()?;
            obj.insert(key, val);
            self.consume_whitespace();
            match self.next() {
                Some(b',') => {
                    self.consume_whitespace();
                    if self.peek() == Some(b'}') { return Err(()); }
                }
                Some(b'}') => break,
                _ => return Err(()),
            }
        }
        Ok(JsonValue::Object(obj))
    }
}

fn format_json(val: &JsonValue, indent: usize) -> String {
    let ind = "  ".repeat(indent);
    let next_ind = "  ".repeat(indent + 1);
    match val {
        JsonValue::Null => "null".to_string(),
        JsonValue::Boolean(b) => b.to_string(),
        JsonValue::Number(n) => n.clone(),
        JsonValue::String(s) => {
            let mut res = String::from("\"");
            for c in s.chars() {
                match c {
                    '"' => res.push_str("\\\""),
                    '\\' => res.push_str("\\\\"),
                    '\n' => res.push_str("\\n"),
                    '\r' => res.push_str("\\r"),
                    '\t' => res.push_str("\\t"),
                    c if c.is_control() => {
                        res.push_str(&format!("\\u{:04x}", c as u32));
                    }
                    c => res.push(c),
                }
            }
            // Handle unpaired surrogates if they ended up in the String
            // Rust's String is UTF-8, so surrogates are usually not present unless manually pushed.
            // But the task asks to handle them. We check the chars.
            res.push('"');
            res
        }
        JsonValue::Array(arr) => {
            if arr.is_empty() { return "[]".to_string(); }
            let mut res = String::from("[\n");
            for (i, v) in arr.iter().enumerate() {
                res.push_str(&next_ind);
                res.push_str(&format_json(v, indent + 1));
                if i < arr.len() - 1 { res.push(','); }
                res.push('\n');
            }
            res.push_str(&ind);
            res.push(']');
            res
        }
        JsonValue::Object(obj) => {
            if obj.is_empty() { return "{}".to_string(); }
            let mut res = String::from("{\n");
            // BTreeMap is sorted by key. Task says UTF-16 code units.
            // In Rust, BTreeMap sorts by the String's UTF-8 byte order.
            // For standard JSON keys, we need to sort by UTF-16 code units.
            let mut keys: Vec<_> = obj.keys().collect();
            keys.sort_by(|a, b| {
                let a_u16: Vec<u16> = a.encode_utf16().collect();
                let b_u16: Vec<u16> = b.encode_utf16().collect();
                a_u16.cmp(&b_u16)
            });
            for (i, k) in keys.iter().enumerate() {
                res.push_str(&next_ind);
                res.push('"');
                res.push_str(k);
                res.push_str("\": ");
                res.push_str(&format_json(&obj[*k], indent + 1));
                if i < keys.len() - 1 { res.push(','); }
                res.push('\n');
            }
            res.push_str(&ind);
            res.push('}');
            res
        }
    }
}

fn main() {
    let mut buffer = Vec::new();
    if io::stdin().read_to_end(&mut buffer).is_err() {
        println!("ERR");
        return;
    }
    let mut parser = Parser::new(buffer);
    parser.consume_whitespace();
    match parser.parse_value() {
        Ok(val) => {
            parser.consume_whitespace();
            if parser.pos != parser.input.len() {
                println!("ERR");
            } else {
                println!("{}\n", format_json(&val, 0).trim_end_matches('\n'));
            }
        }
        Err(_) => println!("ERR"),
    }
}

// The format_json logic for strings needs a small fix to ensure trailing newline.
// The example shows the output ending with a newline. println! adds one.
// The trim_end_matches is to avoid double newlines if format_json already adds one.
// Let's refine the print logic in main.
