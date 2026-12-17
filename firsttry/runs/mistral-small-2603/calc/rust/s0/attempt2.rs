use std::io::{self, BufRead};

#[derive(Debug, PartialEq)]
enum Token {
    Number(i64),
    Plus,
    Minus,
    Star,
    Slash,
    Percent,
    LParen,
    RParen,
}

fn tokenize(s: &str) -> Result<Vec<Token>, ()> {
    let mut tokens = Vec::new();
    let mut chars = s.chars().peekable();
    while let Some(&c) = chars.peek() {
        match c {
            ' ' => { chars.next(); },
            '+' => { tokens.push(Token::Plus); chars.next(); },
            '-' => { tokens.push(Token::Minus); chars.next(); },
            '*' => { tokens.push(Token::Star); chars.next(); },
            '/' => { tokens.push(Token::Slash); chars.next(); },
            '%' => { tokens.push(Token::Percent); chars.next(); },
            '(' => { tokens.push(Token::LParen); chars.next(); },
            ')' => { tokens.push(Token::RParen); chars.next(); },
            '0'..='9' => {
                let mut num = 0i64;
                while let Some('0'..='9') = chars.peek() {
                    num = num * 10 + chars.next().unwrap().to_digit(10).unwrap() as i64;
                }
                tokens.push(Token::Number(num));
            },
            _ => return Err(()),
        }
    }
    Ok(tokens)
}

fn parse_expr(tokens: &[Token]) -> Result<(i64, usize), ()> {
    let (mut val, mut pos) = parse_term(&tokens[pos..])?;
    while pos < tokens.len() {
        match tokens[pos] {
            Token::Plus => {
                let (rhs, new_pos) = parse_term(&tokens[pos+1..])?;
                val += rhs;
                pos = pos + 1 + new_pos;
            },
            Token::Minus => {
                let (rhs, new_pos) = parse_term(&tokens[pos+1..])?;
                val -= rhs;
                pos = pos + 1 + new_pos;
            },
            _ => break,
        }
    }
    Ok((val, pos))
}

fn parse_term(tokens: &[Token]) -> Result<(i64, usize), ()> {
    let (mut val, mut pos) = parse_unary(&tokens[pos..])?;
    while pos < tokens.len() {
        match tokens[pos] {
            Token::Star => {
                let (rhs, new_pos) = parse_unary(&tokens[pos+1..])?;
                val = val.checked_mul(rhs).ok_or(())?;
                pos = pos + 1 + new_pos;
            },
            Token::Slash => {
                let (rhs, new_pos) = parse_unary(&tokens[pos+1..])?;
                if rhs == 0 { return Err(()); }
                val = val / rhs;
                pos = pos + 1 + new_pos;
            },
            Token::Percent => {
                let (rhs, new_pos) = parse_unary(&tokens[pos+1..])?;
                if rhs == 0 { return Err(()); }
                val = val % rhs;
                pos = pos + 1 + new_pos;
            },
            _ => break,
        }
    }
    Ok((val, pos))
}

fn parse_unary(tokens: &[Token]) -> Result<(i64, usize), ()> {
    if let Some(Token::Minus) = tokens.get(0) {
        let (val, pos) = parse_unary(&tokens[1..])?;
        Ok((-val, 1 + pos))
    } else {
        parse_atom(tokens)
    }
}

fn parse_atom(tokens: &[Token]) -> Result<(i64, usize), ()> {
    match tokens.get(0) {
        Some(Token::Number(n)) => Ok((*n, 1)),
        Some(Token::LParen) => {
            let (val, pos) = parse_expr(&tokens[1..])?;
            if pos >= tokens.len() || tokens[pos] != Token::RParen {
                return Err(());
            }
            Ok((val, pos + 1))
        },
        _ => Err(()),
    }
}

fn eval_expr(s: &str) -> Result<i64, &'static str> {
    let tokens = match tokenize(s) {
        Ok(t) => t,
        Err(()) => return Err("ERR parse"),
    };
    if tokens.is_empty() {
        return Err("ERR parse");
    }
    let (val, pos) = match parse_expr(&tokens) {
        Ok(v) => v,
        Err(()) => return Err("ERR parse"),
    };
    if pos != tokens.len() {
        return Err("ERR parse");
    }
    Ok(val)
}

fn main() {
    let stdin = io::stdin();
    for line in stdin.lock().lines() {
        let line = line.expect("");
        if line.trim().is_empty() {
            continue;
        }
        match eval_expr(&line) {
            Ok(v) => println!("{}", v),
            Err(e) => println!("{}", e),
        }
    }
}
