use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        print!("ERR");
        return;
    }

    // Split off the first line.
    let (first_line, rest) = match input.find('\n') {
        Some(pos) => (&input[..pos], &input[pos + 1..]),
        None => (input.as_str(), ""),
    };

    // Validate the width line: no trailing '\r' allowed? The spec says
    // "decimal integer from 1 to 200 with no sign and no leading zero".
    // We treat the first line exactly (strip a trailing '\r' would be lenient;
    // spec doesn't mention CR, so require exact digits).
    let w: usize = match parse_width(first_line) {
        Some(w) => w,
        None => {
            print!("ERR");
            return;
        }
    };

    // Parse paragraphs: runs of lines containing at least one word,
    // separated by one or more lines with no words.
    let mut paragraphs: Vec<Vec<String>> = Vec::new();
    let mut current: Vec<String> = Vec::new();

    for line in rest.split('\n') {
        let mut words_in_line = 0usize;
        for word in line.split(|c| c == ' ' || c == '\n') {
            if !word.is_empty() {
                if words_in_line == 0 {
                    // first word of this line
                }
                words_in_line += 1;
                current.push(word.to_string());
            }
        }
        if words_in_line == 0 {
            if !current.is_empty() {
                paragraphs.push(std::mem::take(&mut current));
            }
        }
    }
    if !current.is_empty() {
        paragraphs.push(current);
    }

    if paragraphs.is_empty() {
        // Print nothing.
        return;
    }

    let mut out = String::new();
    for (pi, para) in paragraphs.iter().enumerate() {
        if pi > 0 {
            out.push('\n');
        }
        wrap_paragraph(para, w, &mut out);
    }

    let stdout = io::stdout();
    let mut handle = stdout.lock();
    let _ = handle.write_all(out.as_bytes());
}

fn parse_width(s: &str) -> Option<usize> {
    if s.is_empty() {
        return None;
    }
    let bytes = s.as_bytes();
    if bytes[0] == b'0' {
        return None; // no leading zero (also excludes "0")
    }
    for &b in bytes {
        if !b.is_ascii_digit() {
            return None;
        }
    }
    let val: usize = s.parse().ok()?;
    if (1..=200).contains(&val) {
        Some(val)
    } else {
        None
    }
}

fn wrap_paragraph(words: &[String], w: usize, out: &mut String) {
    // Current line buffer, possibly empty.
    let mut line = String::new();
    // Length of `line` in characters (not bytes).
    let mut line_len = 0usize;

    for word in words {
        let word_chars: Vec<char> = word.chars().collect();
        let wlen = word_chars.len();

        if wlen > w {
            // Long word: if current line non-empty, flush it first.
            if line_len > 0 {
                out.push_str(&line);
                out.push('\n');
                line.clear();
                line_len = 0;
            }
            // Cut into pieces of exactly W chars, each on its own line;
            // remainder begins the next line.
            let mut idx = 0;
            while wlen - idx > w {
                let piece: String = word_chars[idx..idx + w].iter().collect();
                out.push_str(&piece);
                out.push('\n');
                idx += w;
            }
            // Remainder (possibly empty if exact multiple).
            let rem: String = word_chars[idx..].iter().collect();
            line = rem;
            line_len = line.chars().count();
        } else {
            // Normal word: fits on current line if empty, or with a space.
            if line_len == 0 {
                line = word.clone();
                line_len = wlen;
            } else if line_len + 1 + wlen <= w {
                line.push(' ');
                line.push_str(word);
                line_len += 1 + wlen;
            } else {
                out.push_str(&line);
                out.push('\n');
                line = word.clone();
                line_len = wlen;
            }
        }
    }

    if line_len > 0 {
        out.push_str(&line);
        out.push('\n');
    }
}
