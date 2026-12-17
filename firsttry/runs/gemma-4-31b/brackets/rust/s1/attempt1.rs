use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let reader = stdin.lock();

    for line_result in reader.lines() {
        let line = match line_result {
            Ok(l) => l,
            Err(_) => break,
        };

        if line.is_empty() {
            continue;
        }

        process_line(&line);
    }
}

fn process_line(line: &str) {
    // Stack stores pairs of (bracket_char, column_index)
    let mut stack: Vec<(char, usize)> = Vec::new();
    let mut max_depth = 0;

    for (idx, c) in line.char_indices().enumerate() {
        let col = idx + 1;

        if is_opener(c) {
            stack.push((c, col));
            let current_depth = stack.len();
            if current_depth > max_depth {
                max_depth = current_depth;
            }
        } else if is_closer(c) {
            match stack.pop() {
                Some((open_char, _)) => {
                    if !matches_pair(open_char, c) {
                        println!("ERR {}", col);
                        return;
                    }
                }
                None => {
                    // Closing bracket with nothing open
                    println!("ERR {}", col);
                    return;
                }
            }
        }
    }

    if let Some((_, col)) = stack.pop() {
        // Scan ended with unclosed brackets, report the last one opened
        println!("ERR {}", col);
    } else {
        println!("OK {}", max_depth);
    }
}

fn is_opener(c: char) -> bool {
    c == '(' || c == '[' || c == '{' || c == '<'
}

fn is_closer(c: char) -> bool {
    c == ')' || c == ']' || c == '}' || c == '>'
}

fn matches_pair(open: char, close: char) -> bool {
    match (open, close) {
        ('(', ')') => true,
        ('[', ']') => true,
        ('{', '}') => true,
        ('<', '>') => true,
        _ => false,
    }
}
