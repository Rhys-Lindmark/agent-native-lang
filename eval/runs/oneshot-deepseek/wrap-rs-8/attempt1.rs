use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Split off first line
    let (first_line, rest) = match input.find('\n') {
        Some(idx) => (&input[..idx], &input[idx + 1..]),
        None => (input.as_str(), ""),
    };

    // Validate width: decimal integer 1..=200, no sign, no leading zero
    let width: usize = match parse_width(first_line) {
        Some(w) => w,
        None => {
            println!("ERR");
            return;
        }
    };

    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    // Parse paragraphs from rest
    let mut paragraphs: Vec<Vec<String>> = Vec::new();
    let mut current_para: Vec<String> = Vec::new();

    for line in rest.split('\n') {
        let words: Vec<String> = line
            .split(|c: char| c == ' ' || c == '\n')
            .filter(|s| !s.is_empty())
            .map(|s| s.to_string())
            .collect();

        if words.is_empty() {
            if !current_para.is_empty() {
                paragraphs.push(std::mem::take(&mut current_para));
            }
        } else {
            current_para.extend(words);
        }
    }
    if !current_para.is_empty() {
        paragraphs.push(current_para);
    }

    let mut first_para = true;
    for para in &paragraphs {
        if !first_para {
            out.write_all(b"\n").unwrap();
        }
        first_para = false;

        let mut line = String::new();
        let mut line_len: usize = 0;

        for word in para {
            let wlen = word.chars().count();
            if wlen > width {
                // Flush current line if non-empty
                if line_len > 0 {
                    out.write_all(line.as_bytes()).unwrap();
                    out.write_all(b"\n").unwrap();
                    line.clear();
                    line_len = 0;
                }
                // Cut word into pieces of exactly W chars
                let chars: Vec<char> = word.chars().collect();
                let mut i = 0;
                while i + width <= chars.len() {
                    let piece: String = chars[i..i + width].iter().collect();
                    out.write_all(piece.as_bytes()).unwrap();
                    out.write_all(b"\n").unwrap();
                    i += width;
                }
                // Remainder begins next line
                if i < chars.len() {
                    let rem: String = chars[i..].iter().collect();
                    line_len = rem.chars().count();
                    line = rem;
                }
            } else {
                if line_len == 0 {
                    line.push_str(word);
                    line_len = wlen;
                } else if line_len + 1 + wlen <= width {
                    line.push(' ');
                    line.push_str(word);
                    line_len += 1 + wlen;
                } else {
                    out.write_all(line.as_bytes()).unwrap();
                    out.write_all(b"\n").unwrap();
                    line.clear();
                    line.push_str(word);
                    line_len = wlen;
                }
            }
        }
        if line_len > 0 {
            out.write_all(line.as_bytes()).unwrap();
            out.write_all(b"\n").unwrap();
        }
    }
}

fn parse_width(s: &str) -> Option<usize> {
    if s.is_empty() {
        return None;
    }
    let bytes = s.as_bytes();
    if bytes[0] == b'0' {
        // "0" is invalid (width must be >= 1); leading zero also invalid
        return None;
    }
    for &b in bytes {
        if !b.is_ascii_digit() {
            return None;
        }
    }
    let w: usize = s.parse().ok()?;
    if w < 1 || w > 200 {
        return None;
    }
    Some(w)
}
