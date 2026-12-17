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

    // Split into lines.
    // If the input ends with a newline, split produces an extra empty string at the end.
    // We should remove that trailing empty string if it exists due to the final newline,
    // because "line" usually implies content up to the newline character.
    // However, if there are multiple newlines at the end, e.g., "4\n\n", 
    // split gives ["4", "", ""]. The last "" is artifact of final \n? 
    // Let's trace: "4\n".split('\n') -> ["4", ""]. 
    // "4\n\n".split('\n') -> ["4", "", ""].
    // The problem says "A line is either empty...".
    // Usually, text files don't have a phantom line after the last newline.
    // So if input ends with \n, we drop the last element which is "".
    
    let lines: string[];
    if (input.length === 0) {
        lines = [];
    } else {
        lines = input.split('\n');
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

        // Empty lines are skipped (but counted in line numbers)
        if (line === '') {
            continue;
        }

        // Check validity: optional '-' followed by one or more digits
        if (!/^-?\d+$/.test(line)) {
            hasInvalid = true;
            invalidLineNum = lineNum;
            break;
        }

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
