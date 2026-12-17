import * as fs from "node:fs";

function gcd(a: number, b: number): number {
    a = Math.abs(a);
    b = Math.abs(b);
    while (b !== 0) {
        const t = a % b;
        a = b;
        b = t;
    }
    return a;
}

function main(): void {
    const data = fs.readFileSync(0, "utf8");
    const lines: string[] = data.split("\n");
    // If data ends with newline, the last element is an empty string that
    // doesn't correspond to a real line. Remove it.
    if (lines.length > 0 && lines[lines.length - 1] === "") {
        lines.pop();
    }

    const validPattern = /^-?[0-9]+$/;
    const values: number[] = [];

    for (let i = 0; i < lines.length; i++) {
        const line = lines[i];
        if (line === "") {
            continue;
        }
        if (!validPattern.test(line)) {
            process.stdout.write("ERR " + (i + 1) + "\n");
            return;
        }
        // Parse manually to avoid precision issues and to check range.
        let neg = false;
        let idx = 0;
        if (line[0] === "-") {
            neg = true;
            idx = 1;
        }
        let val = 0;
        let overflow = false;
        for (; idx < line.length; idx++) {
            const d = line.charCodeAt(idx) - 48;
            val = val * 10 + d;
            if (val > 1000000000) {
                overflow = true;
                break;
            }
        }
        if (overflow) {
            process.stdout.write("ERR " + (i + 1) + "\n");
            return;
        }
        if (neg) {
            val = -val;
        }
        values.push(val);
    }

    if (values.length === 0) {
        process.stdout.write("EMPTY\n");
        return;
    }

    let sum = 0;
    let min = values[0];
    let max = values[0];
    for (const v of values) {
        sum += v;
        if (v < min) min = v;
        if (v > max) max = v;
    }

    const sorted = values.slice().sort((a, b) => a - b);
    const median = sorted[Math.floor((sorted.length - 1) / 2)];

    const count = values.length;
    let p = sum;
    let q = count;
    const g = gcd(p, q);
    p = p / g;
    q = q / g;
    if (q < 0) {
        p = -p;
        q = -q;
    }

    process.stdout.write("sum " + sum + "\n");
    process.stdout.write("min " + min + " max " + max + "\n");
    process.stdout.write("median " + median + "\n");
    process.stdout.write("mean " + p + "/" + q + "\n");
}

main();
