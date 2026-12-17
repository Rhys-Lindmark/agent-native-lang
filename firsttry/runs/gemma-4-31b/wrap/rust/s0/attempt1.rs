use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines();

    // Read the width W from the first line
    let first_line = match lines.next() {
        Some(Ok(line)) => line,
        _ => return,
    };

    if first_line.is_empty() {
        println!("ERR");
        return;
    }

    // Validate W: decimal integer 1-200, no sign, no leading zero
    if first_line.len() > 3 {
        println!("ERR");
        return;
    }
    for c in first_line.chars() {
        if !c.is_ascii_digit() {
            println!("ERR");
            return;
        }
    }
    if first_line.len() > 1 && first_line.starts_with('0') {
        println!("ERR");
        return;
    }
    let w: usize = match first_line.parse() {
        Ok(val) if val >= 1 && val <= 200 => val,
        _ => {
            println!("ERR");
            return;
        }
    };

    let mut paragraphs = Vec::new();
    let mut current_paragraph = Vec::new();

    // Group input into paragraphs
    for line_result in lines {
        let line = match line_result {
            Ok(l) => l,
            _ => break,
        };

        let words: Vec<&str> = line.split_whitespace().collect();
        if words.is_empty() {
            if !current_paragraph.is_empty() {
                paragraphs.push(current_paragraph);
                current_paragraph = Vec::new();
            }
        } else {
            for word in words {
                current_paragraph.push(word.to_string());
            }
        }
    }
    if !current_paragraph.is_empty() {
        paragraphs.push(current_paragraph);
    }

    // Process and print paragraphs
    for (p_idx, paragraph) in paragraphs.iter().enumerate() {
        if p_idx > 0 {
            println!();
        }

        let mut current_line = String::new();

        for word in paragraph {
            // If word is longer than W, it must be split
            if word.len() > w {
                // If current line is not empty, finish it
                if !current_line.is_empty() {
                    println!("{}", current_line);
                    current_line.clear();
                }

                // Split the long word into chunks of W
                let mut remaining = word.as_str();
                while remaining.len() > w {
                    println!("{}", &remaining[..w]);
                    remaining = &remaining[w..];
                }
                // The remainder starts the next line
                current_line.push_str(remaining);
            } else {
                // Standard greedy wrapping
                if current_line.is_empty() {
                    current_line.push_str(word);
                } else {
                    // Check if word fits with a leading space
                    if current_line.len() + 1 + word.len() <= w {
                        current_line.push(' ');
                        current_line.push_str(word);
                    } else {
                        println!("{}", current_line);
                        current_line.clear();
                        current_line.push_str(word);
                    }
                }
            }
        }
        if !current_line.is_empty() {
            println!("{}", current_line);
        }
    }
}
