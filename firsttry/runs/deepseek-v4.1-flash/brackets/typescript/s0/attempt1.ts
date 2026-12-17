import * as fs from "node:fs";

const PAIRS: Record<string, string> = {
	")": "(",
	"]": "[",
	"}": "{",
	">": "<",
};
const OPENERS: Record<string, true> = {
	"(": true,
	"[": true,
	"{": true,
	"<": true,
};

function processLine(line: string): string {
	const stack: { ch: string; col: number }[] = [];
	let maxDepth = 0;

	for (let i = 0; i < line.length; i++) {
		const ch = line[i];
		const col = i + 1;
		if (OPENERS[ch] === true) {
			stack.push({ ch, col });
			if (stack.length > maxDepth) maxDepth = stack.length;
		} else if (PAIRS[ch] !== undefined) {
			const top = stack.pop();
			if (top === undefined || top.ch !== PAIRS[ch]) {
				return `ERR ${col}`;
			}
		}
	}

	if (stack.length > 0) {
		return `ERR ${stack[stack.length - 1].col}`;
	}

	return `OK ${maxDepth}`;
}

const input = fs.readFileSync(0, "utf8");
const lines = input.split("\n");
const out: string[] = [];

for (let i = 0; i < lines.length; i++) {
	let line = lines[i];
	// Strip a trailing \r if present (CRLF input).
	if (line.endsWith("\r")) line = line.slice(0, -1);
	if (line.length === 0) continue;
	out.push(processLine(line));
}

process.stdout.write(out.join("\n") + (out.length > 0 ? "\n" : ""));
process.exit(0);
