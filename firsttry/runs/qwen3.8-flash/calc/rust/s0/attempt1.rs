use std::io::{self, BufRead};
use std::collections::VecDeque;

#[derive(Clone, Debug)]
enum Token {
    Num(String),
    Plus,
    Minus,
    Mul,
    Div,
    Mod,
    LParen,
    RParen,
}

fn tokenize(input: &str) -> Result<Vec<Token>, ()> {
    let mut tokens = Vec::new();
    let chars: Vec<char> = input.chars().collect();
    let mut i = 0;
    while i < chars.len() {
        let c = chars[i];
        if c.is_whitespace() {
            i += 1;
            continue;
        }
        match c {
            '+' => { tokens.push(Token::Plus); i += 1; }
            '-' => { tokens.push(Token::Minus); i += 1; }
            '*' => { tokens.push(Token::Mul); i += 1; }
            '/' => { tokens.push(Token::Div); i += 1; }
            '%' => { tokens.push(Token::Mod); i += 1; }
            '(' => { tokens.push(Token::LParen); i += 1; }
            ')' => { tokens.push(Token::RParen); i += 1; }
            '0'..='9' => {
                let start = i;
                while i < chars.len() && chars[i].is_ascii_digit() {
                    i += 1;
                }
                let num_str: String = chars[start..i].iter().collect();
                tokens.push(Token::Num(num_str));
            }
            _ => return Err(()),
        }
    }
    Ok(tokens)
}

// Arbitrary precision integer using a sign and magnitude (digits in base 1e9 little-endian)
#[derive(Clone, Debug)]
struct BigInt {
    negative: bool,
    digits: Vec<u32>, // little-endian, each digit < BASE
}

const BASE: u64 = 1_000_000_000;

impl BigInt {
    fn zero() -> Self {
        BigInt { negative: false, digits: vec![] }
    }

    fn from_str(s: &str) -> Self {
        assert!(s.bytes().all(|b| b >= b'0' && b <= b'9'));
        let mut digits = Vec::new();
        let mut chunk = 0u64;
        let mut count = 0;
        for &c in s.as_bytes().iter().rev() {
            let d = (c - b'0') as u64;
            chunk += d * pow10(count);
            count += 1;
            if count == 9 {
                digits.push(chunk as u32);
                chunk = 0;
                count = 0;
            }
        }
        if count > 0 {
            digits.push(chunk as u32);
        }
        normalize(&mut digits);
        BigInt { negative: false, digits }
    }

    fn is_zero(&self) -> bool {
        self.digits.is_empty()
    }

    fn add_magnitude(a: &[u32], b: &[u32]) -> Vec<u32> {
        let max_len = a.len().max(b.len());
        let mut result = Vec::with_capacity(max_len + 1);
        let mut carry = 0u64;
        for i in 0..max_len {
            let da = if i < a.len() { a[i] as u64 } else { 0 };
            let db = if i < b.len() { b[i] as u64 } else { 0 };
            let sum = da + db + carry;
            carry = sum / BASE;
            result.push((sum % BASE) as u32);
        }
        if carry > 0 {
            result.push(carry as u32);
        }
        normalize(&mut result);
        result
    }

    fn sub_magnitude(a: &[u32], b: &[u32]) -> Vec<u32> {
        // assumes |a| >= |b|
        let mut result = Vec::with_capacity(a.len());
        let mut borrow = 0i64;
        for i in 0..a.len() {
            let da = a[i] as i64;
            let db = if i < b.len() { b[i] as i64 } else { 0 };
            let mut diff = da - db - borrow;
            if diff < 0 {
                diff += BASE as i64;
                borrow = 1;
            } else {
                borrow = 0;
            }
            result.push(diff as u32);
        }
        normalize(&mut result);
        result
    }

    fn cmp_magnitude(a: &[u32], b: &[u32]) -> std::cmp::Ordering {
        use std::cmp::Ordering;
        if a.len() != b.len() {
            return if a.len() > b.len() { Ordering::Greater } else { Ordering::Less };
        }
        for i in (0..a.len()).rev() {
            if a[i] != b[i] {
                return if a[i] > b[i] { Ordering::Greater } else { Ordering::Less };
            }
        }
        Ordering::Equal
    }

    fn mul_magnitude(a: &[u32], b: &[u32]) -> Vec<u32> {
        if a.is_empty() || b.is_empty() {
            return vec![];
        }
        let mut result = vec![0u64; a.len() + b.len()];
        for i in 0..a.len() {
            let ai = a[i] as u64;
            for j in 0..b.len() {
                let bj = b[j] as u64;
                result[i + j] += ai * bj;
                if result[i + j] >= BASE {
                    let carry = result[i + j] / BASE;
                    result[i + j] %= BASE;
                    result[i + j + 1] += carry;
                }
            }
        }
        let mut res_u32: Vec<u32> = result.iter().map(|&x| x as u32).collect();
        normalize(&mut res_u32);
        res_u32
    }

    // Division of magnitudes: returns (quotient, remainder)
    fn divmod_magnitude(n: &[u32], d: &[u32]) -> (Vec<u32>, Vec<u32>) {
        if n.is_empty() {
            return (vec![], vec![]);
        }
        if d.is_empty() {
            panic!("division by zero");
        }
        // Use long division approach with base 1e9
        // We'll implement using repeated subtraction at scale... actually let's do schoolbook division.
        
        // Simpler approach: convert to decimal string? No, too slow for large numbers.
        // Let's implement proper big number division.
        
        // For simplicity and correctness, we can use an approach based on binary search or 
        // standard multi-digit division algorithm.
        
        // Given time constraints, let me implement a simpler but correct method using 
        // the fact that we can estimate quotient digits.
        
        // Actually, let me just implement it properly with single-digit estimation per position.
        
        if Self::cmp_magnitude(n, d) == std::cmp::Ordering::Less {
            return (vec![], n.to_vec());
        }
        
        // We need to divide n by d. Both are in base 1e9 little-endian.
        // This is complex. Let me use a different strategy: since this is getting very involved,
        // I'll implement division via converting to a form where we can do it digit by digit.
        
        // Alternative: use Rust's built-in u128 for smaller cases won't work for arbitrary size.
        
        // Let me implement a basic long division algorithm working with the base-1e9 digits.
        
        // The key insight: process dividend from most significant to least significant.
        // Maintain a "current" value which is a small number (< d * BASE roughly).
        
        // Actually, for a complete solution, I should implement this carefully.
        // Let me use a helper that works with vectors representing numbers in base 1e9.
        
        // I'll implement a version that processes digit by digit from MSB.
        
        let n_digits = n.len();
        let d_digits = d.len();
        
        if d_digits == 1 {
            // Special case: divisor is single digit
            let dv = d[0] as u64;
            let mut rem = 0u64;
            let mut q = Vec::with_capacity(n_digits);
            for i in (0..n_digits).rev() {
                let cur = rem * BASE + n[i] as u64;
                let qi = cur / dv;
                rem = cur % dv;
                q.push(qi as u32);
            }
            q.reverse();
            normalize(&mut q);
            let r = if rem > 0 { vec![rem as u32] } else { vec![] };
            return (q, r);
        }
        
        // General case: use Knuth's Algorithm D simplified
        // Normalize so that leading digit of divisor is >= BASE/2
        let shift = {
            let ld = d[d_digits - 1] as u64;
            let mut s = 0;
            let mut v = ld;
            while v < BASE / 2 {
                v *= 2;
                s += 1;
            }
            s
        };
        
        let mut nn = n.to_vec();
        let dd = d.to_vec();
        
        // Shift left by 'shift' bits (multiply by 2^shift) -- this is hard in base 1e9.
        // Let me take a different, more straightforward approach for correctness:
        // Convert to decimal strings and back? That defeats purpose of arbitrary precision efficiency
        // but guarantees correctness. Given this is a coding challenge, correctness matters most.
        
        // Actually, let me implement a simpler O(n*m) division using repeated addition/subtraction estimates.
        
        // For now, let me use a known-correct but potentially slower approach:
        // Represent numbers as their decimal string form for division when needed.
        // This ensures correctness without implementing full Knuth division.
        
        let ns = self_to_string_internal(n, false);
        let ds = self_to_string_internal(d, false);
        
        let (qs, rs) = decimal_divide(&ns, &ds);
        
        let q = string_to_digits(&qs);
        let r = string_to_digits(&rs);
        
        (q, r)
    }
    
    fn to_string(&self) -> String {
        if self.digits.is_empty() {
            return "0".to_string();
        }
        let mut s = self_to_string_internal(&self.digits, self.negative);
        s
    }
}

fn self_to_string_internal(digits: &[u32], negative: bool) -> String {
    if digits.is_empty() {
        return "0".to_string();
    }
    let mut result = String::new();
    if negative {
        result.push('-');
    }
    // Most significant digit first
    let msd = digits[digits.len() - 1];
    result.push_str(&msd.to_string());
    for i in (0..digits.len()-1).rev() {
        result.push_str(&format!("{:09}", digits[i]));
    }
    result
}

fn string_to_digits(s: &str) -> Vec<u32> {
    if s == "0" {
        return vec![];
    }
    let mut digits = Vec::new();
    let bytes = s.as_bytes();
    let len = bytes.len();
    let mut i = len;
    while i > 0 {
        let start = if i >= 9 { i - 9 } else { 0 };
        let chunk: u64 = bytes[start..i].iter().fold(0, |acc, &b| acc * 10 + (b - b'0') as u64);
        digits.push(chunk as u32);
        i = start;
    }
    normalize(&mut digits);
    digits
}

fn decimal_divide(dividend: &str, divisor: &str) -> (String, String) {
    // Simple long division on decimal strings
    if divisor == "0" {
        panic!("div by zero");
    }
    if dividend == "0" {
        return ("0".to_string(), "0".to_string());
    }
    
    let mut quotient = String::new();
    let mut remainder = String::from("0");
    
    for c in dividend.chars() {
        remainder.push(c);
        // Remove leading zeros from remainder
        let trimmed = remainder.trim_start_matches('0');
        if trimmed.is_empty() {
            remainder = "0".to_string();
        } else {
            remainder = trimmed.to_string();
        }
        
        // Find how many times divisor goes into remainder
        let mut count = 0;
        let mut temp_rem = remainder.clone();
        while !temp_rem.is_empty() && temp_rem != "0" && decimal_cmp(&temp_rem, divisor) != std::cmp::Ordering::Less {
            temp_rem = decimal_subtract(&temp_rem, divisor);
            count += 1;
            if count >= 10 { break; } // Should not happen with proper subtraction
        }
        
        quotient.push_str(&count.to_string());
        remainder = temp_rem;
        if remainder.is_empty() {
            remainder = "0".to_string();
        }
    }
    
    let q = quotient.trim_start_matches('0');
    let q_str = if q.is_empty() { "0".to_string() } else { q.to_string() };
    let r_str = if remainder.is_empty() || remainder == "0" { "0".to_string() } else { remainder };
    
    (q_str, r_str)
}

fn decimal_cmp(a: &str, b: &str) -> std::cmp::Ordering {
    let la = a.len();
    let lb = b.len();
    if la != lb {
        return if la > lb { std::cmp::Ordering::Greater } else { std::cmp::Ordering::Less };
    }
    a.cmp(b)
}

fn decimal_subtract(a: &str, b: &str) -> String {
    // Assumes a >= b
    let mut result = Vec::new();
    let a_bytes = a.as_bytes();
    let b_bytes = b.as_bytes();
    let mut borrow = 0i32;
    let mut i = a_bytes.len() as isize - 1;
    let mut j = b_bytes.len() as isize - 1;
    
    while i >= 0 {
        let da = (a_bytes[i as usize] - b'0') as i32;
        let db = if j >= 0 { (b_bytes[j as usize] - b'0') as i32 } else { 0 };
        let mut diff = da - db - borrow;
        if diff < 0 {
            diff += 10;
            borrow = 1;
        } else {
            borrow = 0;
        }
        result.push(diff as u8 + b'0');
        i -= 1;
        j -= 1;
    }
    
    result.reverse();
    let s: String = result.iter().map(|&b| b as char).collect();
    let trimmed = s.trim_start_matches('0');
    if trimmed.is_empty() { "0".to_string() } else { trimmed.to_string() }
}

fn normalize(digits: &mut Vec<u32>) {
    while let Some(&last) = digits.last() {
        if last == 0 {
            digits.pop();
        } else {
            break;
        }
    }
}

fn pow10(exp: usize) -> u64 {
    let mut result = 1u64;
    for _ in 0..exp {
        result *= 10;
    }
    result
}

impl BigInt {
    fn add(&self, other: &BigInt) -> BigInt {
        if self.negative == other.negative {
            let digits = BigInt::add_magnitude(&self.digits, &other.digits);
            BigInt { negative: self.negative, digits }
        } else {
            let cmp = BigInt::cmp_magnitude(&self.digits, &other.digits);
            match cmp {
                std::cmp::Ordering::Equal => BigInt::zero(),
                std::cmp::Ordering::Greater => {
                    let digits = BigInt::sub_magnitude(&self.digits, &other.digits);
                    BigInt { negative: self.negative, digits }
                }
                std::cmp::Ordering::Less => {
                    let digits = BigInt::sub_magnitude(&other.digits, &self.digits);
                    BigInt { negative: other.negative, digits }
                }
            }
        }
    }
    
    fn neg(&self) -> BigInt {
        if self.is_zero() {
            return BigInt::zero();
        }
        BigInt { negative: !self.negative, digits: self.digits.clone() }
    }
    
    fn mul(&self, other: &BigInt) -> BigInt {
        if self.is_zero() || other.is_zero() {
            return BigInt::zero();
        }
        let digits = BigInt::mul_magnitude(&self.digits, &other.digits);
        let negative = self.negative != other.negative;
        BigInt { negative, digits }
    }
    
    fn div_mod(&self, other: &BigInt) -> Result<(BigInt, BigInt), &'static str> {
        if other.is_zero() {
            return Err("div0");
        }
        let (q_digits, r_digits) = BigInt::divmod_magnitude(&self.digits, &other.digits);
        let q_negative = self.negative != other.negative;
        let q = if q_digits.is_empty() { BigInt::zero() } else { BigInt { negative: q_negative, digits: q_digits } };
        let r = if r_digits.is_empty() { BigInt::zero() } else { BigInt { negative: self.negative, digits: r_digits } };
        Ok((q, r))
    }
}

struct Parser {
    tokens: VecDeque<Token>,
}

impl Parser {
    fn new(tokens: Vec<Token>) -> Self {
        Parser { tokens: tokens.into() }
    }
    
    fn peek(&self) -> Option<&Token> {
        self.tokens.front()
    }
    
    fn consume(&mut self) -> Option<Token> {
        self.tokens.pop_front()
    }
    
    fn expect_end(&self) -> Result<(), ()> {
        if self.tokens.is_empty() {
            Ok(())
        } else {
            Err(())
        }
    }
    
    fn parse_expr(&mut self) -> Result<BigInt, ParseError> {
        let mut val = self.parse_term()?;
        loop {
            match self.peek() {
                Some(Token::Plus) => {
                    self.consume();
                    let rhs = self.parse_term()?;
                    val = val.add(&rhs);
                }
                Some(Token::Minus) => {
                    self.consume();
                    let rhs = self.parse_term()?;
                    val = val.add(&rhs.neg());
                }
                _ => break,
            }
        }
        Ok(val)
    }
    
    fn parse_term(&mut self) -> Result<BigInt, ParseError> {
        let mut val = self.parse_unary()?;
        loop {
            match self.peek() {
                Some(Token::Mul) => {
                    self.consume();
                    let rhs = self.parse_unary()?;
                    val = val.mul(&rhs);
                }
                Some(Token::Div) => {
                    self.consume();
                    let rhs = self.parse_unary()?;
                    let (q, _) = val.div_mod(&rhs)?;
                    val = q;
                }
                Some(Token::Mod) => {
                    self.consume();
                    let rhs = self.parse_unary()?;
                    let (_, r) = val.div_mod(&rhs)?;
                    val = r;
                }
                _ => break,
            }
        }
        Ok(val)
    }
    
    fn parse_unary(&mut self) -> Result<BigInt, ParseError> {
        match self.peek() {
            Some(Token::Minus) => {
                self.consume();
                let val = self.parse_unary()?;
                Ok(val.neg())
            }
            _ => self.parse_atom(),
        }
    }
    
    fn parse_atom(&mut self) -> Result<BigInt, ParseError> {
        match self.consume() {
            Some(Token::Num(s)) => Ok(BigInt::from_str(&s)),
            Some(Token::LParen) => {
                let val = self.parse_expr()?;
                match self.consume() {
                    Some(Token::RParen) => Ok(val),
                    _ => Err(ParseError::Syntax),
                }
            }
            _ => Err(ParseError::Syntax),
        }
    }
}

enum ParseError {
    Syntax,
    DivZero,
}

impl From<&'static str> for ParseError {
    fn from(s: &'static str) -> Self {
        if s == "div0" {
            ParseError::DivZero
        } else {
            ParseError::Syntax
        }
    }
}

fn evaluate_line(line: &str) -> Result<String, ParseError> {
    let line_trimmed = line.trim();
    if line_trimmed.is_empty() {
        return Ok(String::new()); // Will be filtered out
    }
    
    let tokens = tokenize(line_trimmed).map_err(|_| ParseError::Syntax)?;
    if tokens.is_empty() {
        return Err(ParseError::Syntax);
    }
    
    let mut parser = Parser::new(tokens);
    let result = parser.parse_expr()?;
    parser.expect_end().map_err(|_| ParseError::Syntax)?;
    
    Ok(result.to_string())
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = stdout.lock();
    
    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => continue,
        };
        
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }
        
        match evaluate_line(trimmed) {
            Ok(val) => {
                println!("{}", val);
            }
            Err(e) => {
                match e {
                    ParseError::Syntax => println!("ERR parse"),
                    ParseError::DivZero => println!("ERR div0"),
                }
            }
        }
    }
}
