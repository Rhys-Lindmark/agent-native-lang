use std::io::{self, Read};

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        println!("ERR");
        return;
    }

    match parse_json(&input) {
        Ok(value) => {
            let mut output = String::new();
            write_value(&value, 0, &mut output);
            print!("{}", output);
        }
        Err(_) => {
            println!("ERR");
        }
    }
}

#[derive(Debug)]
enum JsonValue {
    Null,
    Bool(bool),
    Number(String),
    Str(Vec<u32>), // Vector of Unicode code points (including surrogates)
    Array(Vec<JsonValue>),
    Object(Vec<(Vec<u32>, JsonValue)>), // Keys as code points
}

struct Parser<'a> {
    s: &'a str,
    pos: usize,
}

impl<'a> Parser<'a> {
    fn new(s: &'a str) -> Self {
        Parser { s, pos: 0 }
    }

    fn skip_whitespace(&mut self) {
        while self.pos < self.s.len() {
            let c = self.s.as_bytes()[self.pos];
            if c == b' ' || c == b'\t' || c == b'\r' || c == b'\n' {
                self.pos += 1;
            } else {
                break;
            }
        }
    }

    fn peek_byte(&self) -> Option<u8> {
        if self.pos < self.s.len() {
            Some(self.s.as_bytes()[self.pos])
        } else {
            None
        }
    }

    fn next_byte(&mut self) -> Option<u8> {
        if self.pos < self.s.len() {
            let b = self.s.as_bytes()[self.pos];
            self.pos += 1;
            Some(b)
        } else {
            None
        }
    }

    fn expect_char(&mut self, ch: u8) -> Result<(), ()> {
        if self.next_byte() == Some(ch) {
            Ok(())
        } else {
            Err(())
        }
    }

    fn parse_value(&mut self) -> Result<JsonValue, ()> {
        self.skip_whitespace();
        let b = self.peek_byte().ok_or(())?;
        match b {
            b'n' => self.parse_null(),
            b't' => self.parse_true(),
            b'f' => self.parse_false(),
            b'"' => self.parse_string_value(),
            b'[' => self.parse_array(),
            b'{' => self.parse_object(),
            _ if b == b'-' || (b >= b'0' && b <= b'9') => self.parse_number(),
            _ => Err(()),
        }
    }

    fn parse_null(&mut self) -> Result<JsonValue, ()> {
        self.expect_char(b'n')?;
        self.expect_char(b'u')?;
        self.expect_char(b'l')?;
        self.expect_char(b'l')?;
        Ok(JsonValue::Null)
    }

    fn parse_true(&mut self) -> Result<JsonValue, ()> {
        self.expect_char(b't')?;
        self.expect_char(b'r')?;
        self.expect_char(b'u')?;
        self.expect_char(b'e')?;
        Ok(JsonValue::Bool(true))
    }

    fn parse_false(&mut self) -> Result<JsonValue, ()> {
        self.expect_char(b'f')?;
        self.expect_char(b'a')?;
        self.expect_char(b'l')?;
        self.expect_char(b's')?;
        self.expect_char(b'e')?;
        Ok(JsonValue::Bool(false))
    }

    fn parse_number(&mut self) -> Result<JsonValue, ()> {
        let start = self.pos;
        let bytes = self.s.as_bytes();

        // Optional minus
        if bytes.get(self.pos) == Some(&b'-') {
            self.pos += 1;
        }

        // Integer part
        if self.pos >= bytes.len() {
            return Err(());
        }
        let first = bytes[self.pos];
        if first == b'0' {
            self.pos += 1;
            // After a leading zero, next char must not be a digit
            if self.pos < bytes.len() {
                let next = bytes[self.pos];
                if next.is_ascii_digit() {
                    return Err(());
                }
            }
        } else if first.is_ascii_digit() {
            while self.pos < bytes.len() && bytes[self.pos].is_ascii_digit() {
                self.pos += 1;
            }
        } else {
            return Err(());
        }

        // Fractional part
        if self.pos < bytes.len() && bytes[self.pos] == b'.' {
            self.pos += 1;
            // Must have at least one digit after '.'
            if self.pos >= bytes.len() || !bytes[self.pos].is_ascii_digit() {
                return Err(());
            }
            while self.pos < bytes.len() && bytes[self.pos].is_ascii_digit() {
                self.pos += 1;
            }
        }

        // Exponent part
        if self.pos < bytes.len() && (bytes[self.pos] == b'e' || bytes[self.pos] == b'E') {
            self.pos += 1;
            if self.pos < bytes.len() && (bytes[self.pos] == b'+' || bytes[self.pos] == b'-') {
                self.pos += 1;
            }
            // Must have at least one digit in exponent
            if self.pos >= bytes.len() || !bytes[self.pos].is_ascii_digit() {
                return Err(());
            }
            while self.pos < bytes.len() && bytes[self.pos].is_ascii_digit() {
                self.pos += 1;
            }
        }

        let num_str = &self.s[start..self.pos];
        Ok(JsonValue::Number(num_str.to_string()))
    }

    fn parse_hex4(&mut self) -> Result<u32, ()> {
        let bytes = self.s.as_bytes();
        let mut val: u32 = 0;
        for _ in 0..4 {
            if self.pos >= bytes.len() {
                return Err(());
            }
            let c = bytes[self.pos];
            self.pos += 1;
            let d = match c {
                b'0'..=b'9' => (c - b'0') as u32,
                b'a'..=b'f' => (c - b'a' + 10) as u32,
                b'A'..=b'F' => (c - b'A' + 10) as u32,
                _ => return Err(()),
            };
            val = val * 16 + d;
        }
        Ok(val)
    }

    fn parse_string_value(&mut self) -> Result<Vec<u32>, ()> {
        let bytes = self.s.as_bytes();
        // Expect opening quote
        if bytes.get(self.pos) != Some(&b'"') {
            return Err(());
        }
        self.pos += 1;

        let mut result: Vec<u32> = Vec::new();

        loop {
            if self.pos >= bytes.len() {
                return Err(());
            }
            let c = bytes[self.pos];
            self.pos += 1;

            match c {
                b'"' => {
                    break;
                }
                b'\\' => {
                    if self.pos >= bytes.len() {
                        return Err(());
                    }
                    let esc = bytes[self.pos];
                    self.pos += 1;
                    match esc {
                        b'"' => result.push(0x22),
                        b'\\' => result.push(0x5C),
                        b'/' => result.push(0x2F),
                        b'b' => result.push(0x08),
                        b'f' => result.push(0x0C),
                        b'n' => result.push(0x0A),
                        b'r' => result.push(0x0D),
                        b't' => result.push(0x09),
                        b'u' => {
                            let code_point = self.parse_hex4()?;
                            
                            // Check for surrogate pair
                            if code_point >= 0xD800 && code_point <= 0xDBFF {
                                // High surrogate. Look ahead for \uXXXX low surrogate.
                                if self.pos + 5 < bytes.len() 
                                    && bytes[self.pos] == b'\\' 
                                    && bytes[self.pos + 1] == b'u' 
                                {
                                    let saved_pos = self.pos;
                                    self.pos += 2; // skip \u
                                    let low_result = self.parse_hex4();
                                    
                                    match low_result {
                                        Ok(low) if low >= 0xDC00 && low <= 0xDFFF => {
                                            // Valid surrogate pair
                                            let combined = 0x10000 + ((code_point - 0xD800) << 10) + (low - 0xDC00);
                                            result.push(combined);
                                        }
                                        _ => {
                                            // Invalid or missing low surrogate. Revert position and push high surrogate as-is.
                                            self.pos = saved_pos;
                                            result.push(code_point);
                                        }
                                    }
                                } else {
                                    // No lookahead possible or invalid format. Push high surrogate as-is.
                                    result.push(code_point);
                                }
                            } else {
                                // Normal character or lone low surrogate
                                result.push(code_point);
                            }
                        }
                        _ => return Err(()),
                    }
                }
                _ => {
                    // Raw control characters below U+0020 are invalid inside strings
                    if c < 0x20 {
                        return Err(());
                    }
                    
                    // Decode UTF-8 sequence starting at this byte
                    // We already consumed the first byte `c`.
                    let mut cp = decode_utf8_char(c, &bytes, &mut self.pos)?;
                    result.push(cp);
                }
            }
        }

        Ok(result)
    }

    fn parse_array(&mut self) -> Result<JsonValue, ()> {
        self.expect_char(b'[')?;
        self.skip_whitespace();

        let mut elements: Vec<JsonValue> = Vec::new();

        if self.peek_byte() == Some(b']') {
            self.pos += 1;
            return Ok(JsonValue::Array(elements));
        }

        loop {
            let value = self.parse_value()?;
            elements.push(value);
            self.skip_whitespace();

            let b = self.peek_byte().ok_or(())?;
            if b == b',' {
                self.pos += 1;
                self.skip_whitespace();
                // Check for trailing comma
                if self.peek_byte() == Some(b']') {
                    return Err(());
                }
            } else if b == b']' {
                self.pos += 1;
                break;
            } else {
                return Err(());
            }
        }

        Ok(JsonValue::Array(elements))
    }

    fn parse_object(&mut self) -> Result<JsonValue, ()> {
        self.expect_char(b'{')?;
        self.skip_whitespace();

        let mut members: Vec<(Vec<u32>, JsonValue)> = Vec::new();

        if self.peek_byte() == Some(b'}') {
            self.pos += 1;
            return Ok(JsonValue::Object(members));
        }

        loop {
            // Parse key
            let key_code_points = self.parse_string_value()?;

            self.skip_whitespace();
            self.expect_char(b':')?;
            self.skip_whitespace();

            let value = self.parse_value()?;

            // Handle duplicate keys: last wins.
            let mut found = false;
            for m in members.iter_mut() {
                if m.0 == key_code_points {
                    m.1 = value;
                    found = true;
                    break;
                }
            }
            if !found {
                members.push((key_code_points, value));
            }

            self.skip_whitespace();
            let b = self.peek_byte().ok_or(())?;
            if b == b',' {
                self.pos += 1;
                self.skip_whitespace();
                // Check for trailing comma
                if self.peek_byte() == Some(b'}') {
                    return Err(());
                }
            } else if b == b'}' {
                self.pos += 1;
                break;
            } else {
                return Err(());
            }
        }

        Ok(JsonValue::Object(members))
    }
}

// Helper to decode a single UTF-8 character from bytes starting at `pos` (which has already advanced past the first byte)
// Returns the code point and updates `pos` to point after the character.
fn decode_utf8_char(first_byte: u8, all_bytes: &[u8], pos: &mut usize) -> Result<u32, ()> {
    let len = all_bytes.len();
    
    if first_byte < 0x80 {
        return Ok(first_byte as u32);
    }

    let mut cp: u32;
    let extra_bytes: usize;

    if first_byte >= 0xC0 && first_byte <= 0xDF {
        cp = (first_byte & 0x1F) as u32;
        extra_bytes = 1;
    } else if first_byte >= 0xE0 && first_byte <= 0xEF {
        cp = (first_byte & 0x0F) as u32;
        extra_bytes = 2;
    } else if first_byte >= 0xF0 && first_byte <= 0xF7 {
        cp = (first_byte & 0x07) as u32;
        extra_bytes = 3;
    } else {
        return Err(()); // Invalid leading byte
    }

    if *pos + extra_bytes > len {
        return Err(()); // Unexpected end of input
    }

    for i in 0..extra_bytes {
        let b = all_bytes[*pos + i];
        if b & 0xC0 != 0x80 {
            return Err(()); // Invalid continuation byte
        }
        cp = (cp << 6) | (b & 0x3F) as u32;
    }

    *pos += extra_bytes;

    // Check for overlong encodings
    if extra_bytes == 1 && cp < 0x80 {
        return Err(());
    }
    if extra_bytes == 2 && cp < 0x800 {
        return Err(());
    }
    if extra_bytes == 3 && cp < 0x10000 {
        return Err(());
    }

    // Check for surrogates encoded directly in UTF-8 (invalid in strict UTF-8, but JSON allows them via escapes only)
    // If raw bytes contain surrogates, they are technically invalid UTF-8 sequences representing valid Unicode scalar values?
    // Actually, RFC 8259 says "JSON text shall be encoded using UTF-8". It doesn't explicitly forbid surrogate pairs in raw bytes,
    // but standard UTF-8 decoders reject them. However, our parser handles \uD800 etc. separately.
    // If we encounter raw bytes that decode to a surrogate range, it's likely an error or should be treated as such.
    // Given the prompt says "raw control characters ... is invalid", it implies strictness.
    // Let's assume raw surrogates are invalid or just pass them through? 
    // Standard behavior: Rust's `str::from_utf8` fails on surrogates.
    // Since we are building a custom parser, let's allow it to pass through as code points, 
    // because the task focuses on escape handling. But wait, if the input has raw surrogates, 
    // they are not valid UTF-8. The task says "Read one JSON document (RFC 8259)".
    // RFC 8259 Section 8.1: "JSON text shall be encoded using UTF-8."
    // And UTF-8 does not encode surrogates. So raw surrogates in input are invalid.
    if cp >= 0xD800 && cp <= 0xDFFF {
        return Err(());
    }

    Ok(cp)
}

fn utf16_cmp(a: &Vec<u32>, b: &Vec<u32>) -> std::cmp::Ordering {
    // Convert code points to UTF-16 units for comparison
    let mut a_units: Vec<u16> = Vec::with_capacity(a.len());
    for &cp in a {
        if cp < 0x10000 {
            a_units.push(cp as u16);
        } else {
            let hi = 0xD800 + ((cp - 0x10000) >> 10) as u16;
            let lo = 0xDC00 + ((cp - 0x10000) & 0x3FF) as u16;
            a_units.push(hi);
            a_units.push(lo);
        }
    }

    let mut b_units: Vec<u16> = Vec::with_capacity(b.len());
    for &cp in b {
        if cp < 0x10000 {
            b_units.push(cp as u16);
        } else {
            let hi = 0xD800 + ((cp - 0x10000) >> 10) as u16;
            let lo = 0xDC00 + ((cp - 0x10000) & 0x3FF) as u16;
            b_units.push(hi);
            b_units.push(lo);
        }
    }

    a_units.cmp(&b_units)
}

fn write_value(value: &JsonValue, indent_level: usize, out: &mut String) {
    let indent = " ".repeat(indent_level * 2);
    match value {
        JsonValue::Null => {
            out.push_str("null");
        }
        JsonValue::Bool(b) => {
            if *b {
                out.push_str("true");
            } else {
                out.push_str("false");
            }
        }
        JsonValue::Number(n) => {
            out.push_str(n);
        }
        JsonValue::Str(cps) => {
            write_string(cps, out);
        }
        JsonValue::Array(arr) => {
            if arr.is_empty() {
                out.push_str("[]");
            } else {
                out.push_str("[\n");
                for (i, elem) in arr.iter().enumerate() {
                    out.push_str(&" ".repeat((indent_level + 1) * 2));
                    write_value(elem, indent_level + 1, out);
                    if i < arr.len() - 1 {
                        out.push(',');
                    }
                    out.push('\n');
                }
                out.push_str(&indent);
                out.push(']');
            }
        }
        JsonValue::Object(members) => {
            if members.is_empty() {
                out.push_str("{}");
            } else {
                // Sort members by UTF-16 code units of keys
                let mut sorted_members: Vec<&(Vec<u32>, JsonValue)> = members.iter().collect();
                sorted_members.sort_by(|a, b| utf16_cmp(&a.0, &b.0));

                out.push_str("{\n");
                for (i, (key, val)) in sorted_members.iter().enumerate() {
                    out.push_str(&" ".repeat((indent_level + 1) * 2));
                    write_string(key, out);
                    out.push_str(": ");
                    write_value(val, indent_level + 1, out);
                    if i < sorted_members.len() - 1 {
                        out.push(',');
                    }
                    out.push('\n');
                }
                out.push_str(&indent);
                out.push('}');
            }
        }
    }
}

fn write_string(cps: &[u32], out: &mut String) {
    out.push('"');
    for &cp in cps {
        if cp == 0x22 {
            out.push_str("\\\"");
        } else if cp == 0x5C {
            out.push_str("\\\\");
        } else if cp == 0x0A {
            out.push_str("\\n");
        } else if cp == 0x09 {
            out.push_str("\\t");
        } else if cp == 0x0D {
            out.push_str("\\r");
        } else if cp < 0x20 {
            out.push_str(&format!("\\u{:04x}", cp));
        } else if cp >= 0xD800 && cp <= 0xDFFF {
            // Unpaired surrogate
            out.push_str(&format!("\\u{:04x}", cp));
        } else {
            // Encode cp as UTF-8 into string
            if cp < 0x80 {
                out.push(cp as u8 as char);
            } else if cp < 0x800 {
                out.push(((0xC0 | (cp >> 6)) as u8) as char);
                out.push(((0x80 | (cp & 0x3F)) as u8) as char);
            } else if cp < 0x10000 {
                out.push(((0xE0 | (cp >> 12)) as u8) as char);
                out.push(((0x80 | ((cp >> 6) & 0x3F)) as u8) as char);
                out.push(((0x80 | (cp & 0x3F)) as u8) as char);
            } else {
                out.push(((0xF0 | (cp >> 18)) as u8) as char);
                out.push(((0x80 | ((cp >> 12) & 0x3F)) as u8) as char);
                out.push(((0x80 | ((cp >> 6) & 0x3F)) as u8) as char);
                out.push(((0x80 | (cp & 0x3F)) as u8) as char);
            }
        }
    }
    out.push('"');
}

fn parse_json(input: &str) -> Result<JsonValue, ()> {
    let mut parser = Parser::new(input);
    parser.skip_whitespace();
    let value = parser.parse_value()?;
    parser.skip_whitespace();
    if parser.pos != input.len() {
        return Err(());
    }
    Ok(value)
}
