'use strict';

const fs = require('fs');

function main() {
  let input;
  try {
    input = fs.readFileSync(0, 'utf8');
  } catch (e) {
    process.stdout.write('ERR\n');
    return;
  }

  let pos = 0;
  const len = input.length;

  function isWS(c) {
    return c === ' ' || c === '\t' || c === '\r' || c === '\n';
  }

  function skipWS() {
    while (pos < len && isWS(input[pos])) pos++;
  }

  function err() {
    throw new Error('ERR');
  }

  // Parse a value. Returns an AST node:
  // {type:'object', entries:[[key,node],...]} with last-wins dedupe done later
  // {type:'array', items:[node,...]}
  // {type:'string', value: string}
  // {type:'number', text: string}
  // {type:'literal', text: 'true'|'false'|'null'}
  function parseValue() {
    skipWS();
    if (pos >= len) err();
    const c = input[pos];
    if (c === '{') return parseObject();
    if (c === '[') return parseArray();
    if (c === '"') return parseString();
    if (c === '-' || (c >= '0' && c <= '9')) return parseNumber();
    if (input.startsWith('true', pos)) { pos += 4; return { type: 'literal', text: 'true' }; }
    if (input.startsWith('false', pos)) { pos += 5; return { type: 'literal', text: 'false' }; }
    if (input.startsWith('null', pos)) { pos += 4; return { type: 'literal', text: 'null' }; }
    err();
  }

  function parseObject() {
    pos++; // {
    const entries = [];
    skipWS();
    if (pos < len && input[pos] === '}') { pos++; return { type: 'object', entries }; }
    while (true) {
      skipWS();
      if (pos >= len || input[pos] !== '"') err();
      const key = parseString().value;
      skipWS();
      if (pos >= len || input[pos] !== ':') err();
      pos++;
      const val = parseValue();
      entries.push([key, val]);
      skipWS();
      if (pos >= len) err();
      const c = input[pos];
      if (c === ',') { pos++; continue; }
      if (c === '}') { pos++; break; }
      err();
    }
    return { type: 'object', entries };
  }

  function parseArray() {
    pos++; // [
    const items = [];
    skipWS();
    if (pos < len && input[pos] === ']') { pos++; return { type: 'array', items }; }
    while (true) {
      const val = parseValue();
      items.push(val);
      skipWS();
      if (pos >= len) err();
      const c = input[pos];
      if (c === ',') { pos++; continue; }
      if (c === ']') { pos++; break; }
      err();
    }
    return { type: 'array', items };
  }

  function parseString() {
    pos++; // opening quote
    let out = '';
    while (true) {
      if (pos >= len) err();
      const c = input[pos];
      const code = c.charCodeAt(0);
      if (c === '"') { pos++; break; }
      if (c === '\\') {
        pos++;
        if (pos >= len) err();
        const e = input[pos];
        if (e === '"') { out += '"'; pos++; }
        else if (e === '\\') { out += '\\'; pos++; }
        else if (e === '/') { out += '/'; pos++; }
        else if (e === 'b') { out += '\b'; pos++; }
        else if (e === 'f') { out += '\f'; pos++; }
        else if (e === 'n') { out += '\n'; pos++; }
        else if (e === 'r') { out += '\r'; pos++; }
        else if (e === 't') { out += '\t'; pos++; }
        else if (e === 'u') {
          pos++;
          if (pos + 4 > len) err();
          let hex = input.slice(pos, pos + 4);
          if (!/^[0-9a-fA-F]{4}$/.test(hex)) err();
          out += String.fromCharCode(parseInt(hex, 16));
          pos += 4;
        } else err();
      } else {
        if (code < 0x20) err();
        out += c;
        pos++;
      }
    }
    return { type: 'string', value: out };
  }

  function parseNumber() {
    const start = pos;
    if (input[pos] === '-') pos++;
    if (pos >= len) err();
    if (input[pos] === '0') {
      pos++;
    } else if (input[pos] >= '1' && input[pos] <= '9') {
      pos++;
      while (pos < len && input[pos] >= '0' && input[pos] <= '9') pos++;
    } else err();
    if (pos < len && input[pos] === '.') {
      pos++;
      if (pos >= len || !(input[pos] >= '0' && input[pos] <= '9')) err();
      while (pos < len && input[pos] >= '0' && input[pos] <= '9') pos++;
    }
    if (pos < len && (input[pos] === 'e' || input[pos] === 'E')) {
      pos++;
      if (pos < len && (input[pos] === '+' || input[pos] === '-')) pos++;
      if (pos >= len || !(input[pos] >= '0' && input[pos] <= '9')) err();
      while (pos < len && input[pos] >= '0' && input[pos] <= '9') pos++;
    }
    return { type: 'number', text: input.slice(start, pos) };
  }

  // Re-encode a decoded JS string per rules.
  function encodeString(s) {
    let out = '"';
    for (let i = 0; i < s.length; i++) {
      const c = s.charCodeAt(i);
      if (c === 0x22) out += '\\"';
      else if (c === 0x5c) out += '\\\\';
      else if (c === 0x0a) out += '\\n';
      else if (c === 0x09) out += '\\t';
      else if (c === 0x0d) out += '\\r';
      else if (c < 0x20) out += '\\u' + c.toString(16).padStart(4, '0');
      else if (c >= 0xd800 && c <= 0xdbff) {
        // high surrogate: need a following low surrogate
        if (i + 1 < s.length) {
          const d = s.charCodeAt(i + 1);
          if (d >= 0xdc00 && d <= 0xdfff) {
            out += s[i] + s[i + 1];
            i++;
            continue;
          }
        }
        out += '\\u' + c.toString(16).padStart(4, '0');
      } else if (c >= 0xdc00 && c <= 0xdfff) {
        // lone low surrogate
        out += '\\u' + c.toString(16).padStart(4, '0');
      } else {
        out += s[i];
      }
    }
    out += '"';
    return out;
  }

  function serialize(node, indent) {
    const pad = '  '.repeat(indent);
    const padInner = '  '.repeat(indent + 1);
    if (node.type === 'literal') return node.text;
    if (node.type === 'number') return node.text;
    if (node.type === 'string') return encodeString(node.value);
    if (node.type === 'array') {
      if (node.items.length === 0) return '[]';
      const parts = node.items.map(it => padInner + serialize(it, indent + 1));
      return '[\n' + parts.join(',\n') + '\n' + pad + ']';
    }
    if (node.type === 'object') {
      // last-wins dedupe
      const map = new Map();
      for (const [k, v] of node.entries) {
        map.set(k, v);
      }
      const keys = Array.from(map.keys());
      keys.sort();
      if (keys.length === 0) return '{}';
      const parts = keys.map(k => padInner + encodeString(k) + ': ' + serialize(map.get(k), indent + 1));
      return '{\n' + parts.join(',\n') + '\n' + pad + '}';
    }
    err();
  }

  let result;
  try {
    skipWS();
    if (pos >= len) err();
    const node = parseValue();
    skipWS();
    if (pos !== len) err();
    result = serialize(node, 0);
  } catch (e) {
    process.stdout.write('ERR\n');
    return;
  }
  process.stdout.write(result + '\n');
}

main();
