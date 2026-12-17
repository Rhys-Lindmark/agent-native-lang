#![allow(non_snake_case)]
use std::collections::BTreeMap;
use std::io::{self, Read, Write};

#[derive(Debug, Clone)]
enum JsonValue {
    Object(BTreeMap<String, JsonValue>),
    Array(Vec<JsonValue>),
    String(String),
    Number(String),
    Bool(bool),
    Null,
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

    fn advance(&mut self) -> Option<u8> {
        let c = self.peek();
        if c.is_some() {
            self.pos += 1;
        }
        c
    }

    fn skip_whitespace(&mut self) {
        while let Some(c) = self.peek() {
            if !c.is_ascii_whitespace() {
                break;
            }
            self.pos += 1;
        }
    }

    fn parse(&mut self) -> Result<JsonValue, &'static str> {
        self.skip_whitespace();
        match self.peek() {
            Some(b'{') => self.parse_object(),
            Some(b'[') => self.parse_array(),
            Some(b'"') => self.parse_string(),
            Some(b't') => self.parse_true(),
            Some(b'f') => self.parse_false(),
            Some(b'n') => self.parse_null(),
            Some(c) if c.is_ascii_digit() || c == b'-' => self.parse_number(),
            _ => Err("Invalid JSON"),
        }
    }

    fn parse_object(&mut self) -> Result<JsonValue, &'static str> {
        if self.advance() != Some(b'{') {
            return Err("Expected '{'");
        }

        self.skip_whitespace();
        let mut obj = BTreeMap::new();

        if let Some(b'}') = self.peek() {
            self.advance();
            return Ok(JsonValue::Object(obj));
        }

        loop {
            self.skip_whitespace();
            let key = self.parse_string()?.as_string()?;

            self.skip_whitespace();
            if self.advance() != Some(b':') {
                return Err("Expected ':'");
            }

            self.skip_whitespace();
            let value = self.parse()?;
            obj.insert(key, value);

            self.skip_whitespace();
            match self.advance() {
                Some(b'}') => break,
                Some(b',') => continue,
                _ => return Err("Expected ',' or '}'"),
            }
        }

        Ok(JsonValue::Object(obj))
    }

    fn parse_array(&mut self) -> Result<JsonValue, &'static str> {
        if self.advance() != Some(b'[') {
            return Err("Expected '['");
        }

        self.skip_whitespace();
        let mut arr = Vec::new();

        if let Some(b']') = self.peek() {
            self.advance();
            return Ok(JsonValue::Array(arr));
        }

        loop {
            self.skip_whitespace();
            let value = self.parse()?;
            arr.push(value);

            self.skip_whitespace();
            match self.advance() {
                Some(b']') => break,
                Some(b',') => continue,
                _ => return Err("Expected ',' or ']'"),
            }
        }

        Ok(JsonValue::Array(arr))
    }

    fn parse_string(&mut self) -> Result<JsonValue, &'static str> {
        if self.advance() != Some(b'"') {
            return Err("Expected '\"'");
        }

        let mut s = String::new();
        let mut escape = false;

        while let Some(c) = self.advance() {
            match (c, escape) {
                (b'"', false) => break,
                (b'\\', false) => escape = true,
                (b'u', true) => {
                    let hex = self.parse_hex(4)?;
                    let code = u16::from_str_radix(hex, 16).map_err(|_| "Invalid unicode escape")?;
                    s.push(std::char::from_u32(code as u32).ok_or("Invalid unicode")?);
                    escape = false;
                }
                (b'n', true) => {
                    s.push('\n');
                    escape = false;
                }
                (b'r', true) => {
                    s.push('\r');
                    escape = false;
                }
                (b't', true) => {
                    s.push('\t');
                    escape = false;
                }
                (b'"', true) => {
                    s.push('"');
                    escape = false;
                }
                (b'\\', true) => {
                    s.push('\\');
                    escape = false;
                }
                (c, false) if c < 0x20 => return Err("Invalid control character in string"),
                (c, false) => s.push(c as char),
                _ => return Err("Invalid escape sequence"),
            }
        }

        Ok(JsonValue::String(s))
    }

    fn parse_hex(&mut self, len: usize) -> Result<&str, &'static str> {
        let start = self.pos;
        for _ in 0..len {
            if !self.advance().map_or(false, |c| c.is_ascii_hexdigit()) {
                return Err("Invalid hex escape");
            }
        }
        std::str::from_utf8(&self.input[start..self.pos]).map_err(|_| "Invalid UTF-8")
    }

    fn parse_true(&mut self) -> Result<JsonValue, &'static str> {
        let bytes = b"true";
        for &b in bytes {
            if self.advance() != Some(b) {
                return Err("Expected 'true'");
            }
        }
        Ok(JsonValue::Bool(true))
    }

    fn parse_false(&mut self) -> Result<JsonValue, &'static str> {
        let bytes = b"false";
        for &b in bytes {
            if self.advance() != Some(b) {
                return Err("Expected 'false'");
            }
        }
        Ok(JsonValue::Bool(false))
    }

    fn parse_null(&mut self) -> Result<JsonValue, &'static str> {
        let bytes = b"null";
        for &b in bytes {
            if self.advance() != Some(b) {
                return Err("Expected 'null'");
            }
        }
        Ok(JsonValue::Null)
    }

    fn parse_number(&mut self) -> Result<JsonValue, &'static str> {
        let start = self.pos;
        let mut has_decimal = false;
        let mut has_exponent = false;

        if self.peek() == Some(b'-') {
            self.advance();
        }

        while let Some(c) = self.peek() {
            match c {
                b'0' => {
                    self.advance();
                    if let Some(b'0'..=b'9') = self.peek() {
                        return Err("Leading zero");
                    }
                }
                b'1'..=b'9' => {
                    self.advance();
                    while let Some(b'0'..=b'9') = self.peek() {
                        self.advance();
                    }
                }
                b'.' => {
                    if has_decimal || has_exponent {
                        return Err("Invalid number format");
                    }
                    has_decimal = true;
                    self.advance();
                    if !matches!(self.peek(), Some(b'0'..=b'9')) {
                        return Err("Invalid number format");
                    }
                    while let Some(b'0'..=b'9') = self.peek() {
                        self.advance();
                    }
                }
                b'e' | b'E' => {
                    if has_exponent {
                        return Err("Invalid number format");
                    }
                    has_exponent = true;
                    self.advance();
                    if matches!(self.peek(), Some(b'+' | b'-')) {
                        self.advance();
                    }
                    if !matches!(self.peek(), Some(b'0'..=b'9')) {
                        return Err("Invalid number format");
                    }
                    while let Some(b'0'..=b'9') = self.peek() {
                        self.advance();
                    }
                }
                _ => break,
            }
        }

        let num_str = std::str::from_utf8(&self.input[start..self.pos])
            .map_err(|_| "Invalid UTF-8")?
            .to_string();
        Ok(JsonValue::Number(num_str))
    }
}

impl JsonValue {
    fn as_string(&self) -> Result<String, &'static str> {
        match self {
            JsonValue::String(s) => Ok(s.clone()),
            _ => Err("Not a string"),
        }
    }

    fn format_canonical(&self, f: &mut impl Write, indent: usize) -> io::Result<()> {
        match self {
            JsonValue::Object(map) => {
                if map.is_empty() {
                    write!(f, "{{}}")
                } else {
                    writeln!(f, "{{")?;
                    for (i, (k, v)) in map.iter().enumerate() {
                        write!(f, "{:indent$}\"{}\": ", "", k, indent = indent + 2)?;
                        v.format_canonical(f, indent + 2)?;
                        if i < map.len() - 1 {
                            writeln!(f, ",")?;
                        } else {
                            writeln!(f)?;
                        }
                    }
                    write!(f, "{:indent$}}}", "", indent = indent)
                }
            }
            JsonValue::Array(arr) => {
                if arr.is_empty() {
                    write!(f, "[]")
                } else {
                    writeln!(f, "[")?;
                    for (i, v) in arr.iter().enumerate() {
                        write!(f, "{:indent$}", "", indent = indent + 2)?;
                        v.format_canonical(f, indent + 2)?;
                        if i < arr.len() - 1 {
                            writeln!(f, ",")?;
                        } else {
                            writeln!(f)?;
                        }
                    }
                    write!(f, "{:indent$}]", "", indent = indent)
                }
            }
            JsonValue::String(s) => {
                write!(f, "\"")?;
                for c in s.chars() {
                    match c {
                        '"' => write!(f, "\\\"")?,
                        '\\' => write!(f, "\\\\")?,
                        '\n' => write!(f, "\\n")?,
                        '\r' => write!(f, "\\r")?,
                        '\t' => write!(f, "\\t")?,
                        c if c as u32 >= 0x20 => write!(f, "{}", c)?,
                        _ => write!(f, "\\u{:04x}", c as u32)?,
                    }
                }
                write!(f, "\"")
            }
            JsonValue::Number(n) => write!(f, "{}", n),
            JsonValue::Bool(b) => write!(f, "{}", b),
            JsonValue::Null => write!(f, "null"),
        }
    }
}

fn main() {
    let mut input = Vec::new();
    io::stdin().read_to_end(&mut input).unwrap();

    let mut parser = Parser::new(input);
    let value = match parser.parse() {
        Ok(v) => v,
        Err(_) => {
            println!("ERR");
            return;
        }
    };

    // Check for trailing garbage
    parser.skip_whitespace();
    if parser.peek().is_some() {
        println!("ERR");
        return;
    }

    let mut output = Vec::new();
    value.format_canonical(&mut output, 0).unwrap();
    writeln!(output).unwrap();

    io::stdout().write_all(&output).unwrap();
}
