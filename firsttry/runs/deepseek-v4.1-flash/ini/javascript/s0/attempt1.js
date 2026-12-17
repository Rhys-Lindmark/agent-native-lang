'use strict';

const fs = require('fs');

function main() {
  const data = fs.readFileSync(0, 'utf8');
  // Split into lines; handle \r\n and \n. Keep line numbers 1-based.
  const rawLines = data.split('\n');
  // Remove a trailing empty element caused by a final newline
  if (rawLines.length > 0 && rawLines[rawLines.length - 1] === '') {
    rawLines.pop();
  }

  const NAME_RE = /^[A-Za-z0-9_.\-]+$/;

  const sections = new Map(); // name -> Map(key -> value)
  const sectionOrder = []; // not strictly needed

  let errorLine = -1;
  let queryStartIndex = -1;

  for (let i = 0; i < rawLines.length; i++) {
    let line = rawLines[i];
    // Strip trailing \r if present (from CRLF)
    if (line.endsWith('\r')) line = line.slice(0, -1);

    if (line === '---') {
      queryStartIndex = i + 1;
      break;
    }

    const trimmed = line.trim();
    if (trimmed === '') continue;
    const firstChar = trimmed[0];
    if (firstChar === ';' || firstChar === '#') continue;

    if (trimmed.startsWith('[') && trimmed.endsWith(']')) {
      const inner = trimmed.slice(1, -1).trim();
      if (!NAME_RE.test(inner)) {
        errorLine = i + 1;
        break;
      }
      if (!sections.has(inner)) {
        sections.set(inner, new Map());
        sectionOrder.push(inner);
      }
      continue;
    }

    const eqIdx = trimmed.indexOf('=');
    if (eqIdx === -1) {
      errorLine = i + 1;
      break;
    }
    const key = trimmed.slice(0, eqIdx).trim();
    const value = trimmed.slice(eqIdx + 1).trim();

    if (!NAME_RE.test(key)) {
      errorLine = i + 1;
      break;
    }

    // Must be inside a section
    if (sectionOrder.length === 0) {
      errorLine = i + 1;
      break;
    }

    const currentSectionName = sectionOrder[sectionOrder.length - 1];
    const sectionMap = sections.get(currentSectionName);
    sectionMap.set(key, value);
  }

  const out = [];

  if (errorLine !== -1) {
    out.push('ERR ' + errorLine);
  } else if (queryStartIndex !== -1) {
    for (let i = queryStartIndex; i < rawLines.length; i++) {
      let qline = rawLines[i];
      if (qline.endsWith('\r')) qline = qline.slice(0, -1);
      if (qline === '') continue;

      const parts = qline.split(' ');
      const cmd = parts[0];

      if (cmd === 'GET') {
        const sectionName = parts[1];
        const key = parts[2];
        const sectionMap = sections.get(sectionName);
        if (!sectionMap || !sectionMap.has(key)) {
          out.push('MISSING');
        } else {
          out.push(sectionMap.get(key));
        }
      } else if (cmd === 'KEYS') {
        const sectionName = parts[1];
        const sectionMap = sections.get(sectionName);
        if (!sectionMap) {
          out.push('MISSING');
        } else if (sectionMap.size === 0) {
          out.push('(none)');
        } else {
          const keys = Array.from(sectionMap.keys());
          keys.sort();
          out.push(keys.join(' '));
        }
      }
    }
  }

  if (out.length > 0) {
    process.stdout.write(out.join('\n') + '\n');
  }
}

main();
