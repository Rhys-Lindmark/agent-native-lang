use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let mut lines = input.split('\n');
    let first = match lines.next() {
        Some(l) => l,
        None => {
            print!("ERR");
            return;
        }
    };

    // Validate width
    let width: usize = {
        let bytes = first.as_bytes();
        if bytes.is_empty() || bytes.len() > 3 {
            // max 200 => 3 digits; but leading zero disallowed, so len<=3 ok
            print!("ERR");
            return;
        }
        if bytes[0] == b'0' {
            print!("ERR");
            return;
        }
        let mut val: usize = 0;
        for &b in bytes {
            if !b.is_ascii_digit() {
                print!("ERR");
                return;
            }
            val = val * 10 + (b - b'0') as usize;
        }
        if val < 1 || val > 200 {
            print!("ERR");
            return;
        }
        val
    };

    // Collect remaining lines (the rest of input)
    let rest: Vec<&str> = lines.collect();

    // Build paragraphs: split by lines with no words
    let mut paragraphs: Vec<Vec<&str>> = Vec::new();
    let mut current: Vec<&str> = Vec::new();

    for line in &rest {
        let has_word = line.chars().any(|c| c != ' ' && c != '\n' && c != '\r');
        // Actually newline isn't in line since split by '\n', but \r might be.
        let has_word = has_word && line.chars().any(|c| c != ' ' && c != '\r');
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

    if paragraphs.is_empty() {
        return;
    }

    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    for (pi, para) in paragraphs.iter().enumerate() {
        if pi > 0 {
            writeln!(out).unwrap();
        }

        // Gather words
        let mut words: Vec<String> = Vec::new();
        for line in para {
            for w in line.split(|c: char| c == ' ' || c == '\n' || c == '\r') {
                if !w.is_empty() {
                    words.push(w.to_string());
                }
            }
        }

        // Greedy wrap
        let mut out_lines: Vec<String> = Vec::new();
        let mut cur_line = String::new();

        for word in words {
            if word.len() <= width {
                if cur_line.is_empty() {
                    cur_line = word;
                } else if cur_line.len() + 1 + word.len() <= width {
                    cur_line.push(' ');
                    cur_line.push_str(&word);
                } else {
                    out_lines.push(std::mem::take(&mut cur_line));
                    cur_line = word;
                }
            } else {
                // Word longer than width
                if !cur_line.is_empty() {
                    out_lines.push(std::mem::take(&mut cur_line));
                }
                let mut remaining: &str = &word;
                while remaining.len() >= width {
                    out_lines.push(remaining[..width].to_string());
                    remaining = &remaining[width..];
                }
                if !remaining.is_empty() {
                    cur_line = remaining.to_string();
                }
            }
        }
        if !cur_line.is_empty() {
            out_lines.push(cur_line);
        }

        for line in out_lines {
            writeln!(out, "{}", line).unwrap();
        }
    }
}
