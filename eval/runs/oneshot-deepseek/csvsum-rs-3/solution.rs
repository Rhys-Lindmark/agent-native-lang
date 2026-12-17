use std::collections::BTreeMap;
use std::io::{self, Read, Write};

#[derive(Debug)]
enum CsvError {
    Invalid,
}

struct Parser {
    input: Vec<u8>,
    pos: usize,
}

impl Parser {
    fn new(input: Vec<u8>) -> Self {
        Parser { input, pos: 0 }
    }

    fn peek(&self) -> Option<u8> {
        self.input.get(self.pos).copied()
    }

    fn next(&mut self) -> Option<u8> {
        let b = self.input.get(self.pos).copied();
        if b.is_some() {
            self.pos += 1;
        }
        b
    }

    fn parse_record(&mut self) -> Result<Option<Vec<Vec<u8>>>, CsvError> {
        if self.pos >= self.input.len() {
            return Ok(None);
        }

        // Check for empty line (single empty field record)
        // We need to peek: if next is '\n', it's an empty line -> skip
        if self.peek() == Some(b'\n') {
            self.next();
            // Skip empty line - but we need to return a marker; let's handle in caller
            // Return empty vec to signal skip
            return Ok(Some(vec![]));
        }

        let mut fields: Vec<Vec<u8>> = Vec::new();
        loop {
            let field = self.parse_field()?;
            fields.push(field);
            match self.peek() {
                Some(b',') => {
                    self.next();
                    continue;
                }
                Some(b'\n') => {
                    self.next();
                    break;
                }
                None => {
                    break;
                }
                _ => return Err(CsvError::Invalid),
            }
        }
        Ok(Some(fields))
    }

    fn parse_field(&mut self) -> Result<Vec<u8>, CsvError> {
        match self.peek() {
            Some(b'"') => {
                self.next(); // consume opening quote
                let mut out = Vec::new();
                loop {
                    match self.next() {
                        Some(b'"') => {
                            if self.peek() == Some(b'"') {
                                self.next();
                                out.push(b'"');
                            } else {
                                // closing quote; must be followed by comma, newline, or EOF
                                match self.peek() {
                                    Some(b',') | Some(b'\n') | None => {}
                                    _ => return Err(CsvError::Invalid),
                                }
                                break;
                            }
                        }
                        Some(b) => out.push(b),
                        None => return Err(CsvError::Invalid), // unclosed quote
                    }
                }
                Ok(out)
            }
            Some(b',') | Some(b'\n') | None => {
                // empty unquoted field
                Ok(Vec::new())
            }
            Some(_) => {
                // unquoted field
                let mut out = Vec::new();
                loop {
                    match self.peek() {
                        Some(b',') | Some(b'\n') | None => break,
                        Some(b'"') => return Err(CsvError::Invalid),
                        Some(b) => {
                            self.next();
                            out.push(b);
                        }
                    }
                }
                Ok(out)
            }
        }
    }
}

fn parse_integer(bytes: &[u8]) -> Result<i64, CsvError> {
    if bytes.is_empty() {
        return Err(CsvError::Invalid);
    }
    let mut i = 0;
    let negative = if bytes[0] == b'-' {
        i = 1;
        if bytes.len() == 1 {
            return Err(CsvError::Invalid);
        }
        true
    } else {
        false
    };
    let mut val: i64 = 0;
    for &b in &bytes[i..] {
        if !b.is_ascii_digit() {
            return Err(CsvError::Invalid);
        }
        let d = (b - b'0') as i64;
        val = val.checked_mul(10).ok_or(CsvError::Invalid)?;
        val = val.checked_add(d).ok_or(CsvError::Invalid)?;
    }
    if negative {
        Ok(-val)
    } else {
        Ok(val)
    }
}

fn run() -> Result<Vec<u8>, CsvError> {
    let mut input = Vec::new();
    io::stdin().read_to_end(&mut input).map_err(|_| CsvError::Invalid)?;

    // First line: "G V"
    let newline_pos = input.iter().position(|&b| b == b'\n');
    let (first_line, rest_start) = match newline_pos {
        Some(p) => (&input[..p], p + 1),
        None => (&input[..], input.len()),
    };

    // Parse G V separated by one space
    let space_pos = first_line.iter().position(|&b| b == b' ').ok_or(CsvError::Invalid)?;
    let g_name = &first_line[..space_pos];
    let v_name = &first_line[space_pos + 1..];
    // Must be exactly one space: no other spaces in g_name or v_name
    if g_name.is_empty() || v_name.is_empty() {
        return Err(CsvError::Invalid);
    }
    if g_name.contains(&b' ') || v_name.contains(&b' ') {
        return Err(CsvError::Invalid);
    }

    let mut parser = Parser::new(input[rest_start..].to_vec());

    // Read header
    let header = match parser.parse_record()? {
        Some(h) if !h.is_empty() => h,
        _ => return Err(CsvError::Invalid),
    };

    // Header names must be distinct
    let mut seen = std::collections::HashSet::new();
    for h in &header {
        if !seen.insert(h.clone()) {
            return Err(CsvError::Invalid);
        }
    }

    // Find G and V indices
    let g_idx = header.iter().position(|f| f.as_slice() == g_name).ok_or(CsvError::Invalid)?;
    let v_idx = header.iter().position(|f| f.as_slice() == v_name).ok_or(CsvError::Invalid)?;

    let mut groups: BTreeMap<Vec<u8>, i64> = BTreeMap::new();
    let mut has_data = false;

    loop {
        match parser.parse_record()? {
            None => break,
            Some(fields) => {
                if fields.is_empty() {
                    // empty line, skip
                    continue;
                }
                if fields.len() != header.len() {
                    return Err(CsvError::Invalid);
                }
                let val = parse_integer(&fields[v_idx])?;
                let entry = groups.entry(fields[g_idx].clone()).or_insert(0);
                *entry = entry.checked_add(val).ok_or(CsvError::Invalid)?;
                has_data = true;
            }
        }
    }

    if !has_data {
        return Ok(Vec::new());
    }

    let mut out = Vec::new();
    for (k, v) in &groups {
        out.extend_from_slice(k);
        out.push(b'\t');
        out.extend_from_slice(v.to_string().as_bytes());
        out.push(b'\n');
    }
    Ok(out)
}

fn main() {
    match run() {
        Ok(out) => {
            let stdout = io::stdout();
            let mut handle = stdout.lock();
            let _ = handle.write_all(&out);
        }
        Err(_) => {
            let stdout = io::stdout();
            let mut handle = stdout.lock();
            let _ = handle.write_all(b"ERR\n");
        }
    }
}
