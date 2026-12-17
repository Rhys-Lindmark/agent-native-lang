use std::io::{self, Read};
use std::collections::VecDeque;

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        return;
    }

    let mut lines = input.lines();
    
    // Read R and C
    let first_line = match lines.next() {
        Some(l) => l,
        None => {
            // Even empty input is technically a failure to find R C
            return; 
        }
    };

    let dims: Vec<&str> = first_line.split_whitespace().collect();
    if dims.len() != 2 {
        println!("ERR");
        return;
    }

    let r: usize = match dims[0].parse() {
        Ok(n) => n,
        Err(_) => { println!("ERR"); return; }
    };
    let c: usize = match dims[1].parse() {
        Ok(n) => n,
        Err(_) => { println!("ERR"); return; }
    };

    let mut grid = Vec::with_capacity(r);
    let mut start_pos = None;
    let mut end_pos = None;
    let mut s_count = 0;
    let mut e_count = 0;

    for _ in 0..r {
        match lines.next() {
            Some(line) => {
                if line.len() != c {
                    println!("ERR");
                    return;
                }
                let mut row = Vec::with_capacity(c);
                for (col_idx, ch) in line.chars().enumerate() {
                    match ch {
                        '.' => row.push('.'),
                        '#' => row.push('#'),
                        'S' => {
                            row.push('S');
                            start_pos = Some((grid.len(), col_idx));
                            s_count += 1;
                        }
                        'E' => {
                            row.push('E');
                            end_pos = Some((grid.len(), col_idx));
                            e_count += 1;
                        }
                        _ => {
                            println!("ERR");
                            return;
                        }
                    }
                }
                grid.push(row);
            }
            None => {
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
                if grid[nr][nc] != '#' && dist[nr][nc] == -1 {
                    dist[nr][nc] = dist[curr_r][curr_c] + 1;
                    queue.push_back((nr, nc));
                }
            }
        }
    }

    println!("-1");
}
