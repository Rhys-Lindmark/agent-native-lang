import * as fs from 'fs';

function main(): void {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split('\n');

    // Remove the last element if it's empty due to trailing newline
    // But we need to be careful: "The last line may lack its newline."
    // split('\n') on "1\n2" gives ["1", "2"]
    // split('\n') on "1\n2\n" gives ["1", "2", ""]
    // We should treat a trailing empty string from split as not a real line if the input ends with \n?
    // Actually, let's think about line counting.
    // If input is "3\n-1\n\n4\n", lines are ["3", "-1", "", "4", ""].
    // The problem says: "A line is either empty (skip it) or exactly an optional '-' followed by one or more decimal digits..."
    // And: "ERR <n>, where n is the 1-based number of the first invalid line, counting every line including empty ones."
    
    // How does split work?
    // "a\nb".split("\n") -> ["a", "b"]
    // "a\nb\n".split("\n") -> ["a", "b", ""]
    // "a\nb".split("\n") has 2 lines. Line 1: "a", Line 2: "b".
    // "a\nb\n".split("\n") has 3 elements. Line 1: "a", Line 2: "b", Line 3: "".
    // Is the final empty string considered a line? 
    // Typically, text files end with a newline. A file "a\nb\n" has two lines.
    // However, the spec says "counting every line including empty ones".
    // Let's look at example:
    // Input:
    // 3
    // -1
    //
    // 4
    // This implies there is an empty line between -1 and 4.
    // If the input string is "3\n-1\n\n4\n", split gives ["3", "-1", "", "4", ""].
    // Lines:
    // 1: "3" -> valid int
    // 2: "-1" -> valid int
    // 3: "" -> empty, skip
    // 4: "4" -> valid int
    // 5: "" -> empty, skip? Or is this not a line?
    
    // Usually, in competitive programming, if the input ends with a newline, the trailing empty string from split is often ignored or treated carefully.
    // Let's assume standard behavior: each segment separated by \n is a line, but if the very last segment is empty AND the original string ended with \n, it might represent the terminator rather than an extra empty line.
    // However, the problem states "The last line may lack its newline."
    // If input is "1", lines = ["1"]. Count 1.
    // If input is "1\n", lines = ["1", ""]. Count 2? Or 1?
    // Let's re-read carefully: "Read integers, one per line... At most 100000 lines."
    // "ERR <n> ... counting every line including empty ones."
    
    // Let's try to infer from typical IO patterns.
    // If I have a file with content "1\n2\n", `wc -l` says 2.
    // If I have "1\n2", `wc -l` says 1 (no trailing newline).
    // Splitting "1\n2\n" by "\n" gives ["1", "2", ""].
    // Splitting "1\n2" by "\n" gives ["1", "2"].
    
    // If we treat the last empty string from a trailing newline as NOT a line, then:
    // Case A: Input "1\n2\n". Lines processed: "1", "2". Total 2 lines.
    // Case B: Input "1\n2". Lines processed: "1", "2". Total 2 lines.
    // This seems consistent.
    
    // What about "1\n\n2"?
    // Split: ["1", "", "2"].
    // If no trailing newline, all are lines.
    // Line 1: "1"
    // Line 2: "" (empty, skipped for value, but counted for error index)
    // Line 3: "2"
    
    // What about "1\n\n2\n"?
    // Split: ["1", "", "2", ""].
    // If we drop the last empty string caused by trailing newline:
    // Lines: "1", "", "2".
    // Line 1: "1"
    // Line 2: ""
    // Line 3: "2"
    
    // So strategy: Split by '\n'. If the resulting array has length > 0 and the last element is '' AND the original input ends with '\n', remove the last element.
    // Wait, what if the input IS just "\n"?
    // Input "\n". Ends with \n. Split: ["", ""]. Remove last -> [""].
    // Line 1: "". Empty. Skipped. No integers. Output EMPTY.
    
    // What if input is ""?
    // Input "". Does not end with \n. Split: [""].
    // Line 1: "". Empty. Skipped. Output EMPTY.
    
    // Let's verify "at most 100000 lines".
    
    let processedLines = lines;
    if (processedLines.length > 0 && processedLines[processedLines.length - 1] === '' && input.endsWith('\n')) {
        processedLines = processedLines.slice(0, -1);
    }

    const numbers: number[] = [];
    
    for (let i = 0; i < processedLines.length; i++) {
        const lineNum = i + 1;
        const line = processedLines[i];
        
        // Check if line is empty
        if (line === '') {
            continue;
        }
        
        // Validate format: optional '-', one or more digits, no other chars
        // Regex: ^-?\d+$
        if (!/^-?\d+$/.test(line)) {
            console.log(`ERR ${lineNum}`);
            return;
        }
        
        const val = parseInt(line, 10);
        
        // Check range
        if (val < -1000000000 || val > 1000000000) {
            console.log(`ERR ${lineNum}`);
            return;
        }
        
        numbers.push(val);
    }
    
    if (numbers.length === 0) {
        console.log('EMPTY');
        return;
    }
    
    const count = numbers.length;
    const sum = numbers.reduce((a, b) => a + b, 0);
    
    const sorted = [...numbers].sort((a, b) => a - b);
    const min = sorted[0];
    const max = sorted[count - 1];
    
    // Median: lower median. Index (count - 1) / 2 using integer division.
    // In JS, Math.floor((count - 1) / 2) or simply (count - 1) >> 1 for non-negative ints.
    const medianIndex = Math.floor((count - 1) / 2);
    const median = sorted[medianIndex];
    
    // Mean as reduced fraction p/q
    // mean = sum / count
    // We need to reduce sum/count to lowest terms.
    // gcd(|sum|, count)
    
    function gcd(a: number, b: number): number {
        a = Math.abs(a);
        b = Math.abs(b);
        while (b !== 0) {
            let t = b;
            b = a % b;
            a = t;
        }
        return a;
    }
    
    let p = sum;
    let q = count;
    
    if (p === 0) {
        p = 0;
        q = 1;
    } else {
        const g = gcd(p, q);
        p = p / g;
        q = q / g;
        
        // Ensure q >= 1
        if (q < 0) {
            p = -p;
            q = -q;
        }
    }
    
    console.log(`sum ${sum}`);
    console.log(`min ${min} max ${max}`);
    console.log(`median ${median}`);
    console.log(`mean ${p}/${q}`);
}

main();
