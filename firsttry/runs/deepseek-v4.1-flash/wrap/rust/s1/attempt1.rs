use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        let _ = writeln!(io::stdout(), "ERR");
        return;
    }

    let mut chars = input.chars().peekable();

    // Parse first line as width
    let mut first_line = String::new();
    while let Some(&c) = chars.peek() {
        if c == '\n' {
            chars.next();
            break;
        }
        first_line.push(c);
        chars.next();
    }

    let width = match parse_width(&first_line) {
        Some(w) => w,
        None => {
            let _ = writeln!(io::stdout(), "ERR");
            return;
        }
    };

    // Remaining input
    let rest: String = chars.collect();

    // Split into paragraphs
    let mut paragraphs: Vec<Vec<String>> = Vec::new();
    let mut current_words: Vec<String> = Vec::new();

    for line in rest.split('\n') {
        let mut words: Vec<String> = Vec::new();
        let mut cur = String::new();
        for ch in line.chars() {
            if ch == ' ' {
                if !cur.is_empty() {
                    words.push(std::mem::take(&mut cur));
                }
            } else {
                cur.push(ch);
            }
        }
        if !cur.is_empty() {
            words.push(cur);
        }
        if words.is_empty() {
            if !current_words.is_empty() {
                paragraphs.push(std::mem::take(&mut current_words));
            }
        } else {
            current_words.extend(words);
        }
    }
    if !current_words.is_empty() {
        paragraphs.push(current_words);
    }

    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    let mut first_para = true;
    for para in &paragraphs {
        if !first_para {
            let _ = writeln!(out);
        }
        first_para = false;
        wrap_paragraph(para, width, &mut out);
    }
    let _ = out.flush();
}

fn parse_width(s: &str) -> Option<usize> {
    let bytes = s.as_bytes();
    if bytes.is_empty() {
        return None;
    }
    if bytes.len() > 1 && bytes[0] == b'0' {
        return None;
    }
    let mut val: usize = 0;
    for &b in bytes {
        if !b.is_ascii_digit() {
            return None;
        }
        val = val.checked_mul(10)?.checked_add((b - b'0') as usize)?;
    }
    if val < 1 || val > 200 {
        return None;
    }
    Some(val)
}

fn wrap_paragraph<W: Write>(words: &[String], width: usize, out: &mut W) {
    let mut line = String::new();
    let mut line_len = 0usize;
    let mut line_empty = true;

    for word in words {
        let wlen = word.chars().count();
        if wlen > width {
            // Flush current line if non-empty
            if !line_empty {
                let _ = writeln!(out, "{}", line);
                line.clear();
                line_len = 0;
                line_empty = true;
            }
            // Cut word into pieces of exactly width
            let chars: Vec<char> = word.chars().collect();
            let mut idx = 0;
            while chars.len() - idx >= width {
                let piece: String = chars[idx..idx + width].iter().collect();
                let _ = writeln!(out, "{}", piece);
                idx += width;
            }
            // Remainder
            let rem: String = chars[idx..].iter().collect();
            if !rem.is_empty() {
                line = rem;
                line_len = chars.len() - idx;
                line_empty = false;
            }
        } else {
            if line_empty {
                line.push_str(word);
                line_len = wlen;
                line_empty = false;
            } else if line_len + 1 + wlen <= width {
                line.push(' ');
                line.push_str(word);
                line_len += 1 + wlen;
            } else {
                let _ = writeln!(out, "{}", line);
                line.clear();
                line.push_str(word);
                line_len = wlen;
            }
        }
    }
    if !line_empty {
        let _ = writeln!(out, "{}", line);
    }
}
