use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        println!("ERR");
        return;
    }

    let mut lines = input.split('\n');
    let first = match lines.next() {
        Some(s) => s.trim_end_matches('\r'),
        None => {
            println!("ERR");
            return;
        }
    };

    let mut parts = first.split(' ');
    let r_str = parts.next();
    let c_str = parts.next();
    if parts.next().is_some() {
        println!("ERR");
        return;
    }
    let (r_str, c_str) = match (r_str, c_str) {
        (Some(a), Some(b)) => (a, b),
        _ => {
            println!("ERR");
            return;
        }
    };
    let r: usize = match r_str.parse() {
        Ok(v) => v,
        Err(_) => {
            println!("ERR");
            return;
        }
    };
    let c: usize = match c_str.parse() {
        Ok(v) => v,
        Err(_) => {
            println!("ERR");
            return;
        }
    };
    if r < 1 || r > 300 || c < 1 || c > 300 {
        println!("ERR");
        return;
    }

    let mut grid: Vec<Vec<u8>> = Vec::with_capacity(r);
    for _ in 0..r {
        let line = match lines.next() {
            Some(s) => s.trim_end_matches('\r'),
            None => {
                println!("ERR");
                return;
            }
        };
        if line.len() != c {
            println!("ERR");
            return;
        }
        let bytes = line.as_bytes();
        for &b in bytes {
            if b != b'.' && b != b'#' && b != b'S' && b != b'E' {
                println!("ERR");
                return;
            }
        }
        grid.push(bytes.to_vec());
    }

    let mut s_count = 0;
    let mut e_count = 0;
    let mut start = (0usize, 0usize);
    let mut end = (0usize, 0usize);
    for i in 0..r {
        for j in 0..c {
            match grid[i][j] {
                b'S' => {
                    s_count += 1;
                    start = (i, j);
                }
                b'E' => {
                    e_count += 1;
                    end = (i, j);
                }
                _ => {}
            }
        }
    }
    if s_count != 1 || e_count != 1 {
        println!("ERR");
        return;
    }

    let mut dist = vec![vec![-1i32; c]; r];
    let mut queue: Vec<(usize, usize)> = Vec::with_capacity(r * c);
    let mut head = 0usize;
    dist[start.0][start.1] = 0;
    queue.push(start);

    let dirs: [(i32, i32); 4] = [(-1, 0), (1, 0), (0, -1), (0, 1)];

    while head < queue.len() {
        let (x, y) = queue[head];
        head += 1;
        if (x, y) == end {
            break;
        }
        let d = dist[x][y];
        for &(dx, dy) in dirs.iter() {
            let nx = x as i32 + dx;
            let ny = y as i32 + dy;
            if nx < 0 || ny < 0 || nx >= r as i32 || ny >= c as i32 {
                continue;
            }
            let nx = nx as usize;
            let ny = ny as usize;
            if grid[nx][ny] == b'#' {
                continue;
            }
            if dist[nx][ny] == -1 {
                dist[nx][ny] = d + 1;
                queue.push((nx, ny));
            }
        }
    }

    let ans = dist[end.0][end.1];
    let stdout = io::stdout();
    let mut out = stdout.lock();
    let _ = writeln!(out, "{}", ans);
}
