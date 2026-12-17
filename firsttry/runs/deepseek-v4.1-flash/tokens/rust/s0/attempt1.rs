use std::io::{self, BufRead, Write};

#[derive(Debug, Clone, PartialEq)]
enum TokKind {
    Id,
    Int,
    Str,
    Op,
}

struct Token {
    kind: TokKind,
    text: String,
}

enum LineResult {
    Tokens(Vec<Token>),
    Err(usize),
}

fn is_alpha(c: u8) -> bool {
    c.is_ascii_alphabetic()
}

fn is_digit(c: u8) -> bool {
    c.is_ascii_digit()
}

fn is_ident_start(c: u8) -> bool {
    is_alpha(c) || c == b'_'
}

fn is_ident_cont(c: u8) -> bool {
    is_alpha(c) || is_digit(c) || c == b'_'
}

fn tokenize(line: &[u8]) -> LineResult {
    let mut tokens = Vec::new();
    let mut i = 0usize;
    let n = line.len();

    while i < n {
        let c = line[i];
        // skip spaces and tabs
        if c == b' ' || c == b'\t' {
            i += 1;
            continue;
        }

        // ID
        if is_ident_start(c) {
            let start = i;
            i += 1;
            while i < n && is_ident_cont(line[i]) {
                i += 1;
            }
            tokens.push(Token {
                kind: TokKind::Id,
                text: String::from_utf8_lossy(&line[start..i]).into_owned(),
            });
            continue;
        }

        // INT
        if is_digit(c) {
            let start = i;
            while i < n && is_digit(line[i]) {
                i += 1;
            }
            if i < n && (is_alpha(line[i]) || line[i] == b'_') {
                return LineResult::Err(start + 1);
            }
            tokens.push(Token {
                kind: TokKind::Int,
                text: String::from_utf8_lossy(&line[start..i]).into_owned(),
            });
            continue;
        }

        // STR
        if c == b'"' {
            let start = i;
            i += 1;
            let mut ok = false;
            while i < n {
                let ch = line[i];
                if ch == b'"' {
                    i += 1;
                    ok = true;
                    break;
                } else if ch == b'\\' {
                    let bs_col = i + 1;
                    i += 1;
                    if i >= n {
                        // backslash at end without following char: error at backslash
                        return LineResult::Err(bs_col);
                    }
                    let esc = line[i];
                    match esc {
                        b'"' | b'\\' | b'n' | b't' => {
                            i += 1;
                        }
                        _ => {
                            return LineResult::Err(bs_col);
                        }
                    }
                } else {
                    i += 1;
                }
            }
            if !ok {
                return LineResult::Err(start + 1);
            }
            tokens.push(Token {
                kind: TokKind::Str,
                text: String::from_utf8_lossy(&line[start..i]).into_owned(),
            });
            continue;
        }

        // OP
        let two = if i + 1 < n {
            Some(&line[i..i + 2])
        } else {
            None
        };
        let mut matched_len = 0usize;
        if let Some(t) = two {
            match t {
                b"==" | b"!=" | b"<=" | b">=" | b"&&" | b"||" => {
                    matched_len = 2;
                }
                _ => {}
            }
        }
        if matched_len == 0 {
            match c {
                b'+' | b'-' | b'*' | b'/' | b'<' | b'>' | b'=' | b'!' | b'(' | b')'
                | b'{' | b'}' | b';' => {
                    matched_len = 1;
                }
                _ => {}
            }
        }
        if matched_len > 0 {
            let start = i;
            i += matched_len;
            tokens.push(Token {
                kind: TokKind::Op,
                text: String::from_utf8_lossy(&line[start..i]).into_owned(),
            });
            continue;
        }

        // any other char is an error
        return LineResult::Err(i + 1);
    }

    LineResult::Tokens(tokens)
}

fn kind_str(k: &TokKind) -> &'static str {
    match k {
        TokKind::Id => "ID",
        TokKind::Int => "INT",
        TokKind::Str => "STR",
        TokKind::Op => "OP",
    }
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    let mut reader = stdin.lock();

    let mut buf = Vec::new();
    loop {
        buf.clear();
        match reader.read_until(b'\n', &mut buf) {
            Ok(0) => break,
            Ok(_) => {
                // strip trailing newline and optional \r
                let mut end = buf.len();
                if end > 0 && buf[end - 1] == b'\n' {
                    end -= 1;
                }
                if end > 0 && buf[end - 1] == b'\r' {
                    end -= 1;
                }
                let line = &buf[..end];

                // skip lines that are empty or only spaces/tabs
                let mut only_ws = true;
                for &b in line {
                    if b != b' ' && b != b'\t' {
                        only_ws = false;
                        break;
                    }
                }
                if only_ws {
                    continue;
                }

                match tokenize(line) {
                    LineResult::Err(col) => {
                        let _ = writeln!(out, "ERR {}", col);
                    }
                    LineResult::Tokens(tokens) => {
                        let mut s = String::new();
                        for (idx, tok) in tokens.iter().enumerate() {
                            if idx > 0 {
                                s.push(' ');
                            }
                            s.push_str(kind_str(&tok.kind));
                            s.push(':');
                            s.push_str(&tok.text);
                        }
                        let _ = writeln!(out, "{}", s);
                    }
                }
            }
            Err(_) => break,
        }
    }
    let _ = out.flush();
}
