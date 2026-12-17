import * as fs from 'fs';

function main(): void {
  const input = fs.readFileSync(0, 'utf8');
  const lines = input.split(/\r?\n/);

  // Determine where config ends and queries begin
  let separatorIndex = -1;
  for (let i = 0; i < lines.length; i++) {
    if (lines[i] === '---') {
      separatorIndex = i;
      break;
    }
  }

  const configEnd = separatorIndex === -1 ? lines.length : separatorIndex;
  const queryStart = separatorIndex === -1 ? lines.length : separatorIndex + 1;

  // Parse config
  const sections: Map<string, Map<string, string>> = new Map();
  let currentSection: string | null = null;
  let errorLine: number | null = null;

  const validNameRegex = /^[A-Za-z0-9_.\-]+$/;

  for (let i = 0; i < configEnd; i++) {
    const lineNum = i + 1;
    const rawLine = lines[i];
    const trimmed = rawLine.trim();

    // Skip empty or whitespace-only lines
    if (trimmed === '') {
      continue;
    }

    // Check for comment: after leading whitespace, first char is ; or #
    const leadingTrimmed = rawLine.replace(/^[\s\t]*/, '');
    if (leadingTrimmed.startsWith(';') || leadingTrimmed.startsWith('#')) {
      continue;
    }

    // Check for section header: [name]
    if (trimmed.startsWith('[') && trimmed.endsWith(']')) {
      const inner = trimmed.slice(1, -1).trim();
      if (inner === '' || !validNameRegex.test(inner)) {
        errorLine = lineNum;
        break;
      }
      currentSection = inner;
      if (!sections.has(currentSection)) {
        sections.set(currentSection, new Map());
      }
      continue;
    }

    // Check for entry: contains '='
    if (trimmed.includes('=')) {
      if (currentSection === null) {
        errorLine = lineNum;
        break;
      }
      const eqIndex = trimmed.indexOf('=');
      const key = trimmed.slice(0, eqIndex).trim();
      const value = trimmed.slice(eqIndex + 1).trim();
      if (key === '' || !validNameRegex.test(key)) {
        errorLine = lineNum;
        break;
      }
      const sectionMap = sections.get(currentSection)!;
      sectionMap.set(key, value);
      continue;
    }

    // None of the above
    errorLine = lineNum;
    break;
  }

  if (errorLine !== null) {
    console.log(`ERR ${errorLine}`);
    return;
  }

  // Process queries
  for (let i = queryStart; i < lines.length; i++) {
    const queryLine = lines[i];
    if (queryLine.trim() === '') {
      continue;
    }

    const parts = queryLine.split(' ');
    if (parts.length < 2) {
      continue;
    }

    const command = parts[0];

    if (command === 'GET') {
      if (parts.length < 3) {
        continue;
      }
      const sectionName = parts[1];
      const key = parts.slice(2).join(' '); // In case key has spaces? No, tokens separated by one space, but keys don't have spaces per spec. Actually the spec says "tokens separated by one space" and names are A-Z,a-z,0-9,_,-,. so no spaces in keys. So parts[2] is the key.
      // Re-reading: "Each query line is one of (always well-formed, tokens separated by one space)"
      // GET <section> <key>: so exactly 3 tokens.
      const actualKey = parts[2];

      const sectionMap = sections.get(sectionName);
      if (sectionMap === undefined) {
        console.log('MISSING');
      } else {
        const val = sectionMap.get(actualKey);
        if (val === undefined) {
          console.log('MISSING');
        } else {
          console.log(val);
        }
      }
    } else if (command === 'KEYS') {
      if (parts.length < 2) {
        continue;
      }
      const sectionName = parts[1];
      const sectionMap = sections.get(sectionName);
      if (sectionMap === undefined) {
        console.log('MISSING');
      } else {
        const keys = Array.from(sectionMap.keys()).sort((a, b) => {
          // Sort by byte value
          const len = Math.min(a.length, b.length);
          for (let j = 0; j < len; j++) {
            const codeA = a.charCodeAt(j);
            const codeB = b.charCodeAt(j);
            if (codeA !== codeB) {
              return codeA - codeB;
            }
          }
          return a.length - b.length;
        });
        if (keys.length === 0) {
          console.log('(none)');
        } else {
          console.log(keys.join(' '));
        }
      }
    }
  }
}

main();
