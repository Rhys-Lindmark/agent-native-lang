use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let stdout = io::stdout();
    let mut out = stdout.lock();

    for line in input.split('\n') {
        let line = line.strip_suffix('\r').unwrap_or(line);
        if line.is_empty() {
            continue;
        }

        let bytes = line.as_bytes();
        let mut stack: Vec<(u8, usize)> = Vec::new();
        let mut max_depth: usize = 0;
        let mut err_col: Option<usize> = None;

        for (i, &ch) in bytes.iter().enumerate() {
            let opener = match ch {
                b'(' => Some(b')'),
                b'[' => Some(b']'),
                b'{' => Some(b'}'),
                b'<' => Some(b'>'),
                _ => None,
            };

            if let Some(closer) = opener {
                stack.push((closer, i + 1));
                if stack.len() > max_depth {
                    max_depth = stack.len();
                }
            } else if matches!(ch, b')' | b']' | b'}' | b'>') {
                match stack.pop() {
                    Some((expected, _)) if expected == ch => {}
                    _ => {
                        err_col = Some(i + 1);
                        break;
                    }
                }
            }
        }

        if err_col.is_none() {
            if let Some(&(_, col)) = stack.last() {
                err_col = Some(col);
            }
        }

        match err_col {
            Some(c) => {
                let _ = writeln!(out, "ERR {}", c);
            }
            None => {
                let _ = writeln!(out, "OK {}", max_depth);
            }
        }
    }
}
