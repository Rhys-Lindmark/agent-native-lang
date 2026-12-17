use std::io::{self, Read};

fn main() {
    let mut input = String::new();
    if let Err(_) = io::stdin().read_to_string(&mut input) { return; }
    let mut lines = input.lines();
    let first_line = match lines.next() { Some(l) => l, None => return };
    if first_line.is_empty() || !first_line.chars().all(|c| c.is_ascii_digit()) || (first_line.starts_with('0')) {
        println!("ERR"); return;
    }
    let w: usize = match first_line.parse() {
        Ok(n) if n >= 1 && n <= 200 => n,
        _ => { println!("ERR"); return; }
    };

    let mut paragraphs = Vec::new();
    let mut current_paragraph = Vec::new();
    let mut has_any_word = false;
    for line in lines {
        let words: Vec<&str> = line.split_whitespace().collect();
        if words.is_empty() {
            if !current_paragraph.is_empty() {
                paragraphs.push(std::mem::take(&mut current_paragraph));
            }
        } else {
            has_any_word = true;
            current_paragraph.extend(words);
        }
    }
    if !current_paragraph.is_empty() { paragraphs.push(current_paragraph); }
    if !has_any_word { return; }

    for (i, paragraph) in paragraphs.iter().enumerate() {
        if i > 0 { println!(); }
        let mut line_buf = String::new();
        for &word in paragraph {
            if word.len() <= w {
                let space = if line_buf.is_empty() { "" } else { " " };
                if line_buf.len() + space.len() + word.len() <= w {
                    line_buf.push_str(space);
                    line_buf.push_str(word);
                } else {
                    println!("{}", line_buf);
                    line_buf = word.to_string();
                }
            } else {
                if !line_buf.is_empty() {
                    println!("{}", line_buf);
                    line_buf.clear();
                }
                let mut start = 0;
                while start < word.len() {
                    let end = (start + w).min(word.len());
                    let chunk = &word[start..end];
                    if end < word.len() {
                        println!("{}", chunk);
                    } else {
                        line_buf.push_str(chunk);
                    }
                    start = end;
                }
            }
        }
        if !line_buf.is_empty() { println!("{}", line_buf); }
    }
}
