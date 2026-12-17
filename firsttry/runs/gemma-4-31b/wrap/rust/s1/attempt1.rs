use std::io::{self, Read};

fn main() {
    let mut input = String::new();
    if let Err(_) = io::stdin().read_to_string(&mut input) {
        return;
    }

    let mut lines = input.lines();
    
    // Read and validate width W
    let first_line = match lines.next() {
        Some(l) => l,
        None => return,
    };

    if first_line.is_empty() {
        println!("ERR");
        return;
    }

    // Validate decimal integer: 1-200, no sign, no leading zero
    if !first_line.chars().all(|c| c.is_ascii_digit()) {
        println!("ERR");
        return;
    }
    if first_line.starts_with('0') && first_line.len() > 1 {
        // Leading zero not allowed, but "0" is handled by the 1-200 range check
        println!("ERR");
        return;
    }
    if first_line.starts_with('0') {
        println!("ERR");
        return;
    }

    let w: usize = match first_line.parse() {
        Ok(n) if n >= 1 && n <= 200 => n,
        _ => {
            println!("ERR");
            return;
        }
    };

    // Process the rest of the text
    let mut paragraphs = Vec::new();
    let mut current_paragraph = Vec::new();
    let mut has_words_overall = false;

    for line in lines {
        let words: Vec<&str> = line.split_whitespace().collect();
        if words.is_empty() {
            if !current_paragraph.is_empty() {
                paragraphs.push(std::mem::take(&mut current_paragraph));
            }
        } else {
            has_words_overall = true;
            current_paragraph.extend(words);
        }
    }
    if !current_paragraph.is_empty() {
        paragraphs.push(current_paragraph);
    }

    if !has_words_overall {
        return;
    }

    for (i, paragraph) in paragraphs.iter().enumerate() {
        let mut current_line_len = 0;
        let mut first_word_in_line = true;

        for &word in paragraph {
            let word_len = word.len();

            if word_len <= w {
                // Word fits or can be placed on a new line
                let space_needed = if first_word_in_line { 0 } else { 1 };
                if current_line_len + space_needed + word_len <= w {
                    if !first_word_in_line {
                        print!(" ");
                    }
                    print!("{}", word);
                    current_line_len += space_needed + word_len;
                    first_word_in_line = false;
                } else {
                    println!();
                    print!("{}", word);
                    current_line_len = word_len;
                    first_word_in_line = false;
                }
            } else {
                // Word is longer than W
                if !first_word_in_line {
                    println!();
                }
                
                let mut start = 0;
                while start < word_len {
                    let end = (start + w).min(word_len);
                    println!("{}", &word[start..end]);
                    start = end;
                }
                
                // The remainder of the word is handled by the loop.
                // If the last slice was exactly W, the next word starts a new line.
                // If the last slice was < W, the next word can follow on the same line.
                let last_slice_len = word_len % w;
                if last_slice_len == 0 {
                    current_line_len = 0;
                    first_word_in_line = true;
                } else {
                    current_line_len = last_slice_len;
                    first_word_in_line = false;
                    // Note: The loop above prints the last slice with a newline.
                    // To allow subsequent words on the same line, we must handle the 
                    // last slice differently. Let's refine the long-word logic.
                }
            }
        }
        // This refined logic for long words is tricky. Let's use a buffer approach.
    }
}
