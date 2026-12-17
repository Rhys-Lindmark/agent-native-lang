use std::io::{Read, Write};

enum V {
    Raw(String),
    Str(Vec<u16>),
    Arr(Vec<V>),
    Obj(Vec<(Vec<u16>, V)>),
}

struct P<'a> {
    s: &'a [u8],
    i: usize,
}

impl<'a> P<'a> {
    fn ws(&mut self) {
        while self.i < self.s.len() && matches!(self.s[self.i], b' ' | b'\t' | b'\r' | b'\n') {
            self.i += 1;
        }
    }
    fn peek(&self) -> Option<u8> {
        self.s.get(self.i).copied()
    }
    fn lit(&mut self, w: &str) -> Option<V> {
        if self.s[self.i..].starts_with(w.as_bytes()) {
            self.i += w.len();
            Some(V::Raw(w.to_string()))
        } else {
            None
        }
    }
    fn digits(&mut self) -> usize {
        let st = self.i;
        while matches!(self.peek(), Some(b'0'..=b'9')) {
            self.i += 1;
        }
        self.i - st
    }
    fn num(&mut self) -> Option<V> {
        let st = self.i;
        if self.peek() == Some(b'-') {
            self.i += 1;
        }
        match self.peek() {
            Some(b'0') => self.i += 1,
            Some(b'1'..=b'9') => {
                self.digits();
            }
            _ => return None,
        }
        if self.peek() == Some(b'.') {
            self.i += 1;
            if self.digits() == 0 {
                return None;
            }
        }
        if matches!(self.peek(), Some(b'e' | b'E')) {
            self.i += 1;
            if matches!(self.peek(), Some(b'+' | b'-')) {
                self.i += 1;
            }
            if self.digits() == 0 {
                return None;
            }
        }
        Some(V::Raw(String::from_utf8(self.s[st..self.i].to_vec()).ok()?))
    }
    fn hex4(&mut self) -> Option<u16> {
        if self.i + 4 > self.s.len() {
            return None;
        }
        let mut v = 0u16;
        for k in 0..4 {
            let d = (self.s[self.i + k] as char).to_digit(16)?;
            v = v * 16 + d as u16;
        }
        self.i += 4;
        Some(v)
    }
    fn string(&mut self) -> Option<Vec<u16>> {
        self.i += 1; // opening quote
        let mut out: Vec<u16> = Vec::new();
        loop {
            let b = self.peek()?;
            match b {
                b'"' => {
                    self.i += 1;
                    return Some(out);
                }
                b'\\' => {
                    self.i += 1;
                    let e = self.peek()?;
                    self.i += 1;
                    match e {
                        b'"' => out.push(0x22),
                        b'\\' => out.push(0x5c),
                        b'/' => out.push(0x2f),
                        b'b' => out.push(8),
                        b'f' => out.push(12),
                        b'n' => out.push(10),
                        b'r' => out.push(13),
                        b't' => out.push(9),
                        b'u' => {
                            let u = self.hex4()?;
                            out.push(u);
                        }
                        _ => return None,
                    }
                }
                0..=0x1f => return None,
                _ => {
                    let len = if b < 0x80 { 1 } else if b >= 0xf0 { 4 } else if b >= 0xe0 { 3 } else { 2 };
                    let chunk = self.s.get(self.i..self.i + len)?;
                    let st = std::str::from_utf8(chunk).ok()?;
                    for u in st.encode_utf16() {
                        out.push(u);
                    }
                    self.i += len;
                }
            }
        }
    }
    fn value(&mut self) -> Option<V> {
        self.ws();
        match self.peek()? {
            b'{' => {
                self.i += 1;
                let mut m: Vec<(Vec<u16>, V)> = Vec::new();
                self.ws();
                if self.peek()? == b'}' {
                    self.i += 1;
                    return Some(V::Obj(m));
                }
                loop {
                    self.ws();
                    if self.peek()? != b'"' {
                        return None;
                    }
                    let k = self.string()?;
                    self.ws();
                    if self.peek()? != b':' {
                        return None;
                    }
                    self.i += 1;
                    let v = self.value()?;
                    if let Some(e) = m.iter_mut().find(|e| e.0 == k) {
                        e.1 = v;
                    } else {
                        m.push((k, v));
                    }
                    self.ws();
                    match self.peek()? {
                        b',' => self.i += 1,
                        b'}' => {
                            self.i += 1;
                            return Some(V::Obj(m));
                        }
                        _ => return None,
                    }
                }
            }
            b'[' => {
                self.i += 1;
                let mut a = Vec::new();
                self.ws();
                if self.peek()? == b']' {
                    self.i += 1;
                    return Some(V::Arr(a));
                }
                loop {
                    a.push(self.value()?);
                    self.ws();
                    match self.peek()? {
                        b',' => self.i += 1,
                        b']' => {
                            self.i += 1;
                            return Some(V::Arr(a));
                        }
                        _ => return None,
                    }
                }
            }
            b'"' => self.string().map(V::Str),
            b't' => self.lit("true"),
            b'f' => self.lit("false"),
            b'n' => self.lit("null"),
            _ => self.num(),
        }
    }
}

fn enc(u: &[u16], out: &mut String) {
    out.push('"');
    for r in char::decode_utf16(u.iter().copied()) {
        match r {
            Ok('"') => out.push_str("\\\""),
            Ok('\\') => out.push_str("\\\\"),
            Ok('\n') => out.push_str("\\n"),
            Ok('\t') => out.push_str("\\t"),
            Ok('\r') => out.push_str("\\r"),
            Ok(c) if (c as u32) < 0x20 => out.push_str(&format!("\\u{:04x}", c as u32)),
            Ok(c) => out.push(c),
            Err(e) => out.push_str(&format!("\\u{:04x}", e.unpaired_surrogate())),
        }
    }
    out.push('"');
}

fn pr(v: &V, d: usize, out: &mut String) {
    match v {
        V::Raw(s) => out.push_str(s),
        V::Str(u) => enc(u, out),
        V::Arr(a) => {
            if a.is_empty() {
                out.push_str("[]");
                return;
            }
            out.push_str("[\n");
            for (i, x) in a.iter().enumerate() {
                out.push_str(&"  ".repeat(d + 1));
                pr(x, d + 1, out);
                out.push_str(if i + 1 < a.len() { ",\n" } else { "\n" });
            }
            out.push_str(&"  ".repeat(d));
            out.push(']');
        }
        V::Obj(m) => {
            if m.is_empty() {
                out.push_str("{}");
                return;
            }
            let mut idx: Vec<&(Vec<u16>, V)> = m.iter().collect();
            idx.sort_by(|a, b| a.0.cmp(&b.0));
            out.push_str("{\n");
            for (i, (k, x)) in idx.iter().map(|e| (&e.0, &e.1)).enumerate() {
                out.push_str(&"  ".repeat(d + 1));
                enc(k, out);
                out.push_str(": ");
                pr(x, d + 1, out);
                out.push_str(if i + 1 < idx.len() { ",\n" } else { "\n" });
            }
            out.push_str(&"  ".repeat(d));
            out.push('}');
        }
    }
}

fn run() {
    let mut buf = Vec::new();
    let _ = std::io::stdin().read_to_end(&mut buf);
    let res = (|| {
        let mut p = P { s: &buf, i: 0 };
        let v = p.value()?;
        p.ws();
        if p.i != buf.len() {
            return None;
        }
        let mut o = String::new();
        pr(&v, 0, &mut o);
        o.push('\n');
        Some(o)
    })();
    let o = res.unwrap_or_else(|| "ERR\n".to_string());
    let _ = std::io::stdout().write_all(o.as_bytes());
}

fn main() {
    let h = std::thread::Builder::new().stack_size(1 << 30).spawn(run).unwrap();
    let _ = h.join();
}
