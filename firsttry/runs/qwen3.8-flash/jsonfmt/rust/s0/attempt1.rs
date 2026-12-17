use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        println!("ERR");
        return;
    }

    match parse_json(&input) {
        Ok(value) => {
            let output = serialize_value(&value, 0);
            print!("{}", output);
            // Ensure trailing newline
            if !output.ends_with('\n') {
                println!();
            }
        }
        Err(_) => {
            println!("ERR");
        }
    }
}

#[derive(Debug, Clone)]
enum JsonValue {
    Null,
    Bool(bool),
    Number(String),
    Str(Vec<u16>), // UTF-16 code units for sorting keys
    Array(Vec<JsonValue>),
    Object(Vec<(Vec<u16>, JsonValue)>), // Keys as UTF-16, values
}

struct Parser<'a> {
    chars: Vec<char>,
    pos: usize,
    len: usize,
}

impl<'a> Parser<'a> {
    fn new(s: &'a str) -> Self {
        let chars: Vec<char> = s.chars().collect();
        let len = chars.len();
        Parser { chars, pos: 0, len }
    }

    fn skip_whitespace(&mut self) {
        while self.pos < self.len {
            match self.chars[self.pos] {
                ' ' | '\t' | '\r' | '\n' => self.pos += 1,
                _ => break,
            }
        }
    }

    fn peek(&self) -> Option<char> {
        if self.pos < self.len {
            Some(self.chars[self.pos])
        } else {
            None
        }
    }

    fn consume(&mut self) -> Option<char> {
        if self.pos < self.len {
            let c = self.chars[self.pos];
            self.pos += 1;
            Some(c)
        } else {
            None
        }
    }

    fn expect(&mut self, c: char) -> Result<(), String> {
        if self.consume() == Some(c) {
            Ok(())
        } else {
            Err(format!("Expected '{}'", c))
        }
    }

    fn parse_value(&mut self) -> Result<JsonValue, String> {
        self.skip_whitespace();
        match self.peek() {
            Some('n') => self.parse_null(),
            Some('t') => self.parse_true(),
            Some('f') => self.parse_false(),
            Some('"') => self.parse_string(),
            Some('{') => self.parse_object(),
            Some('[') => self.parse_array(),
            Some(c) if c == '-' || c.is_ascii_digit() => self.parse_number(),
            _ => Err("Unexpected character".to_string()),
        }
    }

    fn parse_null(&mut self) -> Result<JsonValue, String> {
        for expected in ['n', 'u', 'l', 'l'] {
            if self.consume() != Some(expected) {
                return Err("Invalid null".to_string());
            }
        }
        Ok(JsonValue::Null)
    }

    fn parse_true(&mut self) -> Result<JsonValue, String> {
        for expected in ['t', 'r', 'u', 'e'] {
            if self.consume() != Some(expected) {
                return Err("Invalid true".to_string());
            }
        }
        Ok(JsonValue::Bool(true))
    }

    fn parse_false(&mut self) -> Result<JsonValue, String> {
        for expected in ['f', 'a', 'l', 's', 'e'] {
            if self.consume() != Some(expected) {
                return Err("Invalid false".to_string());
            }
        }
        Ok(JsonValue::Bool(false))
    }

    fn parse_number(&mut self) -> Result<JsonValue, String> {
        let start = self.pos;
        
        // Optional minus
        if self.peek() == Some('-') {
            self.pos += 1;
        }
        
        // Integer part
        match self.peek() {
            Some('0') => {
                self.pos += 1;
                // After leading zero, must not be followed by digit (no 01)
                if let Some(c) = self.peek() {
                    if c.is_ascii_digit() {
                        return Err("Leading zeros not allowed".to_string());
                    }
                }
            }
            Some(c) if c >= '1' && c <= '9' => {
                self.pos += 1;
                while let Some(c) = self.peek() {
                    if c.is_ascii_digit() {
                        self.pos += 1;
                    } else {
                        break;
                    }
                }
            }
            _ => return Err("Invalid number".to_string()),
        }
        
        // Fractional part
        if self.peek() == Some('.') {
            self.pos += 1;
            if !self.peek().map_or(false, |c| c.is_ascii_digit()) {
                return Err("Missing digits after decimal point".to_string());
            }
            while let Some(c) = self.peek() {
                if c.is_ascii_digit() {
                    self.pos += 1;
                } else {
                    break;
                }
            }
        }
        
        // Exponent part
        if self.peek() == Some('e') || self.peek() == Some('E') {
            self.pos += 1;
            if self.peek() == Some('+') || self.peek() == Some('-') {
                self.pos += 1;
            }
            if !self.peek().map_or(false, |c| c.is_ascii_digit()) {
                return Err("Missing digits in exponent".to_string());
            }
            while let Some(c) = self.peek() {
                if c.is_ascii_digit() {
                    self.pos += 1;
                } else {
                    break;
                }
            }
        }
        
        let num_str: String = self.chars[start..self.pos].iter().collect();
        Ok(JsonValue::Number(num_str))
    }

    fn parse_string(&mut self) -> Result<JsonValue, String> {
        self.expect('"')?;
        let mut utf16_units: Vec<u16> = Vec::new();
        
        loop {
            let c = match self.consume() {
                Some(c) => c,
                None => return Err("Unterminated string".to_string()),
            };
            
            match c {
                '"' => break,
                '\\' => {
                    let esc = match self.consume() {
                        Some(e) => e,
                        None => return Err("Unterminated escape".to_string()),
                    };
                    match esc {
                        '"' => utf16_units.push('"' as u16),
                        '\\' => utf16_units.push('\\' as u16),
                        '/' => utf16_units.push('/' as u16),
                        'b' => utf16_units.push('\u{0008}' as u16),
                        'f' => utf16_units.push('\u{000C}' as u16),
                        'n' => utf16_units.push('\n' as u16),
                        'r' => utf16_units.push('\r' as u16),
                        't' => utf16_units.push('\t' as u16),
                        'u' => {
                            let cp = self.parse_hex4()?;
                            // Check for surrogate pair
                            if (0xD800..=0xDBFF).contains(&cp) {
                                // High surrogate, expect low surrogate
                                if self.peek() == Some('\\') {
                                    let save_pos = self.pos;
                                    self.pos += 1;
                                    if self.peek() == Some('u') {
                                        self.pos += 1;
                                        match self.parse_hex4() {
                                            Ok(low) if (0xDC00..=0xDFFF).contains(&low) => {
                                                let combined = 0x10000 + ((cp - 0xD800) << 10) + (low - 0xDC00);
                                                // Convert to UTF-16 code units (surrogate pair)
                                                let high_surrogate = 0xD800 + ((combined - 0x10000) >> 10);
                                                let low_surrogate = 0xDC00 + ((combined - 0x10000) & 0x3FF);
                                                utf16_units.push(high_surrogate as u16);
                                                utf16_units.push(low_surrogate as u16);
                                            }
                                            _ => {
                                                // Invalid or not a low surrogate: treat first as unpaired surrogate
                                                utf16_units.push(cp as u16);
                                                self.pos = save_pos;
                                            }
                                        }
                                    } else {
                                        self.pos = save_pos;
                                        utf16_units.push(cp as u16);
                                    }
                                } else {
                                    utf16_units.push(cp as u16);
                                }
                            } else if (0xDC00..=0xDFFF).contains(&cp) {
                                // Unpaired low surrogate
                                utf16_units.push(cp as u16);
                            } else {
                                // BMP character
                                utf16_units.push(cp as u16);
                            }
                        }
                        _ => return Err("Unknown escape sequence".to_string()),
                    }
                }
                _ => {
                    // Raw control characters are invalid inside strings
                    if c < '\u{0020}' {
                        return Err("Control character in string".to_string());
                    }
                    // Convert char to UTF-16 code units
                    let mut buf = [0u16; 2];
                    let encoded = c.encode_utf16(&mut buf);
                    for &unit in encoded {
                        utf16_units.push(unit);
                    }
                }
            }
        }
        
        Ok(JsonValue::Str(utf16_units))
    }

    fn parse_hex4(&mut self) -> Result<u32, String> {
        let mut val: u32 = 0;
        for _ in 0..4 {
            let c = match self.consume() {
                Some(c) => c,
                None => return Err("Incomplete hex escape".to_string()),
            };
            let digit = match c {
                '0'..='9' => c as u32 - '0' as u32,
                'a'..='f' => c as u32 - 'a' as u32 + 10,
                'A'..='F' => c as u32 - 'A' as u32 + 10,
                _ => return Err("Invalid hex digit".to_string()),
            };
            val = val * 16 + digit;
        }
        Ok(val)
    }

    fn parse_object(&mut self) -> Result<JsonValue, String> {
        self.expect('{')?;
        self.skip_whitespace();
        
        let mut members: Vec<(Vec<u16>, JsonValue)> = Vec::new();
        
        if self.peek() == Some('}') {
            self.pos += 1;
            return Ok(JsonValue::Object(members));
        }
        
        loop {
            self.skip_whitespace();
            // Parse key
            let key_val = self.parse_string()?;
            let key = match key_val {
                JsonValue::Str(k) => k,
                _ => unreachable!(),
            };
            
            self.skip_whitespace();
            self.expect(':')?;
            self.skip_whitespace();
            let value = self.parse_value()?;
            
            // Handle duplicate keys: last one wins. We'll keep all and deduplicate later,
            // or replace here. For simplicity, we collect and then deduplicate preserving order
            // but since "last wins", we can just push and handle at serialization time,
            // or better: use a map-like approach. But we need to preserve insertion order
            // except that later duplicates overwrite earlier ones. Let's just store all
            // and handle during serialization by iterating backwards or using a HashMap
            // keyed by the UTF-16 vector. Actually simpler: store in vec, and when serializing,
            // we sort keys anyway, so we need to make sure only the last occurrence of each
            // unique key is kept. Let's do it now: find existing entry with same key and replace.
            
            let mut replaced = false;
            for i in 0..members.len() {
                if members[i].0 == key {
                    members[i].1 = value.clone();
                    replaced = true;
                    break;
                }
            }
            if !replaced {
                members.push((key, value));
            }
            
            self.skip_whitespace();
            match self.peek() {
                Some(',') => {
                    self.pos += 1;
                }
                Some('}') => {
                    self.pos += 1;
                    break;
                }
                _ => return Err("Expected ',' or '}' in object".to_string()),
            }
        }
        
        Ok(JsonValue::Object(members))
    }

    fn parse_array(&mut self) -> Result<JsonValue, String> {
        self.expect('[')?;
        self.skip_whitespace();
        
        let mut elements: Vec<JsonValue> = Vec::new();
        
        if self.peek() == Some(']') {
            self.pos += 1;
            return Ok(JsonValue::Array(elements));
        }
        
        loop {
            self.skip_whitespace();
            let value = self.parse_value()?;
            elements.push(value);
            
            self.skip_whitespace();
            match self.peek() {
                Some(',') => {
                    self.pos += 1;
                }
                Some(']') => {
                    self.pos += 1;
                    break;
                }
                _ => return Err("Expected ',' or ']' in array".to_string()),
            }
        }
        
        Ok(JsonValue::Array(elements))
    }
}

fn parse_json(input: &str) -> Result<JsonValue, String> {
    let mut parser = Parser::new(input);
    parser.skip_whitespace();
    
    if parser.pos >= parser.len {
        return Err("Empty input".to_string());
    }
    
    let value = parser.parse_value()?;
    
    parser.skip_whitespace();
    if parser.pos < parser.len {
        return Err("Trailing garbage".to_string());
    }
    
    Ok(value)
}

fn utf16_to_string(units: &[u16]) -> String {
    let mut result = String::new();
    let mut i = 0;
    while i < units.len() {
        let unit = units[i];
        if (0xD800..=0xDBFF).contains(&unit) {
            // High surrogate
            if i + 1 < units.len() && (0xDC00..=0xDFFF).contains(&units[i + 1]) {
                let low = units[i + 1];
                let codepoint = 0x10000 + ((unit as u32 - 0xD800) << 10) + (low as u32 - 0xDC00);
                if let Some(ch) = char::from_u32(codepoint) {
                    result.push(ch);
                }
                i += 2;
            } else {
                // Unpaired high surrogate: encode as replacement or raw? 
                // Per spec, we output \uDXXX for unpaired surrogates.
                // But this function is used for building the final string representation.
                // We need to handle encoding back. Let's rethink.
                // Actually, we should encode directly from UTF-16 units to JSON string format.
                // This helper might not be needed if we encode inline.
                i += 1;
            }
        } else if (0xDC00..=0xDFFF).contains(&unit) {
            // Unpaired low surrogate
            i += 1;
        } else {
            if let Some(ch) = char::from_u32(unit as u32) {
                result.push(ch);
            }
            i += 1;
        }
    }
    result
}

fn encode_json_string_from_utf16(units: &[u16]) -> String {
    let mut result = String::new();
    result.push('"');
    
    let mut i = 0;
    while i < units.len() {
        let unit = units[i];
        
        if (0xD800..=0xDBFF).contains(&unit) {
            // High surrogate
            if i + 1 < units.len() && (0xDC00..=0xDFFF).contains(&units[i + 1]) {
                let low = units[i + 1];
                let codepoint = 0x10000 + ((unit as u32 - 0xD800) << 10) + (low as u32 - 0xDC00);
                // Encode valid supplementary character
                if let Some(ch) = char::from_u32(codepoint) {
                    encode_char_to_json_string(&mut result, ch);
                }
                i += 2;
            } else {
                // Unpaired high surrogate
                result.push_str(&format!("\\u{:04x}", unit));
                i += 1;
            }
        } else if (0xDC00..=0xDFFF).contains(&unit) {
            // Unpaired low surrogate
            result.push_str(&format!("\\u{:04x}", unit));
            i += 1;
        } else {
            // BMP character
            if let Some(ch) = char::from_u32(unit as u32) {
                encode_char_to_json_string(&mut result, ch);
            }
            i += 1;
        }
    }
    
    result.push('"');
    result
}

fn encode_char_to_json_string(result: &mut String, ch: char) {
    match ch {
        '"' => result.push_str("\\\""),
        '\\' => result.push_str("\\\\"),
        '\n' => result.push_str("\\n"),
        '\r' => result.push_str("\\r"),
        '\t' => result.push_str("\\t"),
        c if c < '\u{0020}' => {
            result.push_str(&format!("\\u{:04x}", c as u32));
        }
        c => {
            result.push(c);
        }
    }
}

fn compare_utf16_keys(a: &[u16], b: &[u16]) -> std::cmp::Ordering {
    // Compare by UTF-16 code units lexicographically
    let min_len = a.len().min(b.len());
    for i in 0..min_len {
        if a[i] != b[i] {
            return a[i].cmp(&b[i]);
        }
    }
    a.len().cmp(&b.len())
}

fn serialize_value(value: &JsonValue, indent_level: usize) -> String {
    match value {
        JsonValue::Null => "null".to_string(),
        JsonValue::Bool(b) => if *b { "true".to_string() } else { "false".to_string() },
        JsonValue::Number(n) => n.clone(),
        JsonValue::Str(units) => encode_json_string_from_utf16(units),
        JsonValue::Array(elements) => {
            if elements.is_empty() {
                return "[]".to_string();
            }
            let indent = "  ".repeat(indent_level + 1);
            let closing_indent = "  ".repeat(indent_level);
            let mut result = String::from("[\n");
            for (i, elem) in elements.iter().enumerate() {
                result.push_str(&indent);
                result.push_str(&serialize_value(elem, indent_level + 1));
                if i < elements.len() - 1 {
                    result.push(',');
                }
                result.push('\n');
            }
            result.push_str(&closing_indent);
            result.push(']');
            result
        }
        JsonValue::Object(members) => {
            if members.is_empty() {
                return "{}".to_string();
            }
            
            // Sort members by key (UTF-16 code units)
            let mut sorted_members: Vec<&(Vec<u16>, JsonValue)> = members.iter().collect();
            sorted_members.sort_by(|a, b| compare_utf16_keys(&a.0, &b.0));
            
            let indent = "  ".repeat(indent_level + 1);
            let closing_indent = "  ".repeat(indent_level);
            let mut result = String::from("{\n");
            
            for (i, member) in sorted_members.iter().enumerate() {
                result.push_str(&indent);
                result.push_str(&encode_json_string_from_utf16(&member.0));
                result.push_str(": ");
                result.push_str(&serialize_value(&member.1, indent_level + 1));
                if i < sorted_members.len() - 1 {
                    result.push(',');
                }
                result.push('\n');
            }
            
            result.push_str(&closing_indent);
            result.push('}');
            result
        }
    }
}
