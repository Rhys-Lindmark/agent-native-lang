use std::collections::VecDeque;
use std::io::{self, Read};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let lines: Vec<&str> = input.lines().collect();
    if lines.is_empty() {
        println!("ERR");
        return;
    }

    let first_line = lines[0];
    let mut parts = first_line.split_whitespace();
    let r = match parts.next() {
        Some(s) => s,
        None => {
            println!("ERR");
            return;
        }
    };
    let c = match parts.next() {
        Some(s) => s,
        None => {
            println!("ERR");
            return;
        }
    };

    let r: usize = match r.parse() {
        Ok(num) => num,
        Err(_) => {
            println!("ERR");
            return;
        }
    };
    let c: usize = match c.parse() {
        Ok(num) => num,
        Err(_) => {
            println!("ERR");
            return;
        }
    };

    if r < 1 || r > 300 || c < 1 || c > 300 || lines.len() < r + 1 {
        println!("ERR");
        return;
    }

    let mut grid = Vec::with_capacity(r);
    let mut start = None;
    let mut end = None;

    for i in 1..=r {
        if i >= lines.len() {
            println!("ERR");
            return;
        }
        let line = lines[i];
        if line.len() != c {
            println!("ERR");
            return;
        }

        let mut row = Vec::with_capacity(c);
        for (j, ch) in line.chars().enumerate() {
            match ch {
                '.' | '#' | 'S' | 'E' => row.push(ch),
                _ => {
                    println!("ERR");
                    return;
                }
            }
            if ch == 'S' {
                if start.is_some() {
                    println!("ERR");
                    return;
                }
                start = Some((i - 1, j)); // This is correct - grid is 0-indexed
            } else if ch == 'E' {
                if end.is_some() {
                    println!("ERR");
                    return;
                }
                end = Some((i - 1, j)); // This is correct - grid is 0-indexed
            }
        }
        grid.push(row);
    }

    let (start_r, start_c) = match start {
        Some(pos) => pos,
        None => {
            println!("ERR");
            return;
        }
    };
    let (end_r, end_c) = match end {
        Some(pos) => pos,
        None => {
            println!("ERR");
            return;
        }
    };

    let mut visited = vec![vec![false; c]; r];
    let mut queue = VecDeque::new();
    queue.push_back((start_r, start_c, 0));
    visited[start_r][start_c] = true;

    let directions = [(-1, 0), (1, 0), (0, -1), (0, 1)];

    while let Some((r, c, dist)) = queue.pop_front() {
        if r == end_r && c == end_c {
            println!("{}", dist);
            return;
        }

        for (dr, dc) in directions.iter() {
            let nr = r as isize + dr;
            let nc = c as isize + dc;
            if nr >= 0 && nr < r as isize && nc >= 0 && nc < c as isize {
                let nr = nr as usize;
                let nc = nc as usize;
                if !visited[nr][nc] && grid[nr][nc] != '#' {
                    visited[nr][nc] = true;
                    queue.push_back((nr, nc, dist + 1));
                }
            }
        }
    }

    println!("-1");
}
