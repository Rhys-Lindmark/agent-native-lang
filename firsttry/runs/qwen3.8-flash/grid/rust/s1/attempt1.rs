use std::io::{self, Read, Write};
use std::collections::VecDeque;

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Parse the first line for R and C
    let mut lines = input.lines();
    let first_line = match lines.next() {
        Some(l) => l,
        None => {
            println!("ERR");
            return;
        }
    };

    let parts: Vec<&str> = first_line.split_whitespace().collect();
    if parts.len() != 2 {
        println!("ERR");
        return;
    }

    let r: usize = match parts[0].parse() {
        Ok(v) => v,
        Err(_) => {
            println!("ERR");
            return;
        }
    };
    let c: usize = match parts[1].parse() {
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

    // We need exactly R rows after the first line.
    // The problem says "ignore anything after the R-th row", so we only care about the next R lines.
    // But we must ensure those R lines exist and are valid.

    let mut grid: Vec<Vec<char>> = Vec::with_capacity(r);
    let mut start_pos: Option<(usize, usize)> = None;
    let mut end_pos: Option<(usize, usize)> = None;
    let mut s_count = 0;
    let mut e_count = 0;

    for i in 0..r {
        let line = match lines.next() {
            Some(l) => l,
            None => {
                println!("ERR");
                return;
            }
        };

        // Check length of the line (in characters, not bytes)
        let chars: Vec<char> = line.chars().collect();
        if chars.len() != c {
            println!("ERR");
            return;
        }

        let mut row = Vec::with_capacity(c);
        for j in 0..c {
            let ch = chars[j];
            if ch != '.' && ch != '#' && ch != 'S' && ch != 'E' {
                println!("ERR");
                return;
            }
            if ch == 'S' {
                s_count += 1;
                start_pos = Some((i, j));
            } else if ch == 'E' {
                e_count += 1;
                end_pos = Some((i, j));
            }
            row.push(ch);
        }
        grid.push(row);
    }

    if s_count != 1 || e_count != 1 {
        println!("ERR");
        return;
    }

    let (sr, sc) = start_pos.unwrap();
    let (er, ec) = end_pos.unwrap();

    // BFS to find shortest path
    let mut dist = vec![vec![-1i32; c]; r];
    let mut queue = VecDeque::new();

    dist[sr][sc] = 0;
    queue.push_back((sr, sc));

    let directions = [(0i32, 1i32), (0i32, -1i32), (1i32, 0i32), (-1i32, 0i32)];

    while let Some((cr, cc)) = queue.pop_front() {
        let current_dist = dist[cr][cc];
        if cr == er && cc == ec {
            break;
        }
        for &(dr, dc) in &directions {
            let nr = cr as i32 + dr;
            let nc = cc as i32 + dc;
            if nr >= 0 && nr < r as i32 && nc >= 0 && nc < c as i32 {
                let nru = nr as usize;
                let ncu = nc as usize;
                if grid[nru][ncu] != '#' && dist[nru][ncu] == -1 {
                    dist[nru][ncu] = current_dist + 1;
                    queue.push_back((nru, ncu));
                }
            }
        }
    }

    let result = dist[er][ec];
    println!("{}", result);
}
