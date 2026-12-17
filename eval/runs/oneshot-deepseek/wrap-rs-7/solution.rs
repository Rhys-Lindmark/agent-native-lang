use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        print!("ERR");
        return;
    }

    // Split first line from the rest
    let (first_line, rest) = match input.find('\n') {
        Some(pos) => (&input[..pos], &input[pos + 1..]),
        None => (input.as_str(), ""),
    };

    // Validate width: decimal integer 1..=200, no sign, no leading zero
    let width_str = first_line.trim_end_matches('\r');
    if !is_valid_width(width_str) {
        print!("ERR");
        return;
    }
    let width: usize = width_str.parse().unwrap();

    // Tokenize rest into paragraphs of words
    let mut paragraphs: Vec<Vec<&str>> = Vec::new();
    let mut current_paragraph: Vec<&str> = Vec::new();

    for line in rest.split('\n') {
        let line = line.trim_end_matches('\r');
        let mut has_word = false;
        for word in line.split(|c| c == ' ' || c == '\n') {
            if !word.is_empty() {
                has_word = true;
                current_paragraph.push(word);
            }
        }
        if !has_word {
            if !current_paragraph.is_empty() {
                paragraphs.push(std::mem::take(&mut current_paragraph));
            }
        }
    }
    if !current_paragraph.is_empty() {
        paragraphs.push(current_paragraph);
    }

    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    for (pi, para) in paragraphs.iter().enumerate() {
        if pi > 0 {
            let _ = out.write_all(b"\n");
        }
        wrap_paragraph(para, width, &mut out);
    }
}

fn is_valid_width(s: &str) -> bool {
    if s.is_empty() {
        return false;
    }
    let bytes = s.as_bytes();
    if bytes[0] == b'0' {
        // No leading zero allowed; "0" itself also invalid since range starts at 1
        return false;
    }
    if !bytes.iter().all(|b| b.is_ascii_digit()) {
        return false;
    }
    match s.parse::<u32>() {
        Ok(n) => (1..=200).contains(&n),
        Err(_) => false,
    }
}

fn wrap_paragraph(para: &[&str], width: usize, out: &mut impl Write) {
    let mut line: Vec<u8> = Vec::new();
    let mut line_len: usize = 0;

    for &word in para {
        let wlen = word.len();
        if wlen > width {
            // Flush current line if non-empty
            if line_len > 0 {
                line.push(b'\n');
                let _ = out.write_all(&line);
                line.clear();
                line_len = 0;
            }
            // Cut word into pieces of exactly `width`
            let bytes = word.as_bytes();
            let mut i = 0;
            while i + width <= wlen {
                let _ = out.write_all(&bytes[i..i + width]);
                let _ = out.write_all(b"\n");
                i += width;
            }
            let rem = wlen - i;
            if rem > 0 {
                line.extend_from_slice(&bytes[i..]);
                line_len = rem;
            }
        } else {
            if line_len == 0 {
                line.extend_from_slice(word.as_bytes());
                line_len = wlen;
            } else if line_len + 1 + wlen <= width {
                line.push(b' ');
                line.extend_from_slice(word.as_bytes());
                line_len += 1 + wlen;
            } else {
                line.push(b'\n');
                let _ = out.write_all(&line);
                line.clear();
                line.extend_from_slice(word.as_bytes());
                line_len = wlen;
            }
        }
    }

    if line_len > 0 {
        line.push(b'\n');
        let _ = out.write_all(&line);
    }
}
