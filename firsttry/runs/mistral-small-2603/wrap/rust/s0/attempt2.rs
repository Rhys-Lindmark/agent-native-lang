use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines().map(|l| l.unwrap());

    // Read width W
    let w_str = match lines.next() {
        Some(s) => s,
        None => return,
    };
    let w: usize = match w_str.parse() {
        Ok(n) if n >= 1 && n <= 200 => n,
        _ => {
            println!("ERR");
            return;
        }
    };

    // Read paragraphs
    let mut paragraphs = Vec::new();
    let mut current_paragraph = Vec::new();
    let mut current_words = Vec::new();

    for line in lines {
        if line.trim().is_empty() {
            if !current_words.is_empty() {
                current_paragraph.push(current_words.clone());
                current_words.clear();
            }
            if !current_paragraph.is_empty() {
                paragraphs.push(current_paragraph.clone());
                current_paragraph.clear();
            }
        } else {
            // Split line into words
            let mut words = Vec::new();
            let mut start = 0;
            let mut in_word = false;

            for (i, c) in line.chars().enumerate() {
                if c != ' ' && c != '\n' {
                    if !in_word {
                        start = i;
                        in_word = true;
                    }
                } else if in_word {
                    words.push(line[start..i].to_string());
                    in_word = false;
                }
            }
            if in_word {
                words.push(line[start..].to_string());
            }

            current_words.extend(words);
        }
    }

    if !current_words.is_empty() {
        current_paragraph.push(current_words);
    }
    if !current_paragraph.is_empty() {
        paragraphs.push(current_paragraph);
    }

    // Process and print paragraphs
    for (i, paragraph) in paragraphs.iter().enumerate() {
        if i > 0 {
            println!();
        }

        let mut current_line = String::new();
        for word in paragraph.iter().flatten() {
            let word_len = word.chars().count();

            if word_len > w {
                // Handle oversized word
                if !current_line.is_empty() {
                    println!("{}", current_line);
                    current_line.clear();
                }

                let chars: Vec<char> = word.chars().collect();
                let mut pos = 0;
                while pos < chars.len() {
                    let end = std::cmp::min(pos + w, chars.len());
                    let chunk: String = chars[pos..end].iter().collect();
                    println!("{}", chunk);
                    pos = end;
                }
            } else {
                let new_line = if current_line.is_empty() {
                    word.to_string()
                } else {
                    format!("{} {}", current_line, word)
                };

                if new_line.chars().count() > w {
                    println!("{}", current_line);
                    current_line = word.to_string();
                } else {
                    current_line = new_line;
                }
            }
        }

        if !current_line.is_empty() {
            println!("{}", current_line);
        }
    }
}
