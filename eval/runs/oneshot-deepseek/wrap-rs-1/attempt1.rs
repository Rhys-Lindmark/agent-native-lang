use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        print!("ERR");
        return;
    }

    // Split into first line and the rest
    let (first_line, rest) = match input.find('\n') {
        Some(pos) => (&input[..pos], &input[pos + 1..]),
        None => (input.as_str(), ""),
    };

    // Validate width
    let w_trimmed = first_line.trim_end_matches('\r');
    let width: usize = match parse_width(w_trimmed) {
        Some(w) => w,
        None => {
            print!("ERR");
            return;
        }
    };

    // Parse paragraphs from rest
    let mut paragraphs: Vec<Vec<String>> = Vec::new();
    let mut current: Vec<String> = Vec::new();

    for line in rest.split('\n') {
        let line = line.trim_end_matches('\r');
        let words: Vec<String> = line
            .split(|c| c == ' ' || c == '\t' || c == '\r' || c == '\n')
            .filter(|s| !s.is_empty())
            .map(|s| s.to_string())
            .collect();
        if words.is_empty() {
            if !current.is_empty() {
                paragraphs.push(std::mem::take(&mut current));
            }
        } else {
            current.extend(words);
        }
    }
    if !current.is_empty() {
        paragraphs.push(current);
    }

    if paragraphs.is_empty() {
        return;
    }

    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    for (pi, words) in paragraphs.iter().enumerate() {
        if pi > 0 {
            let _ = out.write_all(b"\n");
        }
        let lines = wrap_paragraph(words, width);
        for line in lines {
            let _ = out.write_all(line.as_bytes());
            let _ = out.write_all(b"\n");
        }
    }
}

fn parse_width(s: &str) -> Option<usize> {
    if s.is_empty() {
        return None;
    }
    let bytes = s.as_bytes();
    if bytes[0] == b'0' {
        return None;
    }
    for &b in bytes {
        if !(b'0'..=b'9').contains(&b) {
            return None;
        }
    }
    let mut val: usize = 0;
    for &b in bytes {
        val = val.checked_mul(10)?;
        val = val.checked_add((b - b'0') as usize)?;
    }
    if !(1..=200).contains(&val) {
        return None;
    }
    Some(val)
}

fn wrap_paragraph(words: &[String], width: usize) -> Vec<String> {
    let mut result: Vec<String> = Vec::new();
    let mut current: String = String::new();
    let mut current_len: usize = 0;

    for word in words {
        let wlen = word.chars().count();
        if wlen > width {
            // Long word: finish current line first
            if !current.is_empty() {
                result.push(std::mem::take(&mut current));
                current_len = 0;
            }
            // Cut into pieces of exactly width, remainder begins next line
            let chars: Vec<char> = word.chars().collect();
            let mut idx = 0;
            while chars.len() - idx > width {
                let piece: String = chars[idx..idx + width].iter().collect();
                result.push(piece);
                idx += width;
            }
            let rem: String = chars[idx..].iter().collect();
            // remainder is shorter than width (or empty? no—since >width loop stops when <= width, remainder nonempty unless exact multiple)
            // Actually if exact multiple, remainder is empty; handle:
            if rem.is_empty() {
                current.clear();
                current_len = 0;
            } else {
                current_len = rem.chars().count();
                current = rem;
            }
        } else {
            if current.is_empty() {
                current = word.clone();
                current_len = wlen;
            } else if current_len + 1 + wlen <= width {
                current.push(' ');
                current.push_str(word);
                current_len += 1 + wlen;
            } else {
                result.push(std::mem::take(&mut current));
                current = word.clone();
                current_len = wlen;
            }
        }
    }
    if !current.is_empty() {
        result.push(current);
    }
    result
}
