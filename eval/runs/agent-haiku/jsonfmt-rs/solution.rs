use std::collections::BTreeMap;
use std::io::{self, Read, Write};

// Parsed JSON value. Strings are kept as UTF-16 code units so that key
// ordering (UTF-16 code unit order) and unpaired surrogates are exact.
enum Val {
    Obj(BTreeMap<Vec<u16>, Val>),
    Arr(Vec<Val>),
    Str(Vec<u16>),
    Num(String),
    Bool(bool),
    Null,
}

type R<T> = Result<T, ()>;

struct Parser {
    c: Vec<char>,
    i: usize,
}

impl Parser {
    fn peek(&self) -> Option<char> {
        self.c.get(self.i).copied()
    }

    fn ws(&mut self) {
        while let Some(ch) = self.peek() {
            if matches!(ch, ' ' | '\t' | '\r' | '\n') {
                self.i += 1;
            } else {
                break;
            }
        }
    }

    fn lit(&mut self, word: &str, v: Val) -> R<Val> {
        for ch in word.chars() {
            if self.peek() != Some(ch) {
                return Err(());
            }
            self.i += 1;
        }
        Ok(v)
    }

    fn value(&mut self) -> R<Val> {
        match self.peek() {
            Some('{') => self.object(),
            Some('[') => self.array(),
            Some('"') => Ok(Val::Str(self.string()?)),
            Some('-') | Some('0'..='9') => self.number(),
            Some('t') => self.lit("true", Val::Bool(true)),
            Some('f') => self.lit("false", Val::Bool(false)),
            Some('n') => self.lit("null", Val::Null),
            _ => Err(()),
        }
    }

    fn object(&mut self) -> R<Val> {
        self.i += 1;
        let mut map = BTreeMap::new();
        self.ws();
        if self.peek() == Some('}') {
            self.i += 1;
            return Ok(Val::Obj(map));
        }
        loop {
            if self.peek() != Some('"') {
                return Err(());
            }
            let k = self.string()?;
            self.ws();
            if self.peek() != Some(':') {
                return Err(());
            }
            self.i += 1;
            self.ws();
            let v = self.value()?;
            map.insert(k, v); // last duplicate wins
            self.ws();
            match self.peek() {
                Some(',') => {
                    self.i += 1;
                    self.ws();
                }
                Some('}') => {
                    self.i += 1;
                    return Ok(Val::Obj(map));
                }
                _ => return Err(()),
            }
        }
    }

    fn array(&mut self) -> R<Val> {
        self.i += 1;
        let mut items = Vec::new();
        self.ws();
        if self.peek() == Some(']') {
            self.i += 1;
            return Ok(Val::Arr(items));
        }
        loop {
            let v = self.value()?;
            items.push(v);
            self.ws();
            match self.peek() {
                Some(',') => {
                    self.i += 1;
                    self.ws();
                }
                Some(']') => {
                    self.i += 1;
                    return Ok(Val::Arr(items));
                }
                _ => return Err(()),
            }
        }
    }

    fn digits(&mut self) -> bool {
        let s = self.i;
        while matches!(self.peek(), Some('0'..='9')) {
            self.i += 1;
        }
        self.i > s
    }

    fn number(&mut self) -> R<Val> {
        let start = self.i;
        if self.peek() == Some('-') {
            self.i += 1;
        }
        match self.peek() {
            Some('0') => {
                self.i += 1;
            }
            Some('1'..='9') => {
                self.digits();
            }
            _ => return Err(()),
        }
        if self.peek() == Some('.') {
            self.i += 1;
            if !self.digits() {
                return Err(());
            }
        }
        if matches!(self.peek(), Some('e') | Some('E')) {
            self.i += 1;
            if matches!(self.peek(), Some('+') | Some('-')) {
                self.i += 1;
            }
            if !self.digits() {
                return Err(());
            }
        }
        let text: String = self.c[start..self.i].iter().collect();
        Ok(Val::Num(text))
    }

    fn string(&mut self) -> R<Vec<u16>> {
        self.i += 1; // opening quote
        let mut out: Vec<u16> = Vec::new();
        loop {
            let ch = self.peek().ok_or(())?;
            self.i += 1;
            match ch {
                '"' => return Ok(out),
                '\\' => {
                    let e = self.peek().ok_or(())?;
                    self.i += 1;
                    match e {
                        '"' => out.push(0x22),
                        '\\' => out.push(0x5c),
                        '/' => out.push(0x2f),
                        'b' => out.push(0x08),
                        'f' => out.push(0x0c),
                        'n' => out.push(0x0a),
                        'r' => out.push(0x0d),
                        't' => out.push(0x09),
                        'u' => {
                            let mut v: u32 = 0;
                            for _ in 0..4 {
                                let h = self.peek().ok_or(())?;
                                let d = h.to_digit(16).ok_or(())?;
                                v = v * 16 + d;
                                self.i += 1;
                            }
                            out.push(v as u16);
                        }
                        _ => return Err(()),
                    }
                }
                c if (c as u32) < 0x20 => return Err(()),
                c => {
                    let mut buf = [0u16; 2];
                    out.extend_from_slice(c.encode_utf16(&mut buf));
                }
            }
        }
    }
}

fn enc_str(s: &[u16], out: &mut String) {
    out.push('"');
    let n = s.len();
    let mut i = 0;
    while i < n {
        let u = s[i];
        // A valid surrogate pair is re-encoded as one UTF-8 character.
        if (0xD800..=0xDBFF).contains(&u) && i + 1 < n && (0xDC00..=0xDFFF).contains(&s[i + 1]) {
            let cp = 0x10000 + (((u as u32) - 0xD800) << 10) + ((s[i + 1] as u32) - 0xDC00);
            out.push(char::from_u32(cp).unwrap_or('\u{FFFD}'));
            i += 2;
            continue;
        }
        match u {
            0x22 => out.push_str("\\\""),
            0x5c => out.push_str("\\\\"),
            0x0a => out.push_str("\\n"),
            0x09 => out.push_str("\\t"),
            0x0d => out.push_str("\\r"),
            0xD800..=0xDFFF => out.push_str(&format!("\\u{:04x}", u)),
            _ if u < 0x20 => out.push_str(&format!("\\u{:04x}", u)),
            _ => out.push(char::from_u32(u as u32).unwrap_or('\u{FFFD}')),
        }
        i += 1;
    }
    out.push('"');
}

fn pad(out: &mut String, level: usize) {
    for _ in 0..level {
        out.push_str("  ");
    }
}

fn fmt(v: &Val, level: usize, out: &mut String) {
    match v {
        Val::Obj(m) => {
            if m.is_empty() {
                out.push_str("{}");
                return;
            }
            out.push_str("{\n");
            let n = m.len();
            for (idx, (k, val)) in m.iter().enumerate() {
                pad(out, level + 1);
                enc_str(k, out);
                out.push_str(": ");
                fmt(val, level + 1, out);
                out.push_str(if idx + 1 < n { ",\n" } else { "\n" });
            }
            pad(out, level);
            out.push('}');
        }
        Val::Arr(items) => {
            if items.is_empty() {
                out.push_str("[]");
                return;
            }
            out.push_str("[\n");
            let n = items.len();
            for (idx, val) in items.iter().enumerate() {
                pad(out, level + 1);
                fmt(val, level + 1, out);
                out.push_str(if idx + 1 < n { ",\n" } else { "\n" });
            }
            pad(out, level);
            out.push(']');
        }
        Val::Str(s) => enc_str(s, out),
        Val::Num(t) => out.push_str(t),
        Val::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
        Val::Null => out.push_str("null"),
    }
}

fn run(input: Vec<u8>) -> String {
    const ERR: &str = "ERR\n";
    let text = match String::from_utf8(input) {
        Ok(t) => t,
        Err(_) => return ERR.to_string(),
    };
    let mut p = Parser {
        c: text.chars().collect(),
        i: 0,
    };
    p.ws();
    let v = match p.value() {
        Ok(v) => v,
        Err(_) => return ERR.to_string(),
    };
    p.ws();
    if p.i != p.c.len() {
        return ERR.to_string();
    }
    let mut out = String::new();
    fmt(&v, 0, &mut out);
    out.push('\n');
    out
}

fn main() {
    let mut buf = Vec::new();
    let _ = io::stdin().read_to_end(&mut buf);
    // Deeply nested input recurses, so run on a thread with a large stack.
    let handle = std::thread::Builder::new()
        .stack_size(512 * 1024 * 1024)
        .spawn(move || run(buf))
        .expect("spawn");
    let out = handle.join().unwrap_or_else(|_| "ERR\n".to_string());
    let stdout = io::stdout();
    let mut lock = stdout.lock();
    let _ = lock.write_all(out.as_bytes());
    let _ = lock.flush();
}
