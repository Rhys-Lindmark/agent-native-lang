#![allow(unused_imports)]
use std::io::{self, Read, Write};
use std::process;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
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

#[derive(Debug)]
enum ExprError {
    Parse,
    Div0,
}

fn tokenize(input: &str) -> Result<Vec<Token>, ExprError> {
    let mut tokens = Vec::new();
    let mut chars = input.chars().peekable();

    while let Some(&c) = chars.peek() {
        match c {
            ' ' | '\t' | '\n' | '\r' => {
                chars.next();
            }
            '+' => {
                tokens.push(Token::Plus);
                chars.next();
            }
            '-' => {
                tokens.push(Token::Minus);
                chars.next();
            }
            '*' => {
                tokens.push(Token::Star);
                chars.next();
            }
            '/' => {
                tokens.push(Token::Slash);
                chars.next();
            }
            '%' => {
                tokens.push(Token::Percent);
                chars.next();
            }
            '(' => {
                tokens.push(Token::LParen);
                chars.next();
            }
            ')' => {
                tokens.push(Token::RParen);
                chars.next();
            }
            '0'..='9' => {
                let mut num = 0i64;
                while let Some(&ch) = chars.peek() {
                    if !ch.is_ascii_digit() {
                        break;
                    }
                    num = num * 10 + (ch as i64 - '0' as i64);
                    chars.next();
                }
                tokens.push(Token::Number(num));
            }
            _ => {
                return Err(ExprError::Parse);
            }
        }
    }

    Ok(tokens)
}

struct Parser {
    tokens: Vec<Token>,
    pos: usize,
}

impl Parser {
    fn new(tokens: Vec<Token>) -> Self {
        Parser { tokens, pos: 0 }
    }

    fn peek(&self) -> Option<Token> {
        self.tokens.get(self.pos).copied()
    }

    fn next(&mut self) -> Option<Token> {
        let token = self.peek();
        self.pos += 1;
        token
    }

    fn expect(&mut self, expected: Token) -> Result<(), ExprError> {
        match self.next() {
            Some(token) if token == expected => Ok(()),
            _ => Err(ExprError::Parse),
        }
    }

    fn parse_expr(&mut self) -> Result<i64, ExprError> {
        let mut left = self.parse_term()?;
        loop {
            match self.peek() {
                Some(Token::Plus) => {
                    self.next();
                    let right = self.parse_term()?;
                    left = left.checked_add(right).ok_or(ExprError::Parse)?;
                }
                Some(Token::Minus) => {
                    self.next();
                    let right = self.parse_term()?;
                    left = left.checked_sub(right).ok_or(ExprError::Parse)?;
                }
                _ => break,
            }
        }
        Ok(left)
    }

    fn parse_term(&mut self) -> Result<i64, ExprError> {
        let mut left = self.parse_unary()?;
        loop {
            match self.peek() {
                Some(Token::Star) => {
                    self.next();
                    let right = self.parse_unary()?;
                    left = left.checked_mul(right).ok_or(ExprError::Parse)?;
                }
                Some(Token::Slash) => {
                    self.next();
                    let right = self.parse_unary()?;
                    if right == 0 {
                        return Err(ExprError::Div0);
                    }
                    left = if left >= 0 && right > 0 {
                        left / right
                    } else if left < 0 && right < 0 {
                        (-left) / (-right)
                    } else if left >= 0 && right < 0 {
                        -(left / (-right))
                    } else {
                        -((-left) / right)
                    };
                }
                Some(Token::Percent) => {
                    self.next();
                    let right = self.parse_unary()?;
                    if right == 0 {
                        return Err(ExprError::Div0);
                    }
                    left %= right;
                }
                _ => break,
            }
        }
        Ok(left)
    }

    fn parse_unary(&mut self) -> Result<i64, ExprError> {
        match self.peek() {
            Some(Token::Minus) => {
                self.next();
                let val = self.parse_unary()?;
                val.checked_neg().ok_or(ExprError::Parse)
            }
            _ => self.parse_atom(),
        }
    }

    fn parse_atom(&mut self) -> Result<i64, ExprError> {
        match self.next() {
            Some(Token::Number(n)) => Ok(n),
            Some(Token::LParen) => {
                let val = self.parse_expr()?;
                self.expect(Token::RParen)?;
                Ok(val)
            }
            _ => Err(ExprError::Parse),
        }
    }
}

fn eval_expr(input: &str) -> Result<i64, ExprError> {
    let tokens = tokenize(input)?;
    let mut parser = Parser::new(tokens);
    parser.parse_expr()
}

fn main() {
    let stdin = io::stdin();
    let mut stdout = io::stdout();
    let mut input = String::new();

    loop {
        input.clear();
        match stdin.read_line(&mut input) {
            Ok(0) => break, // EOF
            Ok(_) => {
                let trimmed = input.trim();
                if trimmed.is_empty() {
                    continue;
                }
                match eval_expr(trimmed) {
                    Ok(val) => {
                        writeln!(stdout, "{}", val).unwrap();
                    }
                    Err(ExprError::Parse) => {
                        writeln!(stdout, "ERR parse").unwrap();
                    }
                    Err(ExprError::Div0) => {
                        writeln!(stdout, "ERR div0").unwrap();
                    }
                }
            }
            Err(_) => break,
        }
    }
    stdout.flush().unwrap();
    process::exit(0);
}
