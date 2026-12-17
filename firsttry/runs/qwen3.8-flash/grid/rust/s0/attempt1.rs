use std::io::{self, Read, Write};
use std::collections::VecDeque;

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let lines: Vec<&str> = input.lines().collect();

    if lines.is_empty() {
        println!("ERR");
        return;
    }

    // Parse R and C from the first line
    let first_line = lines[0];
    let parts: Vec<&str> = first_line.split_whitespace().collect();
    if parts.len() != 2 {
        println!("ERR");
        return;
    }
    let r_str = parts[0];
    let c_str = parts[1];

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

    // We need exactly R rows after the first line
    if lines.len() < 1 + r {
        println!("ERR");
        return;
    }

    let grid_lines = &lines[1..1 + r];

    let mut start_pos: Option<(usize, usize)> = None;
    let mut end_pos: Option<(usize, usize)> = None;
    let mut s_count = 0;
    let mut e_count = 0;

    let mut grid: Vec<Vec<char>> = Vec::with_capacity(r);

    for (i, line) in grid_lines.iter().enumerate() {
        // Check length: must be exactly C characters
        if line.len() != c {
            println!("ERR");
            return;
        }

        let mut row = Vec::with_capacity(c);
        for (j, ch) in line.chars().enumerate() {
            if ch == '.' || ch == '#' || ch == 'S' || ch == 'E' {
                if ch == 'S' {
                    s_count += 1;
                    start_pos = Some((i, j));
                } else if ch == 'E' {
                    e_count += 1;
                    end_pos = Some((i, j));
                }
                row.push(ch);
            } else {
                println!("ERR");
                return;
            }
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
    let mut dist = vec![vec![-1i64; c]; r];
    let mut queue = VecDeque::new();

    dist[sr][sc] = 0;
    queue.push_back((sr, sc));

    let directions = [(0isize, -1isize), (0isize, 1isize), (-1isize, 0isize), (1isize, 0isize)];

    while let Some((cr, cc)) = queue.pop_front() {
        if cr == er && cc == ec {
            break;
        }

        let current_dist = dist[cr][cc];

        for &(dr, dc) in &directions {
            let nr = cr as isize + dr;
            let nc = cc as isize + dc;

            if nr >= 0 && nr < r as isize && nc >= 0 && nc < c as isize {
                let nr_usize = nr as usize;
                let nc_usize = nc as usize;

                if grid[nr_usize][nc_usize] != '#' && dist[nr_usize][nc_usize] == -1 {
                    dist[nr_usize][nc_usize] = current_dist + 1;
                    queue.push_back((nr_usize, nc_usize));
                }
            }
        }
    }

    let result = dist[er][ec];
    if result == -1 {
        println!("-1");
    } else {
        println!("{}", result);
    }
}
