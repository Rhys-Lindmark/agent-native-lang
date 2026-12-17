use std::io::{self, Read, Write};
use std::collections::BTreeMap;

#[derive(Debug)]
enum CsvError {
    Invalid,
}

struct CsvParser<'a> {
    bytes: &'a [u8],
    pos: usize,
}

impl<'a> CsvParser<'a> {
    fn new(bytes: &'a [u8]) -> Self {
        CsvParser { bytes, pos: 0 }
    }

    fn at_end(&self) -> bool {
        self.pos >= self.bytes.len()
    }

    fn peek(&self) -> Option<u8> {
        self.bytes.get(self.pos).copied()
    }

    // Parse a single field. Returns (value, is_end_of_record).
    // Assumes we are at the start of a field.
    fn parse_field(&mut self) -> Result<(Vec<u8>, bool), CsvError> {
        if self.peek() == Some(b'"') {
            // Quoted field
            self.pos += 1;
            let mut value = Vec::new();
            loop {
                match self.peek() {
                    None => return Err(CsvError::Invalid),
                    Some(b'"') => {
                        self.pos += 1;
                        if self.peek() == Some(b'"') {
                            value.push(b'"');
                            self.pos += 1;
                        } else {
                            // Closing quote
                            match self.peek() {
                                None => return Ok((value, true)),
                                Some(b',') => {
                                    self.pos += 1;
                                    return Ok((value, false));
                                }
                                Some(b'\n') => {
                                    self.pos += 1;
                                    return Ok((value, true));
                                }
                                Some(b'\r') => {
                                    // Handle \r\n or just \r? Task says newline is \n.
                                    // Treat \r before \n as part of newline. Actually
                                    // task says records end with \n. Let's be strict:
                                    // \r not followed by \n is invalid after closing quote.
                                    // But to be safe, treat \r\n as newline.
                                    if self.bytes.get(self.pos + 1) == Some(&b'\n') {
                                        self.pos += 2;
                                        return Ok((value, true));
                                    }
                                    return Err(CsvError::Invalid);
                                }
                                _ => return Err(CsvError::Invalid),
                            }
                        }
                    }
                    Some(b) => {
                        value.push(b);
                        self.pos += 1;
                    }
                }
            }
        } else {
            // Unquoted field
            let mut value = Vec::new();
            loop {
                match self.peek() {
                    None => return Ok((value, true)),
                    Some(b',') => {
                        self.pos += 1;
                        return Ok((value, false));
                    }
                    Some(b'\n') => {
                        self.pos += 1;
                        return Ok((value, true));
                    }
                    Some(b'"') => return Err(CsvError::Invalid),
                    Some(b'\r') => {
                        if self.bytes.get(self.pos + 1) == Some(&b'\n') {
                            self.pos += 2;
                            return Ok((value, true));
                        }
                        return Err(CsvError::Invalid);
                    }
                    Some(b) => {
                        value.push(b);
                        self.pos += 1;
                    }
                }
            }
        }
    }

    fn parse_record(&mut self) -> Result<Option<Vec<Vec<u8>>>, CsvError> {
        if self.at_end() {
            return Ok(None);
        }
        let mut fields = Vec::new();
        loop {
            let (field, end) = self.parse_field()?;
            fields.push(field);
            if end {
                break;
            }
        }
        Ok(Some(fields))
    }
}

fn parse_int(s: &[u8]) -> Option<i64> {
    if s.is_empty() {
        return None;
    }
    let mut i = 0;
    let neg = if s[0] == b'-' {
        i = 1;
        if s.len() == 1 {
            return None;
        }
        true
    } else {
        false
    };
    let mut val: i64 = 0;
    while i < s.len() {
        let b = s[i];
        if !b.is_ascii_digit() {
            return None;
        }
        val = val.checked_mul(10)?.checked_add((b - b'0') as i64)?;
        i += 1;
    }
    Some(if neg { -val } else { val })
}

fn run() -> Result<Vec<u8>, CsvError> {
    let mut input = Vec::new();
    io::stdin().read_to_end(&mut input).map_err(|_| CsvError::Invalid)?;

    // Parse first line: G V
    let mut first_line_end = 0;
    while first_line_end < input.len() && input[first_line_end] != b'\n' {
        first_line_end += 1;
    }
    let first_line = &input[..first_line_end];
    let rest_start = if first_line_end < input.len() { first_line_end + 1 } else { first_line_end };

    // Split first line by single space
    let space_pos = first_line.iter().position(|&b| b == b' ');
    let (g_name, v_name) = match space_pos {
        Some(p) => {
            let g = &first_line[..p];
            let v = &first_line[p + 1..];
            if g.is_empty() || v.is_empty() || v.contains(&b' ') {
                return Err(CsvError::Invalid);
            }
            (g.to_vec(), v.to_vec())
        }
        None => return Err(CsvError::Invalid),
    };

    let mut parser = CsvParser::new(&input[rest_start..]);

    // Parse header
    let header = match parser.parse_record()? {
        Some(h) => h,
        None => return Err(CsvError::Invalid),
    };

    // Check header distinct
    {
        let mut seen = std::collections::HashSet::new();
        for f in &header {
            if !seen.insert(f.clone()) {
                return Err(CsvError::Invalid);
            }
        }
    }

    let g_idx = header.iter().position(|f| f == &g_name).ok_or(CsvError::Invalid)?;
    let v_idx = header.iter().position(|f| f == &v_name).ok_or(CsvError::Invalid)?;

    let mut groups: BTreeMap<Vec<u8>, i64> = BTreeMap::new();

    loop {
        match parser.parse_record()? {
            None => break,
            Some(fields) => {
                // Skip single empty field (empty line)
                if fields.len() == 1 && fields[0].is_empty() {
                    continue;
                }
                if fields.len() != header.len() {
                    return Err(CsvError::Invalid);
                }
                let v = parse_int(&fields[v_idx]).ok_or(CsvError::Invalid)?;
                let g = fields[g_idx].clone();
                let entry = groups.entry(g).or_insert(0i64);
                *entry = entry.checked_add(v).ok_or(CsvError::Invalid)?;
            }
        }
    }

    let mut out = Vec::new();
    for (g, sum) in &groups {
        out.extend_from_slice(g);
        out.push(b'\t');
        out.extend_from_slice(sum.to_string().as_bytes());
        out.push(b'\n');
    }
    Ok(out)
}

fn main() {
    match run() {
        Ok(out) => {
            let stdout = io::stdout();
            let mut lock = stdout.lock();
            let _ = lock.write_all(&out);
            let _ = lock.flush();
        }
        Err(_) => {
            let stdout = io::stdout();
            let mut lock = stdout.lock();
            let _ = lock.write_all(b"ERR\n");
            let _ = lock.flush();
        }
    }
}
