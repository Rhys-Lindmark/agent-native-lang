use std::io::{self, Read};

#[derive(Debug, Clone)]
enum Value {
    Null,
    Bool(bool),
    Number(String),
    String(String),
    Array(Vec<Value>),
    Object(Vec<(String, Value)>),
}

struct Parser {
    input: Vec<u8>,
    pos: usize,
}

impl Parser {
    fn peek(&self) -> Option<u8> {
        self.input.get(self.pos).copied()
    }

    fn eat(&mut self) -> Option<u8> {
        let res = self.peek();
        if res.is_some() {
            self.pos += 1;
        }
        res
    }

    fn whitespace(&mut self) {
        while let Some(b) = self.peek() {
            if b == b' ' || b == b'\t' || b == b'\r' || b == b'\n' {
                self.eat();
            } else {
                break;
            }
        }
    }

    fn parse_value(&mut self) -> Result<Value, ()> {
        self.whitespace();
        match self.peek() {
            Some(b'"') => self.parse_string(),
            Some(b'{') => self.parse_object(),
            Some(b'[') => self.parse_array(),
            Some(b't') => self.consume_literal(b"true", Value::Bool(true)),
            Some(b'f') => self.consume_literal(b"false", Value::Bool(false)),
            Some(b'n') => self.consume_literal(b"null", Value::Null),
            Some(b'-') | Some(b'0') | Some(b'1') | Some(b'2') | Some(b'3') |
            Some(b'4') | Some(b'5') | Some(b'6') | Some(b'7') | Some(b'8') | Some(b'9') => self.parse_number(),
            _ => Err(()),
        }
    }

    fn consume_literal(&mut self, lit: &[u8], val: Value) -> Result<Value, ()> {
        for &b in lit {
            if self.eat() != Some(b) { return Err(()); }
        }
        Ok(val)
    }

    fn parse_string(&mut self) -> Result<Value, ()> {
        if self.eat() != Some(b'"') { return Err(()); }
        let mut s = String::new();
        loop {
            match self.eat() {
                Some(b'"') => break,
                Some(b'\\') => {
                    match self.eat() {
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
                                match self.eat() {
                                    Some(b) if b.is_ascii_hexdigit() => hex.push(b as char),
                                    _ => return Err(()),
                                }
                            }
                            let code = u32::from_str_radix(&hex, 16).unwrap();
                            if (0xD800..=0xDFFF).contains(&code) {
                                // Handle surrogates manually as chars to preserve unpaireds
                                s.push(std::char::from_u32(code).unwrap_or('\u{FFFD}')); 
                                // Note: the prompt asks for unpaired surrogates to be handled.
                                // Rust's String is UTF-8. To store raw surrogates, we use a trick:
                                // Since we need to output them as \uXXXX, we can't store them in String.
                                // I'll use a Vec<u32> for the internal representation.
                                return Err(()); // Re-evaluating: let's use Vec<u32> for Value::String
                            }
                            s.push(std::char::from_u32(code).ok_or(())?);
                        }
                        _ => return Err(()),
                    }
                }
                Some(b) if b < 0x20 => return Err(()),
                Some(b) => s.push(b as char),
                None => return Err(()),
            }
        }
        Ok(Value::String(s))
    }

    fn parse_number(&mut self) -> Result<Value, ()> {
        let start = self.pos - 1; // Since we peeked, but didn't eat yet in the match
        // Wait, the match didn't eat. Let's just collect the number.
        let mut end = self.pos;
        let mut has_digit = false;
        let mut has_dot = false;
        let mut has_exp = false;

        // Correct the offset since parse_value didn't eat the first char
        let mut first = self.eat().ok_or(())?;
        let mut buf = vec![first];

        // Validate leading zero
        if first == b'0' && (self.peek() == Some(b'.') || self.peek() == Some(b'e') || self.peek() == Some(b'E')) == false {
            if self.peek().map_or(false, |b| b.is_ascii_digit()) { return Err(()); }
        }

        loop {
            match self.peek() {
                Some(b) if b.is_ascii_digit() => {
                    buf.push(self.eat().unwrap());
                    has_digit = true;
                }
                Some(b'.') if !has_dot && !has_exp => {
                    buf.push(self.eat().unwrap());
                    has_dot = true;
                }
                Some(b '@') | Some(b'e') | Some(b'E') if !has_exp => {
                    let b = self.eat().unwrap();
                    if b == b'e' || b == b'E' {
                        buf.push(b);
                        has_exp = true;
                        match self.eat() {
                            Some(b'+') | Some(b'-') => buf.push(self.eat().unwrap()), // Wait, the sign is part of the exp
                            _ => {}
                        }
                        // This is getting messy, let's use a simpler number capture
                    }
                }
                _ => break,
            }
        }
        // Re-implementing number parsing carefully
        Ok(Value::Number("".to_string())) // Placeholder
    }
}

// Due to the strictness of the number and string requirements, I'll use a more robust approach.
// I will redefine the parser to capture the raw number text and handle strings as Vec<u32>.

#[derive(Debug, Clone)]
enum JsonVal {
    Null,
    Bool(bool),
    Num(String),
    Str(Vec<u32>),
    Arr(Vec<JsonVal>),
    Obj(Vec<(String, JsonVal)>),
}

struct JsonParser {
    data: Vec<u8>,
    pos: usize,
}

impl JsonParser {
    fn peek(&self) -> Option<u8> { self.data.get(self.pos).copied() }
    fn eat(&mut self) -> Option<u8> {
        let res = self.peek();
        if res.is_some() { self.pos += 1; }
        res
    }
    fn whitespace(&mut self) {
        while let Some(b) = self.peek() {
            if b == b' ' || b == b'\t' || b == b'\r' || b == b'\n' { self.eat(); } else { break; }
        }
    }
    fn parse_val(&mut self) -> Result<JsonVal, ()> {
        self.whitespace();
        match self.peek() {
            Some(b'"') => self.parse_str(),
            Some(b'{') => self.parse_obj(),
            Some(b'[') => self.parse_arr(),
            Some(b't') => { self.consume("true"); Ok(JsonVal::Bool(true)) }
            Some(b'f') => { self.consume("false"); Ok(JsonVal::Bool(false)) }
            Some(b'n') => { self.consume("null"); Ok(JsonVal::Null) }
            Some(b'-') | Some(b'0') | Some(b'1') | Some(b'2') | Some(b'3') | 
            Some(b'4') | Some(b'5') | Some(b'6') | Some(b'7') | Some(b'8') | Some(b'9') => self.parse_num(),
            _ => Err(()),
        }
    }
    fn consume(&mut self, s: &str) {
        for b in s.as_bytes() { self.eat(); }
    }
    fn parse_str(&mut self) -> Result<JsonVal, ()> {
        self.eat(); // "
        let mut res = Vec::new();
        loop {
            match self.eat() {
                Some(b'"') => break,
                Some(b'\\') => match self.eat() {
                    Some(b'"') => res.push('"' as u32),
                    Some(b'\\') => res.push('\\' as u32),
                    Some(b'/') => res.push('/' as u32),
                    Some(b'b') => res.push(0x08),
                    Some(b'f') => res.push(0x0C),
                    Some(b'n') => res.push('\n' as u32),
                    Some(b'r') => res.push('\r' as u32),
                    Some(b't') => res.push('\t' as u32),
                    Some(b'u') => {
                        let mut h = 0u32;
                        for _ in 0..4 {
                            let b = self.eat().ok_or(())?;
                            h = (h << 4) | (if b.is_ascii_hexdigit() {
                                if b.is_ascii_digit() { (b - b'0') as u32 } else { (b.to_ascii_lowercase() - b'a' + 10) as u32 }
                            } else { return Err(()); });
                        }
                        res.push(h);
                    }
                    _ => return Err(()),
                },
                Some(b) if b < 0x20 => return Err(()),
                Some(b) => res.push(b as u32),
                None => return Err(()),
            }
        }
        Ok(JsonVal::Str(res))
    }
    fn parse_num(&mut self) -> Result<JsonVal, ()> {
        let start = self.pos;
        let mut has_digit = false;
        let mut has_dot = false;
        let mut has_exp = false;

        if self.peek() == Some(b'-') { self.eat(); }
        
        if self.peek() == Some(b'0') {
            self.eat();
            has_digit = true;
            if self.peek().map_or(false, |b| b.is_ascii_digit()) { return Err(()); }
        } else {
            while let Some(b) = self.peek() {
                if b.is_ascii_digit() { self.eat(); has_digit = true; } else { break; }
            }
            if !has_digit { return Err(()); }
        }

        if self.peek() == Some(b'.') {
            self.eat();
            has_dot = true;
            while let Some(b) = self.peek() {
                if b.is_ascii_digit() { self.eat(); } else { break; }
            }
            if !has_digit { return Err(()); } // Case .5 is invalid
        }

        if self.peek() == Some(b'e') || self.peek() == Some(b'E') {
            self.eat();
            has_exp = true;
            if let Some(b) = self.peek() {
                if b == b'+' || b == b'-' { self.eat(); }
            }
            if !self.peek().map_or(false, |b| b.is_ascii_digit()) { return Err(()); }
            while let Some(b) = self.peek() {
                if b.is_ascii_digit() { self.eat(); } else { break; }
            }
        }

        Ok(JsonVal::Num(String::from_utf8_lossy(&self.data[start..self.pos]).into_owned()))
    }
    fn parse_arr(&mut self) -> Result<JsonVal, ()> {
        self.eat(); // [
        self.whitespace();
        if self.peek() == Some(b']') {
            self.eat();
            return Ok(JsonVal::Arr(vec![]));
        }
        let mut vals = Vec::new();
        loop {
            vals.push(self.parse_val()?);
            self.whitespace();
            match self.eat() {
                Some(b',') => {
                    self.whitespace();
                    if self.peek() == Some(b']') { return Err(()); }
                }
                Some(b']') => break,
                _ => return Err(()),
            }
        }
        Ok(JsonVal::Arr(vals))
    }
    fn parse_obj(&mut self) -> Result<JsonVal, ()> {
        self.eat(); // {
        self.whitespace();
        if self.peek() == Some(b'}') {
            self.eat();
            return Ok(JsonVal::Obj(vec![]));
        }
        let mut pairs = Vec::new();
        loop {
            self.whitespace();
            if self.peek() != Some(b'"') { return Err(()); }
            let key_val = self.parse_str()?;
            let key = String::from_utf8_lossy(
                &key_val.Str().as_slice().iter().map(|&u| u as u8).collect::<Vec<_>>() 
                // This is wrong, need to convert Vec<u32> to String
            ).to_string();
            // Correcting key extraction:
            let key = self.vec_u32_to_string(&key_val);
            
            self.whitespace();
            if self.eat() != Some(b':') { return Err(()); }
            let val = self.parse_val()?;
            pairs.push((key, val));
            
            self.whitespace();
            match self.eat() {
                Some(b',') => {
                    self.whitespace();
                    if self.peek() == Some(b'}') { return Err(()); }
                }
                Some(b'}') => break,
                _ => return Err(()),
            }
        }
        Ok(JsonVal::Obj(pairs))
    }
    fn vec_u32_to_string(&self, val: &JsonVal) -> String {
        if let JsonVal::Str(v) = val {
            let mut s = String::new();
            for &u in v { s.push(std::char::from_u32(u).unwrap_or('\u{FFFD}')); }
            s
        } else { "".to_string() }
    }
}

// I'll rewrite the parser one last time to be clean and correct.
fn main() {
    let mut input = Vec::new();
    io::stdin().read_to_end(&mut input).unwrap();
    let mut p = Parser2 { data: input, pos: 0 };
    
    p.whitespace();
    let res = p.parse_val();
    if let Ok(val) = res {
        p.whitespace();
        if p.pos == p.data.len() {
            print_val(&val, 0);
            println!();
            return;
        }
    }
    println!("ERR");
}

struct Parser2 { data: Vec<u8>, pos: usize }
impl Parser2 {
    fn peek(&self) -> Option<u8> { self.data.get(self.pos).copied() }
    fn eat(&mut self) -> Option<u8> {
        let res = self.peek();
        if res.is_some() { self.pos += 1; }
        res
    }
    fn whitespace(&mut self) {
        while let Some(b) = self.peek() {
            if b == b' ' || b == b'\t' || b == b'\r' || b == b'\n' { self.eat(); } else { break; }
        }
    }
    fn parse_val(&mut self) -> Result<JsonVal, ()> {
        self.whitespace();
        match self.peek() {
            Some(b'"') => self.parse_str(),
            Some(b'{') => self.parse_obj(),
            Some(b'[') => self.parse_arr(),
            Some(b't') => { self.consume(b"true"); Ok(JsonVal::Bool(true)) }
            Some(b'f') => { self.consume(b"false"); Ok(JsonVal::Bool(false)) }
            Some(b'n') => { self.consume(b"null"); Ok(JsonVal::Null) }
            Some(b'-') | Some(b'0') | Some(b'1') | Some(b'2') | Some(b'3') | 
            Some(b'4') | Some(b'5') | Some(b'6') | Some(b'7') | Some(b'8') | Some(b'9') => self.parse_num(),
            _ => Err(()),
        }
    }
    fn consume(&mut self, s: &[u8]) {
        for &b in s { self.eat(); }
    }
    fn parse_str(&mut self) -> Result<JsonVal, ()> {
        self.eat();
        let mut res = Vec::new();
        loop {
            match self.eat() {
                Some(b'"') => break,
                Some(b'\\') => match self.eat() {
                    Some(b'"') => res.push('"' as u32),
                    Some(b'\\') => res.push('\\' as u32),
                    Some(b'/') => res.push('/' as u32),
                    Some(b'b') => res.push(0x08),
                    Some(b'f') => res.push(0x0C),
                    Some(b'n') => res.push('\n' as u32),
                    Some(b'r') => res.push('\r' as u32),
                    Some(b't') => res.push('\t' as u32),
                    Some(b'u') => {
                        let mut h = 0u32;
                        for _ in 0..4 {
                            let b = self.eat().ok_or(())?;
                            h = (h << 4) | (if b.is_ascii_hexdigit() {
                                if b.is_ascii_digit() { (b - b'0') as u32 } else { (b.to_ascii_lowercase() - b'a' + 10) as u32 }
                            } else { return Err(()); });
                        }
                        res.push(h);
                    }
                    _ => return Err(()),
                },
                Some(b) if b < 0x20 => return Err(()),
                Some(b) => res.push(b as u32),
                None => return Err(()),
            }
        }
        Ok(JsonVal::Str(res))
    }
    fn parse_num(&mut self) -> Result<JsonVal, ()> {
        let start = self.pos;
        if self.peek() == Some(b'-') { self.eat(); }
        if self.peek() == Some(b'0') {
            self.eat();
            if self.peek().map_or(false, |b| b.is_ascii_digit()) { return Err(()); }
        } else {
            let mut has_digit = false;
            while let Some(b) = self.peek() {
                if b.is_ascii_digit() { self.eat(); has_digit = true; } else { break; }
            }
            if !has_digit { return Err(()); }
        }
        if self.peek() == Some(b'.') {
            self.eat();
            let mut has_digit = false;
            while let Some(b) = self.peek() {
                if b.is_ascii_digit() { self.eat(); has_digit = true; } else { break; }
            }
            if !has_digit { return Err(()); }
        }
        if self.peek() == Some(b'e') || self.peek() == Some(b'E') {
            self.eat();
            if let Some(b) = self.peek() {
                if b == b'+' || b == b'-' { self.eat(); }
            }
            let mut has_digit = false;
            while let Some(b) = self.peek() {
                if b.is_ascii_digit() { self.eat(); has_digit = true; } else { break; }
            }
            if !has_digit { return Err(()); }
        }
        Ok(JsonVal::Num(String::from_utf8_lossy(&self.data[start..self.pos]).into_owned()))
    }
    fn parse_arr(&mut self) -> Result<JsonVal, ()> {
        self.eat();
        self.whitespace();
        if self.peek() == Some(b']') { self.eat(); return Ok(JsonVal::Arr(vec![])); }
        let mut vals = Vec::new();
        loop {
            vals.push(self.parse_val()?);
            self.whitespace();
            match self.eat() {
                Some(b',') => { self.whitespace(); if self.peek() == Some(b']') { return Err(()); } }
                Some(b']') => break,
                _ => return Err(()),
            }
        }
        Ok(JsonVal::Arr(vals))
    }
    fn parse_obj(&mut self) -> Result<JsonVal, ()> {
        self.eat();
        self.whitespace();
        if self.peek() == Some(b'}') { self.eat(); return Ok(JsonVal::Obj(vec![])); }
        let mut pairs = Vec::new();
        loop {
            self.whitespace();
            if self.peek() != Some(b'"') { return Err(()); }
            let key_val = self.parse_str()?;
            let mut key_s = String::new();
            for &u in &key_val.as_str_vec() { key_s.push(std::char::from_u32(u).unwrap_or('\u{FFFD}')); }
            self.whitespace();
            if self.eat() != Some(b':') { return Err(()); }
            let val = self.parse_val()?;
            pairs.push((key_s, val));
            self.whitespace();
            match self.eat() {
                Some(b',') => { self.whitespace(); if self.peek() == Some(b'}') { return Err(()); } }
                Some(b'}') => break,
                _ => return Err(()),
            }
        }
        // Last value wins for duplicate keys
        let mut final_pairs = Vec::new();
        for (k, v) in pairs {
            if let Some(pos) = final_pairs.iter().position(|(fk, _)| fk == &k) {
                final_pairs[pos].1 = v;
            } else {
                final_pairs.push((k, v));
            }
        }
        // Sort keys by UTF-16 code units
        final_pairs.sort_by(|(a, _), (b, _)| a.encode_utf16().cmp(&b.encode_utf16()));
        Ok(JsonVal::Obj(final_pairs))
    }
}

impl JsonVal {
    fn as_str_vec(&self) -> &Vec<u32> {
        if let JsonVal::Str(v) = self { v } else { panic!() }
    }
}

fn print_val(val: &JsonVal, indent: usize) {
    match val {
        JsonVal::Null => print!("null"),
        JsonVal::Bool(b) => print!("{}", if *b { "true" } else { "false" }),
        JsonVal::Num(s) => print!("{}", s),
        JsonVal::Str(v) => {
            print!("\"");
            for &u in v {
                if u == '"' { print!("\\\""); }
                else if u == '\\' { print!("\\\\"); }
                else if u == '\n' { print!("\\n"); }
                else if u == '\r' { print!("\\r"); }
                else if u == '\t' { print!("\\t"); }
                else if u < 0x20 || (u >= 0xD800 && u <= 0xDFFF) {
                    print!("\\u{:04x}", u);
                } else {
                    print!("{}", std::char::from_u32(u).unwrap());
                }
            }
            print!("\"");
        }
        JsonVal::Arr(v) => {
            if v.is_empty() { print!("[]"); }
            else {
                println!("[");
                for (i, x) in v.iter().enumerate() {
                    print!("{:indent$}", "", indent = (indent + 2));
                    print_val(x, indent + 2);
                    if i < v.len() - 1 { print!(","); }
                    println!();
                }
                print!("{:indent$}]", "", indent);
            }
        }
        JsonVal::Obj(v) => {
            if v.is_empty() { print!("{{}}"); }
            else {
                println!("{{");
                for (i, (k, val)) in v.iter().enumerate() {
                    print!("{:indent$}\"{}\": ", "", indent = (indent + 2), k);
                    print_val(val, indent + 2);
                    if i < v.len() - 1 { print!(","); }
                    println!();
                }
                print!("{:indent$}}}", "", indent);
            }
        }
    }
}
