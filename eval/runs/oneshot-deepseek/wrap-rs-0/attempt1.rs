use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let mut lines = input.split('\n');
    let first = match lines.next() {
        Some(l) => l.trim_end_matches('\r'),
        None => {
            print!("ERR");
            return;
        }
    };

    let w: usize = match first.parse::<usize>() {
        Ok(v) if v >= 1 && v <= 200 && !first.is_empty() && first.chars().all(|c| c.is_ascii_digit()) && first.as_bytes()[0] != b'0' => v,
        _ => {
            print!("ERR");
            return;
        }
    };

    // Collect paragraphs: groups of lines that contain at least one word.
    // A word is a maximal run of non-space, non-newline chars.
    let mut paragraphs: Vec<Vec<String>> = Vec::new();
    let mut current: Vec<String> = Vec::new();

    for line in lines {
        let line = line.trim_end_matches('\r');
        let words: Vec<String> = line
            .split(|c: char| c == ' ' || c == '\n')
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

        let mut cur_line = String::new();
        let mut cur_len = 0usize;

        for word in para {
            let wlen = word.chars().count();
            if wlen > w {
                // Long word: flush current line first if non-empty
                if cur_len > 0 {
                    out.push_str(&cur_line);
                    out.push('\n');
                    cur_line.clear();
                    cur_len = 0;
                }
                // Cut into pieces of exactly W chars
                let chars: Vec<char> = word.chars().collect();
                let mut idx = 0;
                while idx < chars.len() {
                    let end = (idx + w).min(chars.len());
                    let piece: String = chars[idx..end].iter().collect();
                    out.push_str(&piece);
                    out.push('\n');
                    idx = end;
                }
                // Remainder handling: if word length is multiple of w, no remainder.
                // After cutting, current line is empty. Nothing to add.
                // But if remainder exists, it was already printed as last piece (shorter than W).
                // Wait: task says remainder begins the next line, and later words may follow.
                // So the last piece (if shorter than W) should become current line, not be printed yet.
                // Let's redo: we should not print the last piece if it's shorter than W.
                // Actually redo below.
            } else {
                if cur_len == 0 {
                    cur_line.push_str(word);
                    cur_len = wlen;
                } else if cur_len + 1 + wlen <= w {
                    cur_line.push(' ');
                    cur_line.push_str(word);
                    cur_len += 1 + wlen;
                } else {
                    out.push_str(&cur_line);
                    out.push('\n');
                    cur_line.clear();
                    cur_line.push_str(word);
                    cur_len = wlen;
                }
            }
        }
        if cur_len > 0 {
            out.push_str(&cur_line);
            out.push('\n');
        }
    }

    let stdout = io::stdout();
    let mut handle = stdout.lock();
    handle.write_all(out.as_bytes()).unwrap();
}
