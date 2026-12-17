use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Split into lines preserving structure. We need to handle the first line as width.
    // If input is empty, there's no first line, so it's an error? 
    // The problem says "the first line is the width W". If there is no first line, it's invalid.
    // Let's assume if input is empty or has no newline at all (just one line which might be just W), we parse accordingly.
    
    let mut lines: Vec<&str> = Vec::new();
    for line in input.split('\n') {
        // split('\n') on a string ending with \n will produce an empty last element.
        // We should keep track of lines properly.
        lines.push(line);
    }
    
    // Actually, simpler approach: read bytes/chars and manually parse first line?
    // Or just use lines iterator but be careful about trailing newlines.
    // Let's re-read input carefully.
    
    // Re-parse: find the first newline.
    let first_newline_pos = input.find('\n');
    
    let (width_str, rest) = match first_newline_pos {
        Some(pos) => (&input[..pos], &input[pos+1..]),
        None => (&input[..], ""),
    };
    
    // Validate width_str: decimal integer from 1 to 200, no sign, no leading zero.
    // Must be non-empty.
    if width_str.is_empty() {
        println!("ERR");
        return;
    }
    
    // Check characters are digits
    if !width_str.chars().all(|c| c.is_ascii_digit()) {
        println!("ERR");
        return;
    }
    
    // Check no leading zero unless it's "0" (but range is 1-200, so "0" is invalid anyway)
    if width_str.len() > 1 && width_str.starts_with('0') {
        println!("ERR");
        return;
    }
    
    // Parse number
    let w: usize = match width_str.parse::<usize>() {
        Ok(val) => val,
        Err(_) => {
            println!("ERR");
            return;
        }
    };
    
    if w < 1 || w > 200 {
        println!("ERR");
        return;
    }
    
    // Now process 'rest' to extract paragraphs.
    // A paragraph is a run of lines that contain at least one word.
    // Words are maximal runs of chars other than space and newline.
    // Paragraphs separated by one or more lines with no words.
    
    // First, split 'rest' into lines.
    // Note: if 'rest' ends with '\n', splitting gives an extra empty string at end which represents the final newline.
    // We treat each segment between newlines as a line.
    
    let raw_lines: Vec<&str> = if rest.is_empty() {
        vec![]
    } else {
        // Split by \n. This preserves empty lines between consecutive \n\n.
        // But note: if the original text ended with \n, split('\n') yields a trailing "".
        // That trailing "" corresponds to the line after the last \n, which is effectively empty/no content.
        // It doesn't affect paragraph detection since it has no words.
        rest.split('\n').collect()
    };
    
    // Group lines into paragraphs.
    // A line contains at least one word if it has any character that is not space and not newline (newline is already removed by split).
    // So a line has a word if it contains any non-space character.
    
    struct LineInfo<'a> {
        content: &'a str,
        has_word: bool,
    }
    
    let line_infos: Vec<LineInfo> = raw_lines.iter().map(|&l| {
        let has_word = l.chars().any(|c| c != ' ');
        LineInfo { content: l, has_word }
    }).collect();
    
    // Extract paragraphs: sequences of lines where at least one line has a word, bounded by lines with no words.
    // Actually, definition: "A paragraph is a run of lines that contain at least one word".
    // Wait: "paragraphs are separated by one or more lines with no words".
    // This implies a paragraph consists ONLY of lines that have at least one word?
    // Or can a paragraph include blank lines inside it?
    // "run of lines that contain at least one word" -> suggests every line in the paragraph must contain at least one word.
    // And they are contiguous such lines.
    // Separated by lines with NO words.
    
    // So we scan through line_infos.
    // When we hit a line with has_word=true, we start collecting a paragraph until we hit a line with has_word=false.
    
    let mut paragraphs: Vec<Vec<String>> = Vec::new();
    let mut current_para_words: Vec<String> = Vec::new();
    let mut in_paragraph = false;
    
    // To wrap, we need the sequence of words in order.
    // For each line in a paragraph, we extract its words.
    
    fn extract_words(line: &str) -> Vec<String> {
        let mut words = Vec::new();
        let mut current_word = String::new();
        for ch in line.chars() {
            if ch == ' ' {
                if !current_word.is_empty() {
                    words.push(current_word.clone());
                    current_word.clear();
                }
            } else {
                current_word.push(ch);
            }
        }
        if !current_word.is_empty() {
            words.push(current_word);
        }
        words
    }
    
    for info in &line_infos {
        if info.has_word {
            if !in_paragraph {
                in_paragraph = true;
                current_para_words.clear();
            }
            let ws = extract_words(info.content);
            current_para_words.extend(ws);
        } else {
            if in_paragraph {
                paragraphs.push(current_para_words.clone());
                current_para_words.clear();
                in_paragraph = false;
            }
        }
    }
    if in_paragraph {
        paragraphs.push(current_para_words.clone());
    }
    
    // Now wrap each paragraph greedily.
    
    let mut output = String::new();
    let mut first_para_output = true;
    
    for para_words in paragraphs {
        if para_words.is_empty() {
            continue;
        }
        
        if !first_para_output {
            output.push('\n');
        }
        first_para_output = false;
        
        let wrapped_lines = wrap_paragraph(&para_words, w);
        for line in wrapped_lines {
            output.push_str(&line);
            output.push('\n');
        }
    }
    
    print!("{}", output);
}

fn wrap_paragraph(words: &[String], w: usize) -> Vec<String> {
    let mut result: Vec<String> = Vec::new();
    let mut current_line = String::new();
    let mut current_len = 0;
    
    for word in words {
        let word_len = word.chars().count();
        
        if word_len > w {
            // Word longer than W.
            // Flush current line if not empty
            if current_len > 0 {
                result.push(current_line.clone());
                current_line.clear();
                current_len = 0;
            }
            
            // Cut word into pieces of exactly W chars
            let chars: Vec<char> = word.chars().collect();
            let mut i = 0;
            while i < chars.len() {
                let chunk_len = std::cmp::min(w, chars.len() - i);
                let chunk: String = chars[i..i+chunk_len].iter().collect();
                
                if chunk_len == w {
                    result.push(chunk);
                    i += w;
                } else {
                    // Remainder shorter than W begins next line
                    current_line = chunk;
                    current_len = chunk_len;
                    i += chunk_len;
                }
            }
        } else {
            // Normal word
            if current_len == 0 {
                // Empty line
                current_line = word.clone();
                current_len = word_len;
            } else {
                // Check if adding " " + word fits
                if current_len + 1 + word_len <= w {
                    current_line.push(' ');
                    current_line.push_str(word);
                    current_len += 1 + word_len;
                } else {
                    // Start new line
                    result.push(current_line.clone());
                    current_line = word.clone();
                    current_len = word_len;
                }
            }
        }
    }
    
    if current_len > 0 {
        result.push(current_line);
    }
    
    result
}
