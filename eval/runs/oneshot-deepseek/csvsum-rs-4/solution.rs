use std::io::{self, Read, Write};
use std::collections::BTreeMap;

#[derive(Debug)]
enum CsvError {
    Invalid,
}

struct Parser<'a> {
    input: &'a [u8],
    pos: usize,
}

impl<'a> Parser<'a> {
    fn new(input: &'a [u8]) -> Self {
        Parser { input, pos: 0 }
    }

    fn peek(&self) -> Option<u8> {
        self.input.get(self.pos).copied()
    }

    fn advance(&mut self) {
        self.pos += 1;
    }

    // Parse one record (row). Returns None at EOF.
    // A record is a Vec<Vec<u8>> of fields.
    // Empty line (single empty field) is represented as vec![vec![]] and caller skips it.
    fn parse_record(&mut self) -> Result<Option<Vec<Vec<u8>>>, CsvError> {
        if self.pos >= self.input.len() {
            return Ok(None);
        }

        let mut fields: Vec<Vec<u8>> = Vec::new();
        let mut field: Vec<u8> = Vec::new();

        loop {
            match self.peek() {
                None => {
                    // End of input: finish field and record
                    fields.push(field);
                    return Ok(Some(fields));
                }
                Some(b'"') => {
                    // Quoted field must start at beginning of field
                    if !field.is_empty() {
                        return Err(CsvError::Invalid);
                    }
                    self.advance(); // consume opening quote
                    // Read until closing quote
                    loop {
                        match self.peek() {
                            None => return Err(CsvError::Invalid), // unclosed quote
                            Some(b'"') => {
                                self.advance();
                                // Check for doubled quote
                                if self.peek() == Some(b'"') {
                                    field.push(b'"');
                                    self.advance();
                                } else {
                                    // End of quoted field: must be followed by comma, newline, or EOF
                                    match self.peek() {
                                        None | Some(b',') | Some(b'\n') => {
                                            break;
                                        }
                                        _ => return Err(CsvError::Invalid),
                                    }
                                }
                            }
                            Some(b) => {
                                field.push(b);
                                self.advance();
                            }
                        }
                    }
                    // After closing quote, handle delimiter
                    match self.peek() {
                        None => {
                            fields.push(field);
                            return Ok(Some(fields));
                        }
                        Some(b',') => {
                            self.advance();
                            fields.push(field);
                            field = Vec::new();
                        }
                        Some(b'\n') => {
                            self.advance();
                            fields.push(field);
                            return Ok(Some(fields));
                        }
                        _ => return Err(CsvError::Invalid),
                    }
                }
                Some(b',') => {
                    self.advance();
                    fields.push(field);
                    field = Vec::new();
                }
                Some(b'\n') => {
                    self.advance();
                    fields.push(field);
                    return Ok(Some(fields));
                }
                Some(b'"') => {
                    // Quote inside unquoted field is invalid
                    return Err(CsvError::Invalid);
                }
                Some(b) => {
                    field.push(b);
                    self.advance();
                }
            }
        }
    }
}

fn is_valid_integer(s: &[u8]) -> Option<i64> {
    if s.is_empty() {
        return None;
    }
    let (neg, digits) = if s[0] == b'-' {
        (true, &s[1..])
    } else {
        (false, s)
    };
    if digits.is_empty() {
        return None;
    }
    let mut val: i64 = 0;
    for &b in digits {
        if !b.is_ascii_digit() {
            return None;
        }
        let d = (b - b'0') as i64;
        val = val.checked_mul(10)?.checked_add(d)?;
    }
    if neg {
        Some(-val)
    } else {
        Some(val)
    }
}

fn run() -> Result<(), CsvError> {
    let mut input = Vec::new();
    io::stdin().read_to_end(&mut input).map_err(|_| CsvError::Invalid)?;

    // Parse first line: "G V"
    // Find first newline
    let first_nl = input.iter().position(|&b| b == b'\n');
    let (header_line, rest_start) = match first_nl {
        Some(i) => (&input[..i], i + 1),
        None => (&input[..], input.len()),
    };

    // Parse G and V from header_line: exactly one space separating two non-empty names
    let space_pos = header_line.iter().position(|&b| b == b' ');
    let (g_name, v_name) = match space_pos {
        Some(p) => {
            let g = &header_line[..p];
            let v = &header_line[p + 1..];
            if g.is_empty() || v.is_empty() || v.contains(&b' ') {
                return Err(CsvError::Invalid);
            }
            (g.to_vec(), v.to_vec())
        }
        None => return Err(CsvError::Invalid),
    };

    // Parse CSV records from rest_start
    let mut parser = Parser::new(&input[rest_start..]);

    // Parse header record
    let header = match parser.parse_record()? {
        Some(h) => h,
        None => return Err(CsvError::Invalid), // no header
    };

    // Check header: distinct names, includes G and V
    let mut seen = std::collections::HashSet::new();
    for f in &header {
        if !seen.insert(f.clone()) {
            return Err(CsvError::Invalid);
        }
    }

    let g_idx = header.iter().position(|f| f == &g_name);
    let v_idx = header.iter().position(|f| f == &v_name);
    let (g_idx, v_idx) = match (g_idx, v_idx) {
        (Some(g), Some(v)) => (g, v),
        _ => return Err(CsvError::Invalid),
    };

    let ncols = header.len();
    let mut sums: BTreeMap<Vec<u8>, i64> = BTreeMap::new();
    let mut has_data = false;

    loop {
        match parser.parse_record()? {
            None => break,
            Some(record) => {
                // Skip empty line (single empty field)
                if record.len() == 1 && record[0].is_empty() {
                    continue;
                }
                if record.len() != ncols {
                    return Err(CsvError::Invalid);
                }
                let val = match is_valid_integer(&record[v_idx]) {
                    Some(v) => v,
                    None => return Err(CsvError::Invalid),
                };
                let group = record[g_idx].clone();
                let entry = sums.entry(group).or_insert(0i64);
                *entry = entry.checked_add(val).ok_or(CsvError::Invalid)?;
                has_data = true;
            }
        }
    }

    if !has_data {
        return Ok(());
    }

    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for (group, sum) in &sums {
        out.write_all(group).map_err(|_| CsvError::Invalid)?;
        out.write_all(b"\t").map_err(|_| CsvError::Invalid)?;
        let s = sum.to_string();
        out.write_all(s.as_bytes()).map_err(|_| CsvError::Invalid)?;
        out.write_all(b"\n").map_err(|_| CsvError::Invalid)?;
    }
    out.flush().map_err(|_| CsvError::Invalid)?;

    Ok(())
}

fn main() {
    match run() {
        Ok(()) => {}
        Err(_) => {
            println!("ERR");
        }
    }
}
