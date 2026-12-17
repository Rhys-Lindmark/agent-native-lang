use std::io::{self, Read};

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        return;
    }

    // Split into lines, preserving empty lines.
    // We need to handle the first line as width, and the rest as text.
    
    // Find the first newline to separate the width line from the rest.
    let (width_str, rest) = match input.find('\n') {
        Some(pos) => (&input[..pos], &input[pos + 1..]),
        None => {
            // No newline at all: the entire input is the first line.
            // Validate the width.
            let w = parse_width(&input);
            match w {
                Ok(_) => {
                    // Valid width but no text after -> no words -> print nothing.
                    return;
                }
                Err(_) => {
                    println!("ERR");
                    return;
                }
            }
        }
    };

    let width = match parse_width(width_str) {
        Ok(w) => w,
        Err(_) => {
            println!("ERR");
            return;
        }
    };

    // Now process `rest` which contains the text to wrap.
    // We need to identify paragraphs separated by lines with no words.
    // A word is a maximal run of characters other than space and newline.
    // So a line has no words if it consists only of spaces (and possibly is empty).
    
    // Let's split `rest` into lines. Note that `rest` might be empty.
    let lines: Vec<&str> = rest.split('\n').collect();
    
    // We'll collect paragraphs. Each paragraph is a vector of words.
    let mut paragraphs: Vec<Vec<String>> = Vec::new();
    let mut current_paragraph_words: Vec<String> = Vec::new();

    for line in lines {
        // Extract words from this line.
        let words_in_line: Vec<String> = extract_words(line);
        
        if words_in_line.is_empty() {
            // This line has no words. It acts as a separator.
            // If we have accumulated words, push the current paragraph.
            if !current_paragraph_words.is_empty() {
                paragraphs.push(current_paragraph_words.clone());
                current_paragraph_words.clear();
            }
            // Otherwise, just skip (multiple blank lines between paragraphs are collapsed to one separation,
            // but since we're collecting paragraphs, consecutive separators just don't add anything new).
        } else {
            // Add these words to the current paragraph.
            current_paragraph_words.extend(words_in_line);
        }
    }
    
    // Don't forget the last paragraph if any.
    if !current_paragraph_words.is_empty() {
        paragraphs.push(current_paragraph_words);
    }

    // Now wrap each paragraph and output.
    let mut output_lines: Vec<String> = Vec::new();
    
    for (i, para_words) in paragraphs.iter().enumerate() {
        if i > 0 {
            // Add an empty line between consecutive paragraphs.
            output_lines.push(String::new());
        }
        
        let wrapped = wrap_paragraph(para_words, width);
        output_lines.extend(wrapped);
    }

    // Print all lines with trailing newline.
    for line in output_lines {
        println!("{}", line);
    }
}

fn parse_width(s: &str) -> Result<usize, ()> {
    // Must be a decimal integer from 1 to 200 with no sign and no leading zero.
    // s should not contain whitespace or other chars.
    if s.is_empty() {
        return Err(());
    }
    
    // Check for non-digit characters.
    for c in s.chars() {
        if !c.is_ascii_digit() {
            return Err(());
        }
    }
    
    // No leading zero unless the number itself is "0", but range is 1-200, so "0" is invalid anyway.
    // Also "01" etc. are invalid due to leading zero rule.
    if s.len() > 1 && s.starts_with('0') {
        return Err(());
    }
    
    let n: usize = s.parse().map_err(|_| ())?;
    
    if n < 1 || n > 200 {
        return Err(());
    }
    
    Ok(n)
}

fn extract_words(line: &str) -> Vec<String> {
    let mut words = Vec::new();
    let mut current_word = String::new();
    
    for c in line.chars() {
        // A word is a maximal run of characters other than space and newline.
        // In the context of a single line extracted by splitting on '\n', 
        // the only relevant delimiter here is ' '.
        // Other whitespace like tabs are part of words.
        if c == ' ' {
            if !current_word.is_empty() {
                words.push(current_word.clone());
                current_word.clear();
            }
        } else {
            current_word.push(c);
        }
    }
    
    if !current_word.is_empty() {
        words.push(current_word);
    }
    
    words
}

fn wrap_paragraph(words: &[String], width: usize) -> Vec<String> {
    let mut result: Vec<String> = Vec::new();
    let mut current_line = String::new();
    
    for word in words {
        let word_len = word.chars().count();
        
        if current_line.is_empty() {
            // Start a new line with this word.
            if word_len <= width {
                current_line = word.clone();
            } else {
                // Word longer than width. Cut into pieces of exactly width.
                // The remainder begins the next line (which becomes current_line),
                // and full-width pieces go directly to result.
                let chars: Vec<char> = word.chars().collect();
                let mut start = 0;
                while start < chars.len() {
                    let end = std::cmp::min(start + width, chars.len());
                    let piece: String = chars[start..end].iter().collect();
                    
                    if end - start == width {
                        // Full piece goes on its own line.
                        result.push(piece);
                        start = end;
                    } else {
                        // Remainder piece. It begins the current line.
                        current_line = piece;
                        start = end;
                    }
                }
            }
        } else {
            // Current line is not empty.
            let current_len = current_line.chars().count();
            
            // Try to add " " + word
            let needed = current_len + 1 + word_len;
            
            if needed <= width {
                current_line.push(' ');
                current_line.push_str(word);
            } else {
                // Doesn't fit. Finish current line.
                result.push(current_line.clone());
                current_line.clear();
                
                // Now place the word on a new line.
                if word_len <= width {
                    current_line = word.clone();
                } else {
                    // Long word handling
                    let chars: Vec<char> = word.chars().collect();
                    let mut start = 0;
                    while start < chars.len() {
                        let end = std::cmp::min(start + width, chars.len());
                        let piece: String = chars[start..end].iter().collect();
                        
                        if end - start == width {
                            // Full piece goes on its own line.
                            result.push(piece);
                            start = end;
                        } else {
                            // Remainder piece. It begins the current line.
                            current_line = piece;
                            start = end;
                        }
                    }
                }
            }
        }
    }
    
    // Push the last line if non-empty.
    if !current_line.is_empty() {
        result.push(current_line);
    }
    
    result
}
