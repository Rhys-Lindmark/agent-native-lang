use std::io::{self, BufRead, Write};

#[derive(Clone, Debug)]
enum Expr {
    Lit(i128),
    Neg(Box<Expr>),
    Add(Box<Expr>, Box<Expr>),
    Sub(Box<Expr>, Box<Expr>),
    Mul(Box<Expr>, Box<Expr>),
    Div(Box<Expr>, Box<Expr>),
    Mod(Box<Expr>, Box<Expr>),
}

fn tokenize(s: &str) -> Vec<String> {
    let mut tokens = Vec::new();
    let chars: Vec<char> = s.chars().collect();
    let mut i = 0;
    while i < chars.len() {
        if chars[i].is_whitespace() {
            i += 1;
            continue;
        }
        if chars[i] == '-' || chars[i] == '+' || chars[i] == '*' || chars[i] == '/' || chars[i] == '%' || chars[i] == '(' || chars[i] == ')' {
            tokens.push(chars[i].to_string());
            i += 1;
            continue;
        }
        if chars[i].is_ascii_digit() {
            let start = i;
            while i < chars.len() && chars[i].is_ascii_digit() {
                i += 1;
            }
            tokens.push(chars[start..i].iter().collect::<String>());
            continue;
        }
        // Invalid character - return empty to signal parse error later or handle here
        // We'll just skip and let the parser fail on unexpected token
        i += 1;
    }
    tokens
}

struct Parser {
    tokens: Vec<String>,
    pos: usize,
}

impl Parser {
    fn new(tokens: Vec<String>) -> Self {
        Parser { tokens, pos: 0 }
    }

    fn peek(&self) -> Option<&str> {
        self.tokens.get(self.pos).map(|s| s.as_str())
    }

    fn consume(&mut self) -> Option<String> {
        if self.pos < self.tokens.len() {
            let t = self.tokens[self.pos].clone();
            self.pos += 1;
            Some(t)
        } else {
            None
        }
    }

    fn expect(&mut self, tok: &str) -> bool {
        match self.peek() {
            Some(t) if t == tok => {
                self.consume();
                true
            }
            _ => false,
        }
    }

    fn parse_expr(&mut self) -> Result<Expr, ()> {
        let mut left = self.parse_term()?;
        loop {
            match self.peek() {
                Some("+") => {
                    self.consume();
                    let right = self.parse_term()?;
                    left = Expr::Add(Box::new(left), Box::new(right));
                }
                Some("-") => {
                    self.consume();
                    let right = self.parse_term()?;
                    left = Expr::Sub(Box::new(left), Box::new(right));
                }
                _ => break,
            }
        }
        Ok(left)
    }

    fn parse_term(&mut self) -> Result<Expr, ()> {
        let mut left = self.parse_unary()?;
        loop {
            match self.peek() {
                Some("*") => {
                    self.consume();
                    let right = self.parse_unary()?;
                    left = Expr::Mul(Box::new(left), Box::new(right));
                }
                Some("/") => {
                    self.consume();
                    let right = self.parse_unary()?;
                    left = Expr::Div(Box::new(left), Box::new(right));
                }
                Some("%") => {
                    self.consume();
                    let right = self.parse_unary()?;
                    left = Expr::Mod(Box::new(left), Box::new(right));
                }
                _ => break,
            }
        }
        Ok(left)
    }

    fn parse_unary(&mut self) -> Result<Expr, ()> {
        if self.expect("-") {
            let inner = self.parse_unary()?;
            Ok(Expr::Neg(Box::new(inner)))
        } else {
            self.parse_atom()
        }
    }

    fn parse_atom(&mut self) -> Result<Expr, ()> {
        match self.peek() {
            Some("(") => {
                self.consume();
                let expr = self.parse_expr()?;
                if !self.expect(")") {
                    return Err(());
                }
                Ok(expr)
            }
            Some(t) => {
                // Check if it's a valid non-negative integer literal
                if t.chars().all(|c| c.is_ascii_digit()) && !t.is_empty() {
                    self.consume();
                    match t.parse::<i128>() {
                        Ok(n) => Ok(Expr::Lit(n)),
                        Err(_) => Err(()),
                    }
                } else {
                    Err(())
                }
            }
            None => Err(()),
        }
    }
}

fn eval(expr: &Expr) -> Result<i128, &'static str> {
    match expr {
        Expr::Lit(n) => Ok(*n),
        Expr::Neg(e) => {
            let v = eval(e)?;
            Ok(-v)
        }
        Expr::Add(a, b) => {
            let va = eval(a)?;
            let vb = eval(b)?;
            Ok(va + vb)
        }
        Expr::Sub(a, b) => {
            let va = eval(a)?;
            let vb = eval(b)?;
            Ok(va - vb)
        }
        Expr::Mul(a, b) => {
            let va = eval(a)?;
            let vb = eval(b)?;
            Ok(va * vb)
        }
        Expr::Div(a, b) => {
            let va = eval(a)?;
            let vb = eval(b)?;
            if vb == 0 {
                return Err("div0");
            }
            // Truncate toward zero
            Ok(va / vb)
        }
        Expr::Mod(a, b) => {
            let va = eval(a)?;
            let vb = eval(b)?;
            if vb == 0 {
                return Err("div0");
            }
            // Remainder with sign of left operand (Rust % already does this for integers)
            Ok(va % vb)
        }
    }
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => continue,
        };

        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }

        let tokens = tokenize(trimmed);
        let mut parser = Parser::new(tokens);
        
        match parser.parse_expr() {
            Ok(expr) => {
                // Check that all tokens were consumed
                if parser.pos != parser.tokens.len() {
                    writeln!(out, "ERR parse").unwrap();
                } else {
                    match eval(&expr) {
                        Ok(val) => {
                            writeln!(out, "{}", val).unwrap();
                        }
                        Err("div0") => {
                            writeln!(out, "ERR div0").unwrap();
                        }
                        Err(_) => {
                            writeln!(out, "ERR parse").unwrap();
                        }
                    }
                }
            }
            Err(_) => {
                writeln!(out, "ERR parse").unwrap();
            }
        }
    }

    out.flush().unwrap();
}
