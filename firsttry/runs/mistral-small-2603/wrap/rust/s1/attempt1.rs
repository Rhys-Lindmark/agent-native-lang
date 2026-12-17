use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).expect("Failed to read stdin");

    let mut lines = input.lines();
    let first_line = match lines.next() {
        Some(line) => line,
        None => {
            println!("ERR");
            return;
        }
    };

    let width = match first_line.parse::<usize>() {
        Ok(w) if w >= 1 && w <= 200 => w,
        _ => {
            println!("ERR");
            return;
        }
    };

    let mut paragraphs = Vec::new();
    let mut current_paragraph = Vec::new();
    let mut in_paragraph = false;

    for line in lines {
        let trimmed = line.trim();
        if trimmed.is_empty() {
            if in_paragraph {
                paragraphs.push(current_paragraph);
                current_paragraph = Vec::new();
                in_paragraph = false;
            }
        } else {
            if !in_paragraph {
                in_paragraph = true;
            }
            current_paragraph.push(trimmed);
        }
    }

    if in_paragraph {
        paragraphs.push(current_paragraph);
    }

    if paragraphs.is_empty() {
        return;
    }

    let mut output = String::new();
    for (i, paragraph) in paragraphs.iter().enumerate() {
        if i > 0 {
            output.push('\n');
        }

        let mut current_line = String::new();
        for &word in paragraph {
            let words = word.split_whitespace().collect::<Vec<_>>();
            for word in words {
                if word.len() > width {
                    // Handle oversized word
                    if !current_line.is_empty() {
                        output.push_str(&current_line);
                        output.push('\n');
                        current_line.clear();
                    }

                    let mut remaining = word;
                    while remaining.len() > width {
                        output.push_str(&remaining[..width]);
                        output.push('\n');
                        remaining = &remaining[width..];
                    }

                    if !remaining.is_empty() {
                        current_line.push_str(remaining);
                    }
                } else {
                    let new_line = if current_line.is_empty() {
                        word.to_string()
                    } else {
                        format!(" {}", word)
                    };

                    if current_line.len() + new_line.len() <= width {
                        current_line.push_str(&new_line);
                    } else {
                        output.push_str(&current_line);
                        output.push('\n');
                        current_line = word.to_string();
                    }
                }
            }
        }

        if !current_line.is_empty() {
            output.push_str(&current_line);
            output.push('\n');
        }
    }

    print!("{}", output);
}
