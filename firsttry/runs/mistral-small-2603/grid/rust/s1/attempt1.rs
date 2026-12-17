use std::collections::VecDeque;
use std::io::{self, Read};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let mut lines = input.lines();
    let first_line = match lines.next() {
        Some(line) => line,
        None => {
            println!("ERR");
            return;
        }
    };

    let mut parts = first_line.split_whitespace();
    let (r_str, c_str) = match (parts.next(), parts.next()) {
        (Some(r), Some(c)) => (r, c),
        _ => {
            println!("ERR");
            return;
        }
    };

    let r: usize = match r_str.parse() {
        Ok(n) => n,
        Err(_) => {
            println!("ERR");
            return;
        }
    };
    let c: usize = match c_str.parse() {
        Ok(n) => n,
        Err(_) => {
            println!("ERR");
            return;
        }
    };

    if r == 0 || c == 0 || r > 300 || c > 300 {
        println!("ERR");
        return;
    }

    let mut start = None;
    let mut end = None;
    let mut grid = Vec::with_capacity(r);

    for i in 0..r {
        let line = match lines.next() {
            Some(line) => line,
            None => {
                println!("ERR");
                return;
            }
        };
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
                start = Some((i, j));
            } else if ch == 'E' {
                if end.is_some() {
                    println!("ERR");
                    return;
                }
                end = Some((i, j));
            }
        }
        grid.push(row);
    }

    let (start_i, start_j) = match start {
        Some(pos) => pos,
        None => {
            println!("ERR");
            return;
        }
    };
    let (end_i, end_j) = match end {
        Some(pos) => pos,
        None => {
            println!("ERR");
            return;
        }
    };

    let mut dist = vec![vec![-1i32; c]; r];
    dist[start_i][start_j] = 0;

    let mut queue = VecDeque::new();
    queue.push_back((start_i, start_j));

    let dx = [0, 0, 1, -1];
    let dy = [1, -1, 0, 0];

    while let Some((x, y)) = queue.pop_front() {
        for d in 0..4 {
            let nx = x as i32 + dx[d];
            let ny = y as i32 + dy[d];
            if nx >= 0 && (nx as usize) < r && ny >= 0 && (ny as usize) < c {
                let nx = nx as usize;
                let ny = ny as usize;
                if grid[nx][ny] != '#' && dist[nx][ny] == -1 {
                    dist[nx][ny] = dist[x][y] + 1;
                    queue.push_back((nx, ny));
                }
            }
        }
    }

    println!("{}", dist[end_i][end_j]);
}
