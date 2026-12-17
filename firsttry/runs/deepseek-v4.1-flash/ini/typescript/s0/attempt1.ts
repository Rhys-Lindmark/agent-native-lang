import * as fs from "fs";

function isValidName(name: string): boolean {
    if (name.length === 0) return false;
    for (let i = 0; i < name.length; i++) {
        const c = name[i];
        const ok =
            (c >= "A" && c <= "Z") ||
            (c >= "a" && c <= "z") ||
            (c >= "0" && c <= "9") ||
            c === "_" || c === "." || c === "-";
        if (!ok) return false;
    }
    return true;
}

function main(): void {
    const input = fs.readFileSync(0, "utf8");
    const lines = input.split("\n");
    // Remove trailing empty element from final newline
    if (lines.length > 0 && lines[lines.length - 1] === "") {
        lines.pop();
    }

    // Find the separator line
    let sepIndex = -1;
    for (let i = 0; i < lines.length; i++) {
        if (lines[i] === "---") {
            sepIndex = i;
            break;
        }
    }

    const configEnd = sepIndex === -1 ? lines.length : sepIndex;

    // section name -> (key -> value), preserving insertion not needed since we sort
    const sections = new Map<string, Map<string, string>>();
    let currentSection: string | null = null;

    for (let i = 0; i < configEnd; i++) {
        const lineNo = i + 1;
        const raw = lines[i];
        const trimmed = raw.trim();

        if (trimmed.length === 0) continue;

        const firstChar = trimmed[0];
        if (firstChar === ";" || firstChar === "#") continue;

        if (trimmed.startsWith("[")) {
            // Section header: must be exactly [name]
            if (trimmed.endsWith("]") && trimmed.length >= 2) {
                const inner = trimmed.slice(1, -1).trim();
                if (isValidName(inner)) {
                    currentSection = inner;
                    if (!sections.has(inner)) {
                        sections.set(inner, new Map());
                    }
                    continue;
                }
            }
            process.stdout.write(`ERR ${lineNo}\n`);
            return;
        }

        // Entry
        const eqIdx = trimmed.indexOf("=");
        if (eqIdx === -1) {
            process.stdout.write(`ERR ${lineNo}\n`);
            return;
        }
        if (currentSection === null) {
            process.stdout.write(`ERR ${lineNo}\n`);
            return;
        }
        const key = trimmed.slice(0, eqIdx).trim();
        const value = trimmed.slice(eqIdx + 1).trim();
        if (!isValidName(key)) {
            process.stdout.write(`ERR ${lineNo}\n`);
            return;
        }
        const secMap = sections.get(currentSection)!;
        secMap.set(key, value);
    }

    // Process queries
    const out: string[] = [];
    if (sepIndex !== -1) {
        for (let i = sepIndex + 1; i < lines.length; i++) {
            const q = lines[i];
            if (q.length === 0) continue;
            const parts = q.split(" ");
            if (parts[0] === "GET") {
                const section = parts[1];
                const key = parts[2];
                const secMap = sections.get(section);
                if (secMap === undefined || !secMap.has(key)) {
                    out.push("MISSING");
                } else {
                    out.push(secMap.get(key)!);
                }
            } else if (parts[0] === "KEYS") {
                const section = parts[1];
                const secMap = sections.get(section);
                if (secMap === undefined) {
                    out.push("MISSING");
                } else if (secMap.size === 0) {
                    out.push("(none)");
                } else {
                    const keys = Array.from(secMap.keys());
                    keys.sort((a, b) => {
                        // Byte value comparison
                        const ab = Buffer.from(a, "utf8");
                        const bb = Buffer.from(b, "utf8");
                        const len = Math.min(ab.length, bb.length);
                        for (let j = 0; j < len; j++) {
                            if (ab[j] !== bb[j]) return ab[j] - bb[j];
                        }
                        return ab.length - bb.length;
                    });
                    out.push(keys.join(" "));
                }
            }
        }
    }

    if (out.length > 0) {
        process.stdout.write(out.join("\n") + "\n");
    }
}

main();
