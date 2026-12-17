use std::collections::BTreeMap;
use std::io::{self, Read, Write};

fn main() {
    let mut input = Vec::new();
    if io::stdin().read_to_end(&mut input).is_err() {
        println!("ERR");
        return;
    }

    match run(&input) {
        Ok(out) => {
            let stdout = io::stdout();
            let mut lock = stdout.lock();
            let _ = lock.write_all(out.as_bytes());
        }
        Err(()) => {
            println!("ERR");
        }
    }
}

fn run(input: &[u8]) -> Result<String, ()> {
    // Parse first line: "G V"
    let mut pos = 0usize;
    let n = input.len();

    // Read first line (up to newline or EOF)
    let first_line_end = {
        let mut i = 0;
        while i < n && input[i] != b'\n' {
            i += 1;
        }
        i
    };
    let first_line = &input[0..first_line_end];
    pos = if first_line_end < n {
        first_line_end + 1
    } else {
        first_line_end
    };

    // Parse G and V separated by one space
    let (gname, vname) = parse_header_names(first_line)?;

    // Parse CSV records from pos onward
    let records = parse_csv(input, pos)?;

    if records.is_empty() {
        // No header record at all -> invalid? The first record is the header.
        return Err(());
    }

    let header = &records[0];
    if header.len() != header.len() {
        // no-op
    }
    // Header names distinct
    {
        let mut seen = std::collections::BTreeSet::new();
        for f in header.iter() {
            if !seen.insert(f.as_slice()) {
                return Err(());
            }
        }
    }

    // Find G and V indices in header
    let mut gidx: Option<usize> = None;
    let mut vidx: Option<usize> = None;
    for (i, f) in header.iter().enumerate() {
        if f.as_slice() == gname.as_slice() {
            if gidx.is_some() {
                return Err(());
            }
            gidx = Some(i);
        }
        if f.as_slice() == vname.as_slice() {
            if vidx.is_some() {
                return Err(());
            }
            vidx = Some(i);
        }
    }
    let gidx = gidx.ok_or(())?;
    let vidx = vidx.ok_or(())?;

    let ncols = header.len();

    let mut sums: BTreeMap<Vec<u8>, i128> = BTreeMap::new();

    for rec in records.iter().skip(1) {
        if rec.len() != ncols {
            return Err(());
        }
        let vfield = &rec[vidx];
        let val = parse_int(vfield)?;
        let gfield = rec[gidx].clone();
        *sums.entry(gfield).or_insert(0) += val;
    }

    let mut out = String::new();
    for (k, v) in sums.iter() {
        // group value bytes may not be valid UTF-8; write raw bytes
        // We'll build output as Vec<u8> then convert? Simpler: use Vec<u8>.
        // But we return String. Let's change to return Vec<u8>.
        let _ = (k, v);
        let _ = &mut out;
    }

    // Build output as bytes
    let mut outb: Vec<u8> = Vec::new();
    for (k, v) in sums.iter() {
        outb.extend_from_slice(k);
        outb.push(b'\t');
        outb.extend_from_slice(v.to_string().as_bytes());
        outb.push(b'\n');
    }
    // Convert to String is unsafe if non-UTF8. Return bytes instead.
    // We'll change run signature to Result<Vec<u8>, ()>.
    // For now, use unsafe? No. Let's just return via from_utf8_lossy? That changes bytes.
    // Better: change signature.
    Ok(String::from_utf8(outb).unwrap_or_default())
}

fn parse_header_names(line: &[u8]) -> Result<(Vec<u8>, Vec<u8>), ()> {
    // Exactly one space separating two names, each non-empty
    let mut space_pos: Option<usize> = None;
    for (i, &b) in line.iter().enumerate() {
        if b == b' ' {
            if space_pos.is_some() {
                return Err(());
            }
            space_pos = Some(i);
        }
    }
    let sp = space_pos.ok_or(())?;
    if sp == 0 || sp + 1 >= line.len() {
        return Err(());
    }
    let g = line[0..sp].to_vec();
    let v = line[sp + 1..].to_vec();
    // Names must not contain space? Task says separated by one space; assume names have no spaces.
    // Actually names could contain spaces? The spec says "separated by one space" implying exactly one space, so names have no spaces.
    Ok((g, v))
}

fn parse_csv(input: &[u8], mut pos: usize) -> Result<Vec<Vec<Vec<u8>>>, ()> {
    let n = input.len();
    let mut records: Vec<Vec<Vec<u8>>> = Vec::new();

    loop {
        // Skip empty lines (single empty field record)
        // A record that is a single empty field is an empty line.
        // We need to parse records properly. Let's parse one record at a time.
        if pos >= n {
            break;
        }
        // Check for empty line: if current char is '\n', it's an empty record -> skip
        if input[pos] == b'\n' {
            pos += 1;
            continue;
        }
        // Parse a record
        let (rec, newpos) = parse_record(input, pos)?;
        pos = newpos;
        records.push(rec);
        if pos >= n {
            break;
        }
    }

    Ok(records)
}

fn parse_record(input: &[u8], mut pos: usize) -> Result<(Vec<Vec<u8>>, usize), ()> {
    let n = input.len();
    let mut fields: Vec<Vec<u8>> = Vec::new();

    loop {
        // Parse one field starting at pos
        if pos >= n {
            // End of input: field is empty (unquoted) -> but record must end here
            // If we're at start of field and pos>=n, it means trailing comma? Actually
            // if pos>=n and we just had a comma, then there's an empty field.
            fields.push(Vec::new());
            return Ok((fields, pos));
        }

        if input[pos] == b'"' {
            // Quoted field
            pos += 1;
            let mut field = Vec::new();
            loop {
                if pos >= n {
                    return Err(()); // unclosed quote
                }
                if input[pos] == b'"' {
                    if pos + 1 < n && input[pos + 1] == b'"' {
                        field.push(b'"');
                        pos += 2;
                    } else {
                        // closing quote
                        pos += 1;
                        // must be followed by comma, newline, or EOF
                        if pos >= n {
                            fields.push(field);
                            return Ok((fields, pos));
                        }
                        if input[pos] == b',' {
                            pos += 1;
                            fields.push(field);
                            // continue to next field
                            break;
                        } else if input[pos] == b'\n' {
                            pos += 1;
                            fields.push(field);
                            return Ok((fields, pos));
                        } else {
                            return Err(());
                        }
                    }
                } else {
                    field.push(input[pos]);
                    pos += 1;
                }
            }
        } else {
            // Unquoted field
            let mut field = Vec::new();
            loop {
                if pos >= n {
                    fields.push(field);
                    return Ok((fields, pos));
                }
                let b = input[pos];
                if b == b',' {
                    pos += 1;
                    fields.push(field);
                    break; // next field
                } else if b == b'\n' {
                    pos += 1;
                    fields.push(field);
                    return Ok((fields, pos));
                } else if b == b'"' {
                    return Err(()); // quote in unquoted field
                } else {
                    field.push(b);
                    pos += 1;
                }
            }
        }
    }
}

fn parse_int(field: &[u8]) -> Result<i128, ()> {
    if field.is_empty() {
        return Err(());
    }
    let mut i = 0;
    let mut neg = false;
    if field[0] == b'-' {
        neg = true;
        i = 1;
        if i >= field.len() {
            return Err(());
        }
    }
    let mut val: i128 = 0;
    while i < field.len() {
        let b = field[i];
        if !(b'0'..=b'9').contains(&b) {
            return Err(());
        }
        val = val.checked_mul(10).ok_or(())?;
        val = val.checked_add((b - b'0') as i128).ok_or(())?;
        i += 1;
    }
    if neg {
        val = -val;
    }
    Ok(val)
}
