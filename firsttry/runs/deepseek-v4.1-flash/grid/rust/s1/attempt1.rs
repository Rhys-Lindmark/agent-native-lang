use std::io::{self, Read};

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        println!("ERR");
        return;
    }

    // Parse first line: R C
    let mut lines = input.split('\n');
    // Handle possible \r\n line endings
    let first_line = match lines.next() {
        Some(l) => l.trim_end_matches('\r'),
        None => { println!("ERR"); return; }
    };

    let mut parts = first_line.split(' ');
    let r_str = match parts.next() { Some(s) => s, None => { println!("ERR"); return; } };
    let c_str = match parts.next() { Some(s) => s, None => { println!("ERR"); return; } };
    if parts.next().is_some() { println!("ERR"); return; }

    let r: usize = match r_str.parse() { Ok(v) => v, Err(_) => { println!("ERR"); return; } };
    let c: usize = match c_str.parse() { Ok(v) => v, Err(_) => { println!("ERR"); return; } };
    if r < 1 || r > 300 || c < 1 || c > 300 { println!("ERR"); return; }

    // Collect remaining lines (preserve empty ones). We need at least R lines.
    let rest: Vec<&str> = lines.collect();
    if rest.len() < r {
        println!("ERR");
        return;
    }

    let mut grid: Vec<Vec<u8>> = Vec::with_capacity(r);
    let mut start: Option<(usize, usize)> = None;
    let mut end: Option<(usize, usize)> = None;

    for i in 0..r {
        let line = rest[i].trim_end_matches('\r');
        if line.len() != c {
            println!("ERR");
            return;
        }
        let mut row = Vec::with_capacity(c);
        for (j, ch) in line.bytes().enumerate() {
            match ch {
                b'.' => row.push(b'.'),
                b'#' => row.push(b'#'),
                b'S' => {
                    if start.is_some() { println!("ERR"); return; }
                    start = Some((i, j));
                    row.push(b'S');
                }
                b'E' => {
                    if end.is_some() { println!("ERR"); return; }
                    end = Some((i, j));
                    row.push(b'E');
                }
                _ => { println!("ERR"); return; }
            }
        }
        grid.push(row);
    }

    let (sr, sc) = match start { Some(v) => v, None => { println!("ERR"); return; } };
    let (er, ec) = match end { Some(v) => v, None => { println!("ERR"); return; } };

    // BFS
    let mut dist = vec![vec![-1i32; c]; r];
    let mut queue: std::collections::VecDeque<(usize, usize)> = std::collections::VecDeque::new();
    dist[sr][sc] = 0;
    queue.push_back((sr, sc));

    let dirs: [(isize, isize); 4] = [(-1, 0), (1, 0), (0, -1), (0, 1)];

    while let Some((cr, cc)) = queue.pop_front() {
        if cr == er && cc == ec {
            break;
        }
        let d = dist[cr][cc];
        for &(dr, dc) in &dirs {
            let nr = cr as isize + dr;
            let nc = cc as isize + dc;
            if nr < 0 || nc < 0 { continue; }
            let nr = nr as usize;
            let nc = nc as usize;
            if nr >= r || nc >= c { continue; }
            if grid[nr][nc] == b'#' { continue; }
            if dist[nr][nc] != -1 { continue; }
            dist[nr][nc] = d + 1;
            queue.push_back((nr, nc));
        }
    }

    println!("{}", dist[er][ec]);
}
