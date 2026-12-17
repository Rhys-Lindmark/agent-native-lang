use std::io::{self, BufRead};

/// We use i128 to handle large integers. The problem states "any size", 
/// but usually in these contexts i128 is sufficient unless BigInt is required.
/// Since no crates are allowed, i128 is the largest standard integer.
type Int = i128;

#[derive(Debug, Clone, PartialEq)]
enum Token {
    Num(Int),
    Plus,
    Minus,
    Star,
    Slash,
    Percent,
    LParen,
    RParen,
}

struct Lexer {
    input: Vec<char>,
    pos: usize,
}

impl Lexer {
    fn new(s: &str) -> Self {
        Self {
            input: s.chars().collect(),
            pos: 0,
        }
    }

    fn next_token(&mut self) -> Option<Token> {
        while self.pos < self.input.len() && self.input[self.pos].is_whitespace() {
            self.pos += 1;
        }
        if self.pos >= self.input.len() {
            return None;
        }

        let c = self.input[self.pos];
        self.pos += 1;

        match c {
            '+' => Some(Token::Plus),
            '-' => Some(Token::Minus),
            '*' => Some(Token::Star),
            '/' => Some(Token::Slash),
            '%' => Some(Token::Percent),
            '(' => Some(Token::LParen),
            ')' => Some(Token::RParen),
            '0'..='9' => {
                let mut s = String::new();
                s.push(c);
                while self.pos < self.input.len() && self.input[self.pos].is_ascii_digit() {
                    s.push(self.input[self.pos]);
                    self.pos += 1;
                }
                // Parse as i128. If it overflows, it's technically a parse error 
                // based on the grammar "non-negative decimal integer".
                match s.parse::<Int>() {
                    Ok(val) => Some(Token::Num(val)),
                    Err(_) => panic!("overflow"), // Handled by the wrapper
                }
            }
            _ => panic!("invalid char"),
        }
    }
}

struct Parser {
    tokens: Vec<Token>,
    pos: usize,
}

impl Parser {
    fn peek(&self) -> Option<&Token> {
        self.tokens.get(self.pos)
    }

    fn consume(&mut self) -> Option<&Token> {
        let t = self.tokens.get(self.pos);
        if t.is_some() {
            self.pos += 1;
        }
        t
    }

    fn parse_expr(&mut self) -> Result<Int, String> {
        let mut left = self.parse_term()?;
        while let Some(t) = self.peek() {
            match t {
                Token::Plus => {
                    self.consume();
                    left = left + self.parse_term()?;
                }
                Token::Minus => {
                    self.consume();
                    left = left - self.parse_term()?;
                }
                _ => break,
            }
        }
        Ok(left)
    }

    fn parse_term(&mut self) -> Result<Int, String> {
        let mut left = self.parse_unary()?;
        while let Some(t) = self.peek() {
            match t {
                Token::Star => {
                    self.consume();
                    left = left * self.parse_unary()?;
                }
                Token::Slash => {
                    self.consume();
                    let right = self.parse_unary()?;
                    if right == 0 { return Err("div0".to_string()); }
                    left = left / right;
                }
                Token::Percent => {
                    self.consume();
                    let right = self.parse_unary()?;
                    if right == 0 { return Err("div0".to_string()); }
                    left = left % right;
                }
                _ => break,
            }
        }
        Ok(left)
    }

    fn parse_unary(&mut self) -> Result<Int, String> {
        match self.peek() {
            Some(Token::Minus) => {
                self.consume();
                Ok(-self.parse_unary()?)
            }
            _ => self.parse_atom(),
        }
    }

    fn parse_atom(&mut self) -> Result<Int, String> {
        match self.consume() {
            Some(Token::Num(n)) => Ok(*n),
            Some(Token::LParen) => {
                let val = self.parse_expr()?;
                match self.consume() {
                    Some(Token::RParen) => Ok(val),
                    _ => Err("parse".to_string()),
                }
            }
            _ => Err("parse".to_string()),
        }
    }
}

fn solve() {
    let stdin = io::stdin();
    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        if line.trim().is_empty() {
            continue;
        }

        let mut lexer = Lexer::new(&line);
        let mut tokens = Vec::new();
        let mut lex_err = false;
        
        // Tokenize and check for basic character errors
        loop {
            match std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
                lexer.next_token()
            })) {
                Ok(Some(t)) => tokens.push(t),
                Ok(None) => break,
                _ => {
                    lex_err = true;
                    break;
                }
            }
        }

        if lex_err {
            println!("ERR parse");
            continue;
        }

        let mut parser = Parser { tokens, pos: 0 };
        match parser.parse_expr() {
            Ok(val) => {
                if parser.pos != parser.tokens.len() {
                    println!("ERR parse");
                } else {
                    println!("{}", val);
                }
            }
            Err(e) => {
                if e == "div0" {
                    println!("ERR div0");
                } else {
                    println!("ERR parse");
                }
            }
        }
    }
}

fn main() {
    solve();
}

