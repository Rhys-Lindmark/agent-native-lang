#![allow(nonstandard_style)]
use std::collections::BTreeMap;
use std::io::{self, Read};

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum Token {
    CurlyOpen,
    CurlyClose,
    SquareOpen,
    SquareClose,
    Colon,
    Comma,
    True,
    False,
    Null,
    Number,
    String,
    Whitespace,
    Invalid,
}

fn peek_char(input: &[u8], pos: usize) -> Option<u8> {
    input.get(pos).copied()
}

fn peek_is_whitespace(c: u8) -> bool {
    matches!(c, b' ' | b'\t' | b'\r' | b'\n')
}

fn read_token(input: &[u8], pos: usize) -> (Token, usize) {
    let c = match peek_char(input, pos) {
        Some(c) => c,
        None => return (Token::Invalid, pos),
    };

    match c {
        b'{' => (Token::CurlyOpen, pos + 1),
        b'}' => (Token::CurlyClose, pos + 1),
        b'[' => (Token::SquareOpen, pos + 1),
        b']' => (Token::SquareClose, pos + 1),
        b':' => (Token::Colon, pos + 1),
        b',' => (Token::Comma, pos + 1),
        b't' if input.get(pos..pos + 4) == Some(b"true") => (Token::True, pos + 4),
        b'f' if input.get(pos..pos + 5) == Some(b"false") => (Token::False, pos + 5),
        b'n' if input.get(pos..pos + 4) == Some(b"null") => (Token::Null, pos + 4),
        b'"' => {
            let mut i = pos + 1;
            let mut escaped = false;
            while let Some(&ch) = input.get(i) {
                match ch {
                    b'\\' if !escaped => escaped = true,
                    b'"' if !escaped => break,
                    _ if escaped => {
                        if ch == b'u' {
                            if i + 5 > input.len() {
                                return (Token::Invalid, pos);
                            }
                            let hex = &input[i + 1..i + 5];
                            if !hex.iter().all(|&c| c.is_ascii_hexdigit()) {
                                return (Token::Invalid, pos);
                            }
                            i += 5;
                        } else if matches!(ch, b'\\' | b'/' | b'b' | b'f' | b'n' | b'r' | b't') {
                            i += 1;
                        } else {
                            return (Token::Invalid, pos);
                        }
                        escaped = false;
                    }
                    _ => i += 1,
                }
            }
            if input.get(i) != Some(&b'"') {
                return (Token::Invalid, pos);
            }
            (Token::String, i + 1)
        }
        c if c.is_ascii_digit() || c == b'-' => {
            let mut i = pos;
            if c == b'-' {
                i += 1;
            }
            if let Some(&b'0') = input.get(i) {
                i += 1;
                if let Some(&c) = input.get(i) {
                    if c.is_ascii_digit() {
                        return (Token::Invalid, pos);
                    }
                }
            } else if let Some(c) = input.get(i) {
                if !c.is_ascii_digit() {
                    return (Token::Invalid, pos);
                }
                while let Some(&c) = input.get(i) {
                    if c == b'.' || c == b'e' || c == b'E' || c == b'+' || c == b'-' {
                        i += 1;
                    } else if c.is_ascii_digit() {
                        i += 1;
                    } else {
                        break;
                    }
                }
            }
            (Token::Number, i)
        }
        _ if peek_is_whitespace(c) => {
            let mut i = pos + 1;
            while let Some(&c) = input.get(i) {
                if !peek_is_whitespace(c) {
                    break;
                }
                i += 1;
            }
            (Token::Whitespace, i)
        }
        _ => (Token::Invalid, pos),
    }
}

#[derive(Debug, Clone)]
enum JsonValue {
    Object(BTreeMap<String, JsonValue>),
    Array(Vec<JsonValue>),
    String(String),
    Number(String),
    Bool(bool),
    Null,
}

fn parse_value(input: &[u8], pos: usize) -> (Option<JsonValue>, usize) {
    let (token, new_pos) = read_token(input, pos);
    match token {
        Token::CurlyOpen => parse_object(input, new_pos),
        Token::SquareOpen => parse_array(input, new_pos),
        Token::String => parse_string(input, new_pos),
        Token::Number => parse_number(input, new_pos),
        Token::True => (Some(JsonValue::Bool(true)), new_pos),
        Token::False => (Some(JsonValue::Bool(false)), new_pos),
        Token::Null => (Some(JsonValue::Null), new_pos),
        _ => (None, pos),
    }
}

fn parse_object(input: &[u8], mut pos: usize) -> (Option<JsonValue>, usize) {
    let mut map = BTreeMap::new();
    let (_, new_pos) = read_token(input, pos);
    pos = new_pos;

    if let Some(&b'}') = input.get(pos - 1) {
        return (Some(JsonValue::Object(map)), pos);
    }

    loop {
        let (key_tok, new_pos) = read_token(input, pos);
        if key_tok != Token::String {
            return (None, pos);
        }
        let (key, new_pos) = parse_string(input, new_pos);
        let key = match key {
            Some(JsonValue::String(s)) => s,
            _ => return (None, pos),
        };

        let (colon_tok, new_pos) = read_token(input, new_pos);
        if colon_tok != Token::Colon {
            return (None, pos);
        }

        let (value, new_pos) = parse_value(input, new_pos);
        let value = match value {
            Some(v) => v,
            None => return (None, pos),
        };

        map.insert(key, value);

        let (comma_tok, new_pos) = read_token(input, new_pos);
        match comma_tok {
            Token::Comma => {
                pos = new_pos;
            }
            Token::CurlyClose => {
                return (Some(JsonValue::Object(map)), new_pos + 1);
            }
            _ => return (None, pos),
        }
    }
}

fn parse_array(input: &[u8], mut pos: usize) -> (Option<JsonValue>, usize) {
    let mut vec = Vec::new();
    let (_, new_pos) = read_token(input, pos);
    pos = new_pos;

    if let Some(&b']') = input.get(pos - 1) {
        return (Some(JsonValue::Array(vec)), pos);
    }

    loop {
        let (value, new_pos) = parse_value(input, pos);
        let value = match value {
            Some(v) => v,
            None => return (None, pos),
        };
        vec.push(value);

        let (comma_tok, new_pos) = read_token(input, new_pos);
        match comma_tok {
            Token::Comma => {
                pos = new_pos;
            }
            Token::SquareClose => {
                return (Some(JsonValue::Array(vec)), new_pos + 1);
            }
            _ => return (None, pos),
        }
    }
}

fn parse_string(input: &[u8], pos: usize) -> (Option<JsonValue>, usize) {
    let (token, new_pos) = read_token(input, pos);
    if token != Token::String {
        return (None, pos);
    }

    let mut s = Vec::new();
    let mut i = pos + 1; // skip opening quote
    let mut escaped = false;

    while let Some(&c) = input.get(i) {
        match c {
            b'"' if !escaped => {
                let string = String::from_utf8_lossy(&s).into();
                return (Some(JsonValue::String(string)), i + 1);
            }
            b'\\' if !escaped => {
                escaped = true;
                i += 1;
                continue;
            }
            _ if escaped => {
                match c {
                    b'"' | b'\\' | b'/' | b'b' | b'f' | b'n' | b'r' | b't' => {
                        s.push(match c {
                            b'"' => b'"',
                            b'\\' => b'\\',
                            b'/' => b'/',
                            b'b' => b'\x08',
                            b'f' => b'\x0C',
                            b'n' => b'\n',
                            b'r' => b'\r',
                            b't' => b'\t',
                            _ => unreachable!(),
                        });
                    }
                    b'u' => {
                        if i + 5 > input.len() {
                            return (None, pos);
                        }
                        let hex = &input[i + 1..i + 5];
                        let code = u32::from_str_radix(std::str::from_utf8(hex).unwrap(), 16)
                            .map_err(|_| ())
                            .unwrap();
                        if (0xD800..=0xDFFF).contains(&code) {
                            return (None, pos);
                        }
                        if let Some(ch) = char::from_u32(code) {
                            s.extend_from_slice(ch.to_string().as_bytes());
                        } else {
                            return (None, pos);
                        }
                        i += 5;
                        escaped = false;
                        continue;
                    }
                    _ => return (None, pos),
                }
                escaped = false;
            }
            c if c < 0x20 => return (None, pos),
            _ => s.push(c),
        }
        i += 1;
    }

    (None, pos)
}

fn parse_number(_input: &[u8], pos: usize) -> (Option<JsonValue>, usize) {
    // For this task, we just preserve the original number string
    // We'll find the end of the number token
    let mut i = pos;
    while let Some(&c) = _input.get(i) {
        match c {
            b'0'..=b'9' | b'-' | b'+' | b'.' | b'e' | b'E' => i += 1,
            _ => break,
        }
    }
    let num_str = String::from_utf8_lossy(&_input[pos..i]).into();
    (Some(JsonValue::Number(num_str)), i)
}

fn print_canonical(value: &JsonValue, output: &mut String, indent: usize) {
    match value {
        JsonValue::Object(map) => {
            if map.is_empty() {
                output.push_str("{}");
            } else {
                output.push_str("{\n");
                for (i, (k, v)) in map.iter().enumerate() {
                    output.push_str(&" ".repeat(indent + 2));
                    output.push('"');
                    output.push_str(k);
                    output.push_str("\": ");
                    print_canonical(v, output, indent + 2);
                    if i < map.len() - 1 {
                        output.push_str(",\n");
                    } else {
                        output.push('\n');
                    }
                }
                output.push_str(&" ".repeat(indent));
                output.push('}');
            }
        }
        JsonValue::Array(vec) => {
            if vec.is_empty() {
                output.push_str("[]");
            } else {
                output.push_str("[\n");
                for (i, v) in vec.iter().enumerate() {
                    output.push_str(&" ".repeat(indent + 2));
                    print_canonical(v, output, indent + 2);
                    if i < vec.len() - 1 {
                        output.push_str(",\n");
                    } else {
                        output.push('\n');
                    }
                }
                output.push_str(&" ".repeat(indent));
                output.push(']');
            }
        }
        JsonValue::String(s) => {
            output.push('"');
            for c in s.chars() {
                match c {
                    '"' => output.push_str("\\\""),
                    '\\' => output.push_str("\\\\"),
                    '\n' => output.push_str("\\n"),
                    '\t' => output.push_str("\\t"),
                    '\r' => output.push_str("\\r"),
                    c if c as u32 <= 0x1F => output.push_str(&format!("\\u{:04x}", c as u32)),
                    _ => output.push(c),
                }
            }
            output.push('"');
        }
        JsonValue::Number(num) => output.push_str(num),
        JsonValue::Bool(b) => output.push_str(&format!("{}", b)),
        JsonValue::Null => output.push_str("null"),
        }
}

fn main() {
    let mut input = Vec::new();
    if let Err(_) = io::stdin().read_to_end(&mut input) {
        println!("ERR");
        return;
    }

    if input.is_empty() {
        println!("ERR");
        return;
    }

    // Skip leading whitespace
    let mut pos = 0;
    while let Some(&c) = input.get(pos) {
        if !peek_is_whitespace(c) {
            break;
        }
        pos += 1;
    }

    if pos == input.len() {
        println!("ERR");
        return;
    }

    let (value, new_pos) = parse_value(&input, pos);

    // Check for trailing garbage
    if value.is_none() {
        println!("ERR");
        return;
    }

    let value = value.unwrap();

    // Skip trailing whitespace
    let mut end_pos = new_pos;
    while let Some(&c) = input.get(end_pos) {
        if !peek_is_whitespace(c) {
            println!("ERR");
            return;
        }
        end_pos += 1;
    }

    // Print the canonical form
    let mut output = String::new();
    print_canonical(&value, &mut output, 0);
    output.push('\n');
    print!("{}", output);
}
