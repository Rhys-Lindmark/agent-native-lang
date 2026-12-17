use std::collections::VecDeque;
use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines();

    // Read dimensions
    let first_line = match lines.next() {
        Some(Ok(l)) => l,
        _ => {
            println!("ERR");
            return;
        }
    };

    let dims: Vec<usize> = first_line
        .split_whitespace()
        .filter_map(|s| s.parse().ok())
        .collect();

    if dims.len() != 2 {
        println!("ERR");
        return;
    }

    let r = dims[0];
    let c = dims[1];

    let mut grid = Vec::with_capacity(r);
    let mut start_pos = None;
    let mut end_pos = None;
    let mut s_count = 0;
    let mut e_count = 0;

    for _ in 0..r {
        match lines.next() {
            Some(Ok(line)) => {
                if line.len() != c {
                    println!("ERR");
                    return;
                }
                let mut row = Vec::with_capacity(c);
                for ch in line.chars() {
                    match ch {
                        '.' => row.push(0), // open
                        '#' => row.push(1), // wall
                        'S' => {
                            row.push(0);
                            s_count += 1;
                            start_pos = Some((grid.len(), row.len() - 1));
                        }
                        'E' => {
                            row.push(0);
                            e_count += 1;
                            end_pos = Some((grid.len(), row.len() - 1));
                        }
                        _ => {
                            println!("ERR");
                            return;
                        }
                    }
                }
                grid.push(row);
            }
            _ => {
                println!("ERR");
                return;
            }
        }
    }

    if s_count != 1 || e_count != 1 {
        println!("ERR");
        return;
    }

    let start = start_pos.unwrap();
    let end = end_pos.unwrap();

    // BFS for shortest path
    let mut dist = vec![vec![-1isize; c]; r];
    let mut queue = VecDeque::new();

    dist[start.0][start.1] = 0;
    queue.push_back(start);

    let dr = [-1, 1, 0, 0];
    let dc = [0, 0, -1, 1];

    while let Some((curr_r, curr_c)) = queue.pop_front() {
        if (curr_r, curr_c) == end {
            println!("{}", dist[curr_r][curr_c]);
            return;
        }

        for i in 0..4 {
            let nr = curr_r as isize + dr[i];
            let nc = curr_c as isize + dc[i];

            if nr >= 0 && nr < r as isize && nc >= 0 && nc < c as isize {
                let nr = nr as usize;
                let nc = nc as usize;
                if grid[nr][nc] == 0 && dist[nr][nc] == -1 {
                    dist[nr][nc] = dist[curr_r][curr_c] + 1;
                    queue.push_back((nr, nc));
                }
            }
        }
    }

    println!("-1");
}
