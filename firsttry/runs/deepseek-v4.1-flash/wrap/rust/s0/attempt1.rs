use std::io::{self, Read};

fn main() {
    let mut data = String::new();
    if io::stdin().read_to_string(&mut data).is_err() {
        println!("ERR");
        return;
    }

    // Parse first line as width
    let mut lines_iter = data.split_inclusive('\n');
    let first_line_raw = match lines_iter.next() {
        Some(s) => s,
        None => {
            println!("ERR");
            return;
        }
    };

    // Strip trailing newline if present
    let first_line = first_line_raw.trim_end_matches('\n').trim_end_matches('\r');

    // Validate width: decimal integer 1..=200, no sign, no leading zero
    let width = match parse_width(first_line) {
        Some(w) => w,
        None => {
            println!("ERR");
            return;
        }
    };

    // Remaining text is everything after the first line
    let rest = &data[first_line_raw.len()..];

    // Split into paragraphs: lines with at least one word
    let mut paragraphs: Vec<Vec<String>> = Vec::new();
    let mut current_words: Vec<String> = Vec::new();

    for line in rest.split('\n') {
        let line = line.trim_end_matches('\r');
        let words: Vec<String> = line
            .split(|c: char| c == ' ' || c == '\n' || c == '\r')
            .filter(|s| !s.is_empty())
            .map(|s| s.to_string())
            .collect();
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

    if paragraphs.is_empty() {
        return;
    }

    let mut out = String::new();
    for (pi, para) in paragraphs.iter().enumerate() {
        if pi > 0 {
            out.push('\n');
        }
        wrap_paragraph(para, width, &mut out);
    }

    print!("{}", out);
}

fn parse_width(s: &str) -> Option<usize> {
    if s.is_empty() {
        return None;
    }
    let bytes = s.as_bytes();
    if bytes[0] == b'0' || bytes[0] == b'+' || bytes[0] == b'-' {
        return None;
    }
    for &b in bytes {
        if !b.is_ascii_digit() {
            return None;
        }
    }
    let val: usize = s.parse().ok()?;
    if val < 1 || val > 200 {
        return None;
    }
    Some(val)
}

fn wrap_paragraph(words: &[String], width: usize, out: &mut String) {
    // Current line buffer (characters, but width counts characters? Task says characters)
    // "A word is a maximal run of characters other than space and newline."
    // Width is in characters. Use chars count.
    let mut line: Vec<char> = Vec::new();
    // Whether line has been "started" (even if it's a partial long word remainder)
    let mut line_has_content = false;

    for word in words {
        let wchars: Vec<char> = word.chars().collect();
        let wlen = wchars.len();

        if wlen > width {
            // Long word: flush current line if non-empty
            if line_has_content {
                out.extend(line.iter());
                out.push('\n');
                line.clear();
                line_has_content = false;
            }
            // Cut into pieces of exactly width
            let mut idx = 0;
            while wlen - idx > width {
                out.extend(&wchars[idx..idx + width]);
                out.push('\n');
                idx += width;
            }
            // Remainder (1..=width chars) begins the next line
            line.extend(&wchars[idx..]);
            line_has_content = true;
        } else {
            // Normal word
            if !line_has_content {
                line.extend(&wchars);
                line_has_content = true;
            } else {
                // Try to add space + word
                if line.len() + 1 + wlen <= width {
                    line.push(' ');
                    line.extend(&wchars);
                } else {
                    out.extend(line.iter());
                    out.push('\n');
                    line.clear();
                    line.extend(&wchars);
                    // line_has_content stays true
                }
            }
        }
    }

    if line_has_content {
        out.extend(line.iter());
        out.push('\n');
    }
}
