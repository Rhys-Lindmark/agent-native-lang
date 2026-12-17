import * as fs from 'fs';

function gcd(a: number, b: number): number {
    a = Math.abs(a);
    b = Math.abs(b);
    while (b !== 0) {
        const t = b;
        b = a % b;
        a = t;
    }
    return a === 0 ? 1 : a;
}

function main(): void {
    let input: string;
    try {
        input = fs.readFileSync(0, 'utf8');
    } catch {
        input = '';
    }

    // Split into lines. If the last line lacks a newline, split still includes it.
    // We need to handle the case where input is empty or ends with newline properly.
    // String.split('\n') on "a\n" gives ["a", ""], on "a" gives ["a"].
    // The problem says "last line may lack its newline".
    // Empty lines are skipped for value parsing but counted for line numbering.
    
    let lines: string[];
    if (input.length === 0) {
        lines = [];
    } else {
        lines = input.split('\n');
        // If the input ended with a newline, the last element of split will be an empty string.
        // That represents an empty line at the end? Or just the terminator?
        // Usually, text files ending in \n have the last \n as terminator, not creating an extra empty line 
        // unless there was content before it followed by another \n.
        // However, standard behavior for "lines" in such problems:
        // "3\n-1\n\n4\n" -> lines: "3", "-1", "", "4". The trailing \n doesn't add an empty line usually in mental model,
        // but split('\n') does.
        // Let's check: "4\n".split('\n') -> ["4", ""]. Is the second "" a line?
        // If the file ends with newline, typically we don't count the part after the last newline as a line unless it's non-empty?
        // But the spec says "A line is either empty...". And "counting every line including empty ones".
        // If I have "1\n", is that one line "1" or two lines "1" and ""?
        // Standard Unix tools treat "1\n" as one line.
        // So if the last element of split is "" and the original string ended with "\n", we should remove that last empty element?
        // Wait, if the input is "1\n\n", split gives ["1", "", ""]. Lines: "1", "". Two lines.
        // If input is "1", split gives ["1"]. One line.
        // If input is "1\n", split gives ["1", ""]. If we keep both, we have 2 lines. But logically it's 1 line.
        // So: if the last character of input is '\n', we discard the final empty string resulting from split.
        
        if (lines.length > 0 && lines[lines.length - 1] === '' && input.endsWith('\n')) {
            lines.pop();
        }
    }

    const integers: number[] = [];
    let hasInvalid = false;
    let invalidLineNum = 0;

    for (let i = 0; i < lines.length; i++) {
        const lineNum = i + 1;
        const line = lines[i];

        // Check validity
        // Pattern: optional '-' followed by one or more digits. No spaces.
        // Regex: ^-?\d+$
        // But we also need range check: -1e9 <= v <= 1e9
        
        if (!/^-?\d+$/.test(line)) {
            hasInvalid = true;
            invalidLineNum = lineNum;
            break;
        }

        // Parse value
        // Note: leading zeros allowed. parseInt handles them.
        // But we must ensure no overflow issues during parse? JS numbers are doubles, safe up to 2^53.
        // Range is +/- 1e9, well within safe integer range.
        
        const val = parseInt(line, 10);
        
        if (val < -1000000000 || val > 1000000000) {
            hasInvalid = true;
            invalidLineNum = lineNum;
            break;
        }

        integers.push(val);
    }

    if (hasInvalid) {
        console.log(`ERR ${invalidLineNum}`);
        return;
    }

    if (integers.length === 0) {
        console.log('EMPTY');
        return;
    }

    const n = integers.length;
    
    // Sum
    let sum = 0;
    for (const v of integers) {
        sum += v;
    }

    // Min/Max
    let min = integers[0];
    let max = integers[0];
    for (const v of integers) {
        if (v < min) min = v;
        if (v > max) max = v;
    }

    // Median
    const sorted = [...integers].sort((a, b) => a - b);
    const medianIndex = Math.floor((n - 1) / 2);
    const median = sorted[medianIndex];

    // Mean as reduced fraction p/q
    // sum / n
    // Reduce by GCD(|sum|, n)
    const g = gcd(sum, n);
    let p = sum / g;
    let q = n / g;

    // Ensure sign is on numerator and denominator is positive
    if (q < 0) {
        p = -p;
        q = -q;
    }

    console.log(`sum ${sum}`);
    console.log(`min ${min} max ${max}`);
    console.log(`median ${median}`);
    console.log(`mean ${p}/${q}`);
}

main();
