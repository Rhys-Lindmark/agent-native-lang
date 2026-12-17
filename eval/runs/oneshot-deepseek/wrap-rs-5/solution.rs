use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Split off first line as width
    let mut lines = input.splitn(2, '\n');
    let first = lines.next().unwrap_or("");
    let rest = lines.next().unwrap_or("");

    // Validate width
    let width: usize = {
        if first.is_empty() || first.len() > 3 {
            print_err();
            return;
        }
        for c in first.chars() {
            if !c.is_ascii_digit() {
                print_err();
                return;
            }
        }
        if first.starts_with('0') {
            print_err();
            return;
        }
        let w: usize = first.parse().unwrap();
        if w < 1 || w > 200 {
            print_err();
            return;
        }
        w
    };

    // Process rest into paragraphs
    let mut paragraphs: Vec<Vec<String>> = Vec::new();
    let mut current: Vec<String> = Vec::new();

    for line in rest.split('\n') {
        let words: Vec<String> = line
            .split(|c: char| c == ' ' || c == '\t' || c == '\r')
            .filter(|s| !s.is_empty())
            .map(|s| s.to_string())
            .collect();
        if words.is_empty() {
            if !current.is_empty() {
                paragraphs.push(current);
                current = Vec::new();
            }
        } else {
            current.extend(words);
        }
    }
    if !current.is_empty() {
        paragraphs.push(current);
    }

    let stdout = io::stdout();
    let mut out = stdout.lock();
    let mut buf = String::new();

    for (pi, para) in paragraphs.iter().enumerate() {
        if pi > 0 {
            buf.push('\n');
        }
        let mut lines_out: Vec<String> = Vec::new();
        let mut cur = String::new();

        for word in para {
            if word.chars().count() > width {
                // Flush current line if not empty
                if !cur.is_empty() {
                    lines_out.push(cur.clone());
                    cur.clear();
                }
                // Cut word into pieces of exactly W characters
                let chars: Vec<char> = word.chars().collect();
                let mut idx = 0;
                while idx + width < chars.len() {
                    lines_out.push(chars[idx..idx + width].iter().collect());
                    idx += width;
                }
                // Remainder begins next line
                cur = chars[idx..].iter().collect();
            } else {
                let wlen = word.chars().count();
                let clen = cur.chars().count();
                if cur.is_empty() {
                    cur = word.clone();
                } else if clen + 1 + wlen <= width {
                    cur.push(' ');
                    cur.push_str(word);
                } else {
                    lines_out.push(cur.clone());
                    cur = word.clone();
                }
            }
        }
        if !cur.is_empty() {
            lines_out.push(cur);
        }

        for l in lines_out {
            buf.push_str(&l);
            buf.push('\n');
        }
    }

    out.write_all(buf.as_bytes()).unwrap();
}

fn print_err() {
    let stdout = io::stdout();
    let mut out = stdout.lock();
    out.write_all(b"ERR\n").unwrap();
}
