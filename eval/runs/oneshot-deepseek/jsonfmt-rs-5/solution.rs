use std::io::{self, Read};

#[derive(Debug, Clone)]
enum JVal {
    Null,
    Bool(bool),
    Num(String),
    Str(String), // decoded UTF-8 string (may contain lone surrogates encoded as replacement? no—we keep as Vec<u16>? better: store as String with surrogates preserved?)
    Arr(Vec<JVal>),
    Obj(Vec<(String, JVal)>),
}

// We must preserve lone surrogates, which Rust's String cannot hold.
// So store strings as Vec<u16> (UTF-16 code units), decoded from escapes and input UTF-8.
#[derive(Debug, Clone)]
enum Val {
    Null,
    Bool(bool),
    Num(String),
    Str(Vec<u16>),
    Arr(Vec<Val>),
    Obj(Vec<(Vec<u16>, Val)>),
}

struct Parser<'a> {
    b: &'a [u8],
    i: usize,
}

impl<'a> Parser<'a> {
    fn new(b: &'a [u8]) -> Self {
        Parser { b, i: 0 }
    }
    fn peek(&self) -> Option<u8> {
        self.b.get(self.i).copied()
    }
    fn next(&mut self) -> Option<u8> {
        let c = self.peek();
        if c.is_some() {
            self.i += 1;
        }
        c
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
    fn parse_document(&mut self) -> Result<Val, ()> {
        self.skip_ws();
        let v = self.parse_value()?;
        self.skip_ws();
        if self.i != self.b.len() {
            return Err(());
        }
        Ok(v)
    }
    fn parse_value(&mut self) -> Result<Val, ()> {
        match self.peek() {
            Some(b'n') => {
                self.expect_lit(b"null")?;
                Ok(Val::Null)
            }
            Some(b't') => {
                self.expect_lit(b"true")?;
                Ok(Val::Bool(true))
            }
            Some(b'f') => {
                self.expect_lit(b"false")?;
                Ok(Val::Bool(false))
            }
            Some(b'"') => {
                let s = self.parse_string()?;
                Ok(Val::Str(s))
            }
            Some(b'[') => self.parse_array(),
            Some(b'{') => self.parse_object(),
            Some(c) if c == b'-' || (b'0'..=b'9').contains(&c) => self.parse_number(),
            _ => Err(()),
        }
    }
    fn expect_lit(&mut self, lit: &[u8]) -> Result<(), ()> {
        for &c in lit {
            if self.next() != Some(c) {
                return Err(());
            }
        }
        Ok(())
    }
    fn parse_array(&mut self) -> Result<Val, ()> {
        // consume '['
        self.i += 1;
        let mut items = Vec::new();
        self.skip_ws();
        if self.peek() == Some(b']') {
            self.i += 1;
            return Ok(Val::Arr(items));
        }
        loop {
            self.skip_ws();
            let v = self.parse_value()?;
            items.push(v);
            self.skip_ws();
            match self.next() {
                Some(b',') => continue,
                Some(b']') => break,
                _ => return Err(()),
            }
        }
        Ok(Val::Arr(items))
    }
    fn parse_object(&mut self) -> Result<Val, ()> {
        // consume '{'
        self.i += 1;
        let mut members: Vec<(Vec<u16>, Val)> = Vec::new();
        self.skip_ws();
        if self.peek() == Some(b'}') {
            self.i += 1;
            return Ok(Val::Obj(members));
        }
        loop {
            self.skip_ws();
            if self.peek() != Some(b'"') {
                return Err(());
            }
            let key = self.parse_string()?;
            self.skip_ws();
            if self.next() != Some(b':') {
                return Err(());
            }
            self.skip_ws();
            let val = self.parse_value()?;
            // last wins
            if let Some(pos) = members.iter().position(|(k, _)| *k == key) {
                members[pos].1 = val;
            } else {
                members.push((key, val));
            }
            self.skip_ws();
            match self.next() {
                Some(b',') => continue,
                Some(b'}') => break,
                _ => return Err(()),
            }
        }
        Ok(Val::Obj(members))
    }
    fn parse_number(&mut self) -> Result<Val, ()> {
        let start = self.i;
        // optional '-'
        if self.peek() == Some(b'-') {
            self.i += 1;
        }
        // int part
        match self.peek() {
            Some(b'0') => {
                self.i += 1;
                // no leading zeros
                if let Some(c) = self.peek() {
                    if c.is_ascii_digit() {
                        return Err(());
                    }
                }
            }
            Some(c) if (b'1'..=b'9').contains(&c) => {
                self.i += 1;
                while let Some(c) = self.peek() {
                    if c.is_ascii_digit() {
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
            let mut any = false;
            while let Some(c) = self.peek() {
                if c.is_ascii_digit() {
                    self.i += 1;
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
                self.i += 1;
                if let Some(s) = self.peek() {
                    if s == b'+' || s == b'-' {
                        self.i += 1;
                    }
                }
                let mut any = false;
                while let Some(c) = self.peek() {
                    if c.is_ascii_digit() {
                        self.i += 1;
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
        let s = std::str::from_utf8(&self.b[start..self.i]).map_err(|_| ())?;
        Ok(Val::Num(s.to_string()))
    }
    fn parse_string(&mut self) -> Result<Vec<u16>, ()> {
        // consume '"'
        self.i += 1;
        let mut out: Vec<u16> = Vec::new();
        loop {
            let c = match self.next() {
                Some(c) => c,
                None => return Err(()),
            };
            match c {
                b'"' => break,
                b'\\' => {
                    let e = match self.next() {
                        Some(e) => e,
                        None => return Err(()),
                    };
                    match e {
                        b'"' => out.push(0x22),
                        b'\\' => out.push(0x5C),
                        b'/' => out.push(0x2F),
                        b'b' => out.push(0x08),
                        b'f' => out.push(0x0C),
                        b'n' => out.push(0x0A),
                        b'r' => out.push(0x0D),
                        b't' => out.push(0x09),
                        b'u' => {
                            let u = self.parse_hex4()?;
                            if (0xD800..=0xDBFF).contains(&u) {
                                // high surrogate, expect low
                                if self.peek() == Some(b'\\') {
                                    let save = self.i;
                                    self.i += 1;
                                    if self.peek() == Some(b'u') {
                                        self.i += 1;
                                        let lo = self.parse_hex4()?;
                                        if (0xDC00..=0xDFFF).contains(&lo) {
                                            let cp = 0x10000
                                                + (((u as u32 - 0xD800) << 10)
                                                    | (lo as u32 - 0xDC00));
                                            // encode as UTF-16 surrogate pair (which is what we store)
                                            out.push(0xD800 + ((cp - 0x10000) >> 10) as u16);
                                            out.push(0xDC00 + ((cp - 0x10000) & 0x3FF) as u16);
                                            continue;
                                        } else {
                                            // not low surrogate: lone high surrogate
                                            out.push(u);
                                            // rewind to before backslash
                                            self.i = save;
                                            continue;
                                        }
                                    } else {
                                        out.push(u);
                                        self.i = save;
                                        continue;
                                    }
                                } else {
                                    out.push(u);
                                }
                            } else if (0xDC00..=0xDFFF).contains(&u) {
                                out.push(u);
                            } else {
                                out.push(u);
                            }
                        }
                        _ => return Err(()),
                    }
                }
                0x00..=0x1F => return Err(()),
                0x20..=0x7F => out.push(c as u16),
                _ => {
                    // UTF-8 multibyte
                    self.i -= 1; // rewind
                    let rest = &self.b[self.i..];
                    let s = std::str::from_utf8(rest).map_err(|_| ())?;
                    let ch = s.chars().next().ok_or(())?;
                    let mut buf = [0u16; 2];
                    for u in ch.encode_utf16(&mut buf).iter() {
                        out.push(*u);
                    }
                    self.i += ch.len_utf8();
                }
            }
        }
        Ok(out)
    }
    fn parse_hex4(&mut self) -> Result<u16, ()> {
        let mut v: u16 = 0;
        for _ in 0..4 {
            let c = self.next().ok_or(())?;
            let d = match c {
                b'0'..=b'9' => c - b'0',
                b'a'..=b'f' => c - b'a' + 10,
                b'A'..=b'F' => c - b'A' + 10,
                _ => return Err(()),
            };
            v = (v << 4) | d as u16;
        }
        Ok(v)
    }
}

fn utf16_to_string_lossy(u: &[u16]) -> String {
    // Convert to String; lone surrogates will be lost. But we don't print via String for strings.
    String::from_utf16_lossy(u)
}

fn write_json_string(out: &mut String, s: &[u16]) {
    out.push('"');
    let mut i = 0;
    while i < s.len() {
        let c = s[i];
        if (0xD800..=0xDBFF).contains(&c)
            && i + 1 < s.len()
            && (0xDC00..=0xDFFF).contains(&s[i + 1])
        {
            // valid surrogate pair -> decode to char
            let hi = c as u32 - 0xD800;
            let lo = s[i + 1] as u32 - 0xDC00;
            let cp = 0x10000 + ((hi << 10) | lo);
            let ch = char::from_u32(cp).unwrap();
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
            i += 2;
        } else if (0xD800..=0xDFFF).contains(&c) {
            // lone surrogate
            out.push_str(&format!("\\u{:04x}", c));
            i += 1;
        } else {
            let ch = char::from_u32(c as u32).unwrap();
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
            i += 1;
        }
    }
    out.push('"');
}

fn write_val(out: &mut String, v: &Val, indent: usize) {
    match v {
        Val::Null => out.push_str("null"),
        Val::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
        Val::Num(s) => out.push_str(s),
        Val::Str(s) => write_json_string(out, s),
        Val::Arr(items) => {
            if items.is_empty() {
                out.push_str("[]");
            } else {
                out.push_str("[\n");
                let n = items.len();
                for (idx, item) in items.iter().enumerate() {
                    for _ in 0..indent + 2 {
                        out.push(' ');
                    }
                    write_val(out, item, indent + 2);
                    if idx + 1 < n {
                        out.push(',');
                    }
                    out.push('\n');
                }
                for _ in 0..indent {
                    out.push(' ');
                }
                out.push(']');
            }
        }
        Val::Obj(members) => {
            if members.is_empty() {
                out.push_str("{}");
            } else {
                // sort by UTF-16 code units
                let mut sorted: Vec<&(Vec<u16>, Val)> = members.iter().collect();
                sorted.sort_by(|a, b| a.0.cmp(&b.0));
                out.push_str("{\n");
                let n = sorted.len();
                for (idx, (k, val)) in sorted.iter().enumerate() {
                    for _ in 0..indent + 2 {
                        out.push(' ');
                    }
                    write_json_string(out, k);
                    out.push_str(": ");
                    write_val(out, val, indent + 2);
                    if idx + 1 < n {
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
}

fn main() {
    let mut input = Vec::new();
    if io::stdin().read_to_end(&mut input).is_err() {
        println!("ERR");
        return;
    }
    let mut p = Parser::new(&input);
    match p.parse_document() {
        Ok(v) => {
            let mut out = String::new();
            write_val(&mut out, &v, 0);
            out.push('\n');
            print!("{}", out);
        }
        Err(_) => {
            println!("ERR");
        }
    }
}
