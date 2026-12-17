use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).ok();

    let mut out = String::new();

    // Parse width from the first line.
    let (first_line, rest) = match input.find('\n') {
        Some(pos) => (&input[..pos], &input[pos + 1..]),
        None => (input.as_str(), ""),
    };

    // Validate: decimal integer 1..=200, no sign, no leading zero.
    let width: usize = match parse_width(first_line) {
        Some(w) => w,
        None => {
            print!("ERR");
            return;
        }
    };

    // Split text into paragraphs. A paragraph is a maximal run of lines that
    // contain at least one word. Lines with no words separate paragraphs.
    let mut paragraphs: Vec<Vec<&str>> = Vec::new();
    let mut current: Vec<&str> = Vec::new();

    for line in rest.split('\n') {
        // A word is a maximal run of chars other than space and newline.
        // Note: '\r' is neither space nor newline, so it counts as part of a word.
        let has_word = line.chars().any(|c| c != ' ');
        if has_word {
            current.push(line);
        } else {
            if !current.is_empty() {
                paragraphs.push(std::mem::take(&mut current));
            }
        }
    }
    if !current.is_empty() {
        paragraphs.push(current);
    }

    let mut first_para = true;
    for para in &paragraphs {
        if !first_para {
            out.push('\n');
        }
        first_para = false;

        // Collect words of the paragraph in order.
        let mut words: Vec<&str> = Vec::new();
        for line in para {
            for w in line.split(' ') {
                if !w.is_empty() {
                    words.push(w);
                }
            }
        }

        wrap_paragraph(&words, width, &mut out);
    }

    io::stdout().write_all(out.as_bytes()).ok();
}

fn parse_width(s: &str) -> Option<usize> {
    let bytes = s.as_bytes();
    if bytes.is_empty() {
        return None;
    }
    // No sign, no leading zero (except single "0" which is out of range anyway).
    if bytes[0] == b'0' {
        return None;
    }
    let mut val: usize = 0;
    for &b in bytes {
        if !b.is_ascii_digit() {
            return None;
        }
        val = val.checked_mul(10)?.checked_add((b - b'0') as usize)?;
        if val > 200 {
            return None;
        }
    }
    if val < 1 {
        return None;
    }
    Some(val)
}

fn wrap_paragraph(words: &[&str], width: usize, out: &mut String) {
    // Current line: either empty (None) or Some(String) content.
    let mut line: Option<String> = None;

    for &word in words {
        let wlen = word.chars().count();

        if wlen > width {
            // Long word: flush current line first.
            if let Some(l) = line.take() {
                out.push_str(&l);
                out.push('\n');
            }
            // Cut into pieces of exactly `width` chars.
            let chars: Vec<char> = word.chars().collect();
            let mut i = 0;
            while chars.len() - i > width {
                let piece: String = chars[i..i + width].iter().collect();
                out.push_str(&piece);
                out.push('\n');
                i += width;
            }
            // Remainder (shorter than width) begins the next line.
            let rem: String = chars[i..].iter().collect();
            line = Some(rem);
        } else {
            match line {
                None => {
                    line = Some(word.to_string());
                }
                Some(ref mut l) => {
                    let cur_len = l.chars().count();
                    if cur_len + 1 + wlen <= width {
                        l.push(' ');
                        l.push_str(word);
                    } else {
                        out.push_str(l);
                        out.push('\n');
                        line = Some(word.to_string());
                    }
                }
            }
        }
    }

    if let Some(l) = line {
        out.push_str(&l);
        out.push('\n');
    }
}
