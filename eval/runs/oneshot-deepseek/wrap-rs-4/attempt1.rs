use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let mut lines = input.split('\n');
    let first_line = match lines.next() {
        Some(l) => l,
        None => {
            print!("ERR");
            return;
        }
    };
    let first_line = first_line.strip_suffix('\r').unwrap_or(first_line);

    let width: usize = match parse_width(first_line) {
        Some(w) => w,
        None => {
            print!("ERR");
            return;
        }
    };

    let rest: Vec<&str> = lines
        .map(|l| l.strip_suffix('\r').unwrap_or(l))
        .collect();

    // Build paragraphs: groups of lines that contain at least one word.
    let mut paragraphs: Vec<Vec<String>> = Vec::new();
    let mut current: Vec<String> = Vec::new();
    for line in &rest {
        let words: Vec<String> = line
            .split(|c| c == ' ' || c == '\n')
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

    let mut out = String::new();
    let mut first_para = true;
    for para in &paragraphs {
        if !first_para {
            out.push('\n');
        }
        first_para = false;
        wrap_paragraph(para, width, &mut out);
    }

    let stdout = io::stdout();
    let mut handle = stdout.lock();
    handle.write_all(out.as_bytes()).unwrap();
}

fn parse_width(s: &str) -> Option<usize> {
    if s.is_empty() {
        return None;
    }
    let bytes = s.as_bytes();
    if bytes[0] == b'0' {
        // leading zero or just "0" -> invalid (width must be 1..=200)
        // "0" itself is invalid since range is 1..=200
        return None;
    }
    if !bytes.iter().all(|c| c.is_ascii_digit()) {
        return None;
    }
    let w: usize = s.parse().ok()?;
    if w < 1 || w > 200 {
        return None;
    }
    Some(w)
}

fn wrap_paragraph(words: &[String], width: usize, out: &mut String) {
    // current line buffer (without trailing newline), and its length in characters
    let mut line = String::new();
    let mut line_len: usize = 0;

    let flush = |line: &mut String, line_len: &mut usize, out: &mut String| {
        out.push_str(line);
        out.push('\n');
        line.clear();
        *line_len = 0;
    };

    for word in words {
        let wlen = word.chars().count();
        if wlen > width {
            // If current line not empty, flush it first.
            if line_len > 0 {
                flush(&mut line, &mut line_len, out);
            }
            // Cut word into pieces of exactly `width` chars, remainder shorter.
            let chars: Vec<char> = word.chars().collect();
            let mut i = 0;
            while i < chars.len() {
                let end = (i + width).min(chars.len());
                let piece: String = chars[i..end].iter().collect();
                if end - i == width {
                    // full-width piece, print on its own line
                    out.push_str(&piece);
                    out.push('\n');
                } else {
                    // remainder, begins next line
                    line_len = end - i;
                    line = piece;
                }
                i = end;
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
                flush(&mut line, &mut line_len, out);
                line.push_str(word);
                line_len = wlen;
            }
        }
    }
    if line_len > 0 {
        flush(&mut line, &mut line_len, out);
    }
}
