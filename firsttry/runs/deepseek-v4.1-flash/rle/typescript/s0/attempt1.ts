import * as fs from "fs";

function encode(s: string): string {
    let out = "";
    let i = 0;
    while (i < s.length) {
        const c = s[i];
        let j = i + 1;
        while (j < s.length && s[j] === c) j++;
        out += (j - i).toString() + c;
        i = j;
    }
    return out;
}

function decode(s: string): string | null {
    let out = "";
    let i = 0;
    while (i < s.length) {
        const start = i;
        while (i < s.length && s[i] >= "0" && s[i] <= "9") i++;
        if (i === start) return null;
        const digits = s.slice(start, i);
        if (digits.length > 1 && digits[0] === "0") return null;
        const count = parseInt(digits, 10);
        if (count < 1) return null;
        if (i >= s.length) return null;
        const c = s[i];
        if (!((c >= "A" && c <= "Z") || (c >= "a" && c <= "z"))) return null;
        i++;
        out += c.repeat(count);
    }
    return out;
}

const input = fs.readFileSync(0, "utf8");
const lines = input.split("\n");
const outputs: string[] = [];

for (const rawLine of lines) {
    const line = rawLine.endsWith("\r") ? rawLine.slice(0, -1) : rawLine;
    if (line.length === 0) continue;
    const cmd = line[0];
    const rest = line.length >= 2 ? line.slice(2) : "";
    if (line.length < 2 || line[1] !== " ") continue;
    if (cmd === "E") {
        outputs.push(encode(rest));
    } else if (cmd === "D") {
        const r = decode(rest);
        outputs.push(r === null ? "ERR" : r);
    } else {
        outputs.push("ERR");
    }
}

fs.writeFileSync(1, outputs.join("\n") + (outputs.length > 0 ? "\n" : ""));
