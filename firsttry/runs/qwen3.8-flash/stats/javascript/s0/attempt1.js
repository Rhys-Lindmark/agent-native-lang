'use strict';

const fs = require('fs');

function gcd(a, b) {
    a = Math.abs(a);
    b = Math.abs(b);
    while (b) {
        [a, b] = [b, a % b];
    }
    return a || 1;
}

function main() {
    let input;
    try {
        input = fs.readFileSync(0, 'utf8');
    } catch (e) {
        console.log('EMPTY');
        process.exit(0);
    }

    // Split into lines. If input ends with newline, split will produce an empty last element.
    // We need to handle the case where the last line may lack its newline.
    // The spec says: "The last line may lack its newline."
    // And: "A line is either empty (skip it) or exactly an optional `-` followed by one or more decimal digits..."
    
    // Let's split by \n. Note that if the file ends with \n, the last element after split will be ''.
    // But we should consider each line as delimited by \n. The content of the last line is everything after the last \n.
    
    const lines = input.split('\n');
    
    // If the input is completely empty, lines might be [''] or [] depending on platform/behavior.
    // Actually, ''.split('\n') returns [''].
    // 'a\n'.split('\n') returns ['a', ''].
    // 'a'.split('\n') returns ['a'].
    
    // We need to determine which lines are actual data lines vs artifacts of trailing newline.
    // The problem states: "Read integers, one per line". 
    // A line is defined by what comes before a newline. If there's no newline at end, the last chunk is still a line.
    // However, standard text files often have a trailing newline. In that case, the final '' after split is NOT a line with content, but rather indicates the file ended with \n.
    // Wait, let's re-read carefully: "A line is either empty (skip it) or ... whose value v satisfies ..."
    // So an empty line (just a newline) is valid and skipped.
    // If the input ends with \n, then after splitting, the last element is ''. This corresponds to an empty line? Or does it correspond to nothing?
    // Consider input "3\n-1\n4\n". Lines are "3", "-1", "4", "". The "" is an empty line. It should be skipped.
    // Consider input "3\n-1\n4". Lines are "3", "-1", "4". No empty line at end.
    // Consider input "\n". Lines are "", "". First is empty line (skipped). Second... wait.
    // '\n'.split('\n') -> ['', '']. Both are empty lines. Skipped. Result EMPTY.
    // '3'.split('\n') -> ['3']. One integer.
    // '3\n'.split('\n') -> ['3', '']. One integer, one empty line (skipped).
    
    // So we just iterate through all elements in `lines`. Each element represents a line's content.
    // Empty string means empty line -> skip.
    
    const numbers = [];
    let errLine = -1;
    
    for (let i = 0; i < lines.length; i++) {
        const line = lines[i];
        
        // Check for invalid characters / format
        // Valid: empty, or /^-?\d+$/
        // Also must check range -1e9 <= v <= 1e9
        
        if (line === '') {
            continue; // Skip empty lines
        }
        
        // Validate format: optional minus, then one or more digits, no other chars
        if (!/^-?\d+$/.test(line)) {
            errLine = i + 1;
            break;
        }
        
        // Parse value
        // Using Number() might lose precision for very large numbers, but our constraint is +/- 1e9 which fits in double precisely.
        // However, leading zeros are allowed. parseInt handles them correctly.
        const val = parseInt(line, 10);
        
        // Check range
        if (val < -1000000000 || val > 1000000000) {
            errLine = i + 1;
            break;
        }
        
        numbers.push(val);
    }
    
    if (errLine !== -1) {
        console.log(`ERR ${errLine}`);
        process.exit(0);
    }
    
    if (numbers.length === 0) {
        console.log('EMPTY');
        process.exit(0);
    }
    
    // Compute statistics
    const sum = numbers.reduce((acc, n) => acc + n, 0);
    const min = Math.min(...numbers);
    const max = Math.max(...numbers);
    
    // Median: lower median
    const sorted = [...numbers].sort((a, b) => a - b);
    const count = sorted.length;
    const medianIndex = Math.floor((count - 1) / 2);
    const median = sorted[medianIndex];
    
    // Mean as reduced fraction
    // mean = sum / count
    // Reduce by gcd(|sum|, count)
    const g = gcd(sum, count);
    let p = sum / g;
    let q = count / g;
    
    // Ensure sign is on numerator, denominator positive
    if (q < 0) {
        p = -p;
        q = -q;
    }
    
    console.log(`sum ${sum}`);
    console.log(`min ${min} max ${max}`);
    console.log(`median ${median}`);
    console.log(`mean ${p}/${q}`);
    
    process.exit(0);
}

main();
