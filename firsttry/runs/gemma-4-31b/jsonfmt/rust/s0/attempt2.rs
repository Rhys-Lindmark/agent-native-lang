use std::io::{self, Read};

#[derive(Debug, Clone)]
enum JsonVal {
    Null,
    Bool(bool),
    Num(String),
    Str(Vec<u32>),
    Arr(Vec<JsonVal>),
    Obj(Vec<(String, JsonVal)>),
}

struct Parser {
    data: Vec<u8>,
    pos: usize,
}

impl Parser {
    fn peek(&self) -> Option<u8> {
        self.data.get(self.pos).copied()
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

    fn parse_val(&mut self) -> Result<JsonVal, ()> {
        self.whitespace();
        match self.peek() {
            Some(b'"') => self.parse_str(),
            Some(b'{') => self.parse_obj(),
            Some(b'[') => self.parse_arr(),
            Some(b't') => {
                self.consume(b"true");
                Ok(JsonVal::Bool(true))
            }
            Some(b'f') => {
                self.consume(b"false");
                Ok(JsonVal::Bool(false))
            }
            Some(b'n') => {
                self.consume(b"null");
                Ok(JsonVal::Null)
            }
            Some(b'-') | Some(b'0') | Some(b'1') | Some(b'2') | Some(b'3')
            | Some(b'4') | Some(b'5') | Some(b'6') | Some(b'7') | Some(b'8')
            | Some(b'9') => self.parse_num(),
            _ => Err(()),
        }
    }

    fn consume(&mut self, s: &[u8]) {
        for &b in s {
            self.eat();
        }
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
                                if b.is_ascii_digit() {
                                    (b - b'0') as u32
                                } else {
                                    (b.to_ascii_lowercase() - b'a' + 10) as u32
                                }
                            } else {
                                return Err(());
                            });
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
        if self.peek() == Some(b'-') {
            self.eat();
        }
        if self.peek() == Some(b'0') {
            self.eat();
            if self.peek().map_or(false, |b| b.is_ascii_digit()) {
                return Err(());
            }
        } else {
            let mut has_digit = false;
            while let Some(b) = self.peek() {
                if b.is_ascii_digit() {
                    self.eat();
                    has_digit = true;
                } else {
                    break;
                }
            }
            if !has_digit {
                return Err(());
            }
        }
        if self.peek() == Some(b'.') {
            self.eat();
            let mut has_digit = false;
            while let Some(b) = self.peek() {
                if b.is_ascii_digit() {
                    self.eat();
                    has_digit = true;
                } else {
                    break;
                }
            }
            if !has_digit {
                return Err(());
            }
        }
        if self.peek() == Some(b'e') || self.peek() == Some(b'E') {
            self.eat();
            if let Some(b) = self.peek() {
                if b == b'+' || b == b'-' {
                    self.eat();
                }
            }
            let mut has_digit = false;
            while let Some(b) = self.peek() {
                if b.is_ascii_digit() {
                    self.eat();
                    has_digit = true;
                } else {
                    break;
                }
            }
            if !has_digit {
                return Err(());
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
                    if self.peek() == Some(b']') {
                        return Err(());
                    }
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
            if self.peek() != Some(b'"') {
                return Err(());
            }
            let key_val = self.parse_str()?;
            let mut key_s = String::new();
            if let JsonVal::Str(v) = key_val {
                for &u in &v {
                    key_s.push(std::char::from_u32(u).unwrap_or('\u{FFFD}'));
                }
            }
            self.whitespace();
            if self.eat() != Some(b':') {
                return Err(());
            }
            let val = self.parse_val()?;
            pairs.push((key_s, val));
            self.whitespace();
            match self.eat() {
                Some(b',') => {
                    self.whitespace();
                    if self.peek() == Some(b'}') {
                        return Err(());
                    }
                }
                Some(b'}') => break,
                _ => return Err(()),
            }
        }
        let mut final_pairs = Vec::new();
        for (k, v) in pairs {
            if let Some(pos) = final_pairs.iter().position(|(fk, _)| fk == &k) {
                final_pairs[pos].1 = v;
            } else {
                final_pairs.push((k, v));
            }
        }
        final_pairs.sort_by(|(a, _), (b, _)| a.encode_utf16().cmp(&b.encode_utf16()));
        Ok(JsonVal::Obj(final_pairs))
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
                if u == '"' {
                    print!("\\\"");
                } else if u == '\\' {
                    print!("\\\\");
                } else if u == '\n' {
                    print!("\\n");
                } else if u == '\r' {
                    print!("\\r");
                } else if u == '\t' {
                    print!("\\t");
                } else if u < 0x20 || (u >= 0xD800 && u <= 0xDFFF) {
                    print!("\\u{:04x}", u);
                } else {
                    print!("{}", std::char::from_u32(u).unwrap());
                }
            }
            print!("\"");
        }
        JsonVal::Arr(v) => {
            if v.is_empty() {
                print!("[]");
            } else {
                println!("[");
                for (i, x) in v.iter().enumerate() {
                    print!("{:width$}", "", width = indent + 2);
                    print_val(x, indent + 2);
                    if i < v.len() - 1 {
                        print!(",");
                    }
                    println!();
                }
                print!("{:width$}]", "", width = indent);
            }
        }
        JsonVal::Obj(v) => {
            if v.is_empty() {
                print!("{{}}");
            } else {
                println!("{{");
                for (i, (k, val)) in v.iter().enumerate() {
                    print!("{:width$}\"{}\": ", "", width = indent + 2, k);
                    print_val(val, indent + 2);
                    if i < v.len() - 1 {
                        print!(",");
                    }
                    println!();
                }
                print!("{:width$}}}", "", width = indent);
            }
        }
    }
}

fn main() {
    let mut input = Vec::new();
    if io::stdin().read_to_end(&mut input).is_err() {
        return;
    }
    let mut p = Parser {
        data: input,
        pos: 0,
    };
    p.whitespace();
    if let Ok(val) = p.parse_val() {
        p.whitespace();
        if p.pos == p.data.len() {
            print_val(&val, 0);
            println!();
            return;
        }
    }
    println!("ERR");
}

