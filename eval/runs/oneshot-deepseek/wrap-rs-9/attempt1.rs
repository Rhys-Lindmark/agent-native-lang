use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        print!("ERR");
        return;
    }

    // Normalize line endings, then split first line as the width.
    // Find end of first line.
    let bytes = input.as_bytes();
    let mut first_line_end = 0usize;
    while first_line_end < bytes.len() && bytes[first_line_end] != b'\n' {
        first_line_end += 1;
    }
    let first_line = &input[..first_line_end];

    // Validate width: decimal integer 1..=200, no sign, no leading zero.
    let width_opt = parse_width(first_line);
    let w = match width_opt {
        Some(v) => v,
        None => {
            print!("ERR");
            return;
        }
    };

    // The rest of the input begins after the newline if present.
    let rest_start = if first_line_end < bytes.len() { first_line_end + 1 } else { first_line_end };
    let rest = &input[rest_start..];

    // Parse paragraphs: a paragraph is a run of lines containing at least one word.
    // Lines with no words separate paragraphs.
    let mut paragraphs: Vec<Vec<String>> = Vec::new();
    let mut current_words: Vec<String> = Vec::new();

    for line in rest.split('\n') {
        // A word is a maximal run of chars other than space and newline.
        // Note: '\r' is not space/newline per task, so it counts as part of a word.
        let mut words_on_line: Vec<String> = Vec::new();
        let mut cur = String::new();
        for ch in line.chars() {
            if ch == ' ' || ch == '\n' {
                if !cur.is_empty() {
                    words_on_line.push(std::mem::take(&mut cur));
                }
            } else {
                cur.push(ch);
            }
        }
        if !cur.is_empty() {
            words_on_line.push(cur);
        }

        if words_on_line.is_empty() {
            // paragraph separator (or trailing empty lines)
            if !current_words.is_empty() {
                paragraphs.push(std::mem::take(&mut current_words));
            }
        } else {
            current_words.extend(words_on_line);
        }
    }
    if !current_words.is_empty() {
        paragraphs.push(current_words);
    }

    if paragraphs.is_empty() {
        return;
    }

    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    let mut first_para = true;

    for para in &paragraphs {
        if !first_para {
            let _ = out.write_all(b"\n");
        }
        first_para = false;

        let mut line = String::new();
        let mut line_len: usize = 0;

        for word in para {
            let wlen = word.chars().count();

            if wlen <= w {
                if line_len == 0 {
                    line.push_str(word);
                    line_len = wlen;
                } else if line_len + 1 + wlen <= w {
                    line.push(' ');
                    line.push_str(word);
                    line_len += 1 + wlen;
                } else {
                    let _ = out.write_all(line.as_bytes());
                    let _ = out.write_all(b"\n");
                    line.clear();
                    line.push_str(word);
                    line_len = wlen;
                }
            } else {
                // Long word: if current line non-empty, flush it first.
                if line_len > 0 {
                    let _ = out.write_all(line.as_bytes());
                    let _ = out.write_all(b"\n");
                    line.clear();
                    line_len = 0;
                }

                // Cut into pieces of exactly W chars, each on its own line.
                let chars: Vec<char> = word.chars().collect();
                let mut idx = 0usize;
                while chars.len() - idx >= w {
                    let piece: String = chars[idx..idx + w].iter().collect();
                    let _ = out.write_all(piece.as_bytes());
                    let _ = out.write_all(b"\n");
                    idx += w;
                }
                // Remainder (if any) begins the next line.
                if idx < chars.len() {
                    let rem: String = chars[idx..].iter().collect();
                    line = rem;
                    line_len = chars.len() - idx;
                }
            }
        }

        if line_len > 0 {
            let _ = out.write_all(line.as_bytes());
            let _ = out.write_all(b"\n");
        }
    }

    let _ = out.flush();
}

fn parse_width(s: &str) -> Option<usize> {
    let b = s.as_bytes();
    if b.is_empty() {
        return None;
    }
    // no sign, no leading zero
    if b[0] == b'+' || b[0] == b'-' {
        return None;
    }
    if b[0] == b'0' {
        return None;
    }
    let mut val: usize = 0;
    for &c in b {
        if !c.is_ascii_digit() {
            return None;
        }
        val = val.checked_mul(10)?.checked_add((c - b'0') as usize)?;
        if val > 200 {
            return None;
        }
    }
    if val < 1 {
        return None;
    }
    Some(val)
}
