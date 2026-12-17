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

  let result;
  try {
    result = parseJSON(input);
  } catch (e) {
    process.stdout.write('ERR\n');
    return;
  }

  if (result === undefined) {
    process.stdout.write('ERR\n');
    return;
  }

  const out = format(result, 0);
  process.stdout.write(out + '\n');
}

// ---------- Parser ----------

function parseJSON(str) {
  let i = 0;
  const n = str.length;

  function skipWS() {
    while (i < n) {
      const c = str.charCodeAt(i);
      if (c === 0x20 || c === 0x09 || c === 0x0A || c === 0x0D) i++;
      else break;
    }
  }

  function parseValue() {
    skipWS();
    if (i >= n) throw new Error('eof');
    const c = str[i];
    if (c === '{') return parseObject();
    if (c === '[') return parseArray();
    if (c === '"') return parseString();
    if (c === 't') {
      if (str.substr(i, 4) === 'true') { i += 4; return { t: 'lit', v: 'true' }; }
      throw new Error('bad');
    }
    if (c === 'f') {
      if (str.substr(i, 5) === 'false') { i += 5; return { t: 'lit', v: 'false' }; }
      throw new Error('bad');
    }
    if (c === 'n') {
      if (str.substr(i, 4) === 'null') { i += 4; return { t: 'lit', v: 'null' }; }
      throw new Error('bad');
    }
    if (c === '-' || (c >= '0' && c <= '9')) return parseNumber();
    throw new Error('bad');
  }

  function parseNumber() {
    const start = i;
    if (str[i] === '-') i++;
    if (i >= n) throw new Error('bad');
    if (str[i] === '0') {
      i++;
    } else if (str[i] >= '1' && str[i] <= '9') {
      i++;
      while (i < n && str[i] >= '0' && str[i] <= '9') i++;
    } else {
      throw new Error('bad');
    }
    if (i < n && str[i] === '.') {
      i++;
      if (i >= n || !(str[i] >= '0' && str[i] <= '9')) throw new Error('bad');
      while (i < n && str[i] >= '0' && str[i] <= '9') i++;
    }
    if (i < n && (str[i] === 'e' || str[i] === 'E')) {
      i++;
      if (i < n && (str[i] === '+' || str[i] === '-')) i++;
      if (i >= n || !(str[i] >= '0' && str[i] <= '9')) throw new Error('bad');
      while (i < n && str[i] >= '0' && str[i] <= '9') i++;
    }
    return { t: 'num', v: str.slice(start, i) };
  }

  function parseString() {
    // assumes str[i] === '"'
    i++;
    let out = '';
    while (true) {
      if (i >= n) throw new Error('bad');
      const c = str.charCodeAt(i);
      if (c === 0x22) { i++; break; }
      if (c === 0x5C) {
        i++;
        if (i >= n) throw new Error('bad');
        const e = str[i];
        if (e === '"') { out += '"'; i++; }
        else if (e === '\\') { out += '\\'; i++; }
        else if (e === '/') { out += '/'; i++; }
        else if (e === 'b') { out += '\b'; i++; }
        else if (e === 'f') { out += '\f'; i++; }
        else if (e === 'n') { out += '\n'; i++; }
        else if (e === 'r') { out += '\r'; i++; }
        else if (e === 't') { out += '\t'; i++; }
        else if (e === 'u') {
          if (i + 4 >= n) throw new Error('bad');
          const hex = str.substr(i + 1, 4);
          if (!/^[0-9a-fA-F]{4}$/.test(hex)) throw new Error('bad');
          const code = parseInt(hex, 16);
          i += 5;
          out += String.fromCharCode(code);
        } else {
          throw new Error('bad');
        }
      } else if (c < 0x20) {
        throw new Error('bad');
      } else {
        out += str[i];
        i++;
      }
    }
    return { t: 'str', v: out };
  }

  function parseObject() {
    i++; // {
    skipWS();
    const members = new Map();
    if (i < n && str[i] === '}') { i++; return { t: 'obj', v: members }; }
    while (true) {
      skipWS();
      if (i >= n || str[i] !== '"') throw new Error('bad');
      const key = parseString().v;
      skipWS();
      if (i >= n || str[i] !== ':') throw new Error('bad');
      i++;
      const val = parseValue();
      members.delete(key);
      members.set(key, val);
      skipWS();
      if (i >= n) throw new Error('bad');
      if (str[i] === ',') { i++; continue; }
      if (str[i] === '}') { i++; break; }
      throw new Error('bad');
    }
    return { t: 'obj', v: members };
  }

  function parseArray() {
    i++; // [
    skipWS();
    const arr = [];
    if (i < n && str[i] === ']') { i++; return { t: 'arr', v: arr }; }
    while (true) {
      const val = parseValue();
      arr.push(val);
      skipWS();
      if (i >= n) throw new Error('bad');
      if (str[i] === ',') { i++; continue; }
      if (str[i] === ']') { i++; break; }
      throw new Error('bad');
    }
    return { t: 'arr', v: arr };
  }

  const val = parseValue();
  skipWS();
  if (i !== n) throw new Error('trailing');
  return val;
}

// ---------- Formatter ----------

function formatString(s) {
  let out = '"';
  for (let k = 0; k < s.length; k++) {
    const ch = s[k];
    const code = s.charCodeAt(k);
    if (ch === '"') out += '\\"';
    else if (ch === '\\') out += '\\\\';
    else if (ch === '\n') out += '\\n';
    else if (ch === '\t') out += '\\t';
    else if (ch === '\r') out += '\\r';
    else if (code < 0x20) {
      out += '\\u' + code.toString(16).padStart(4, '0');
    } else if (code >= 0xD800 && code <= 0xDBFF) {
      // high surrogate
      if (k + 1 < s.length) {
        const next = s.charCodeAt(k + 1);
        if (next >= 0xDC00 && next <= 0xDFFF) {
          out += ch + s[k + 1];
          k++;
        } else {
          out += '\\u' + code.toString(16).padStart(4, '0');
        }
      } else {
        out += '\\u' + code.toString(16).padStart(4, '0');
      }
    } else if (code >= 0xDC00 && code <= 0xDFFF) {
      // unpaired low surrogate
      out += '\\u' + code.toString(16).padStart(4, '0');
    } else {
      out += ch;
    }
  }
  return out + '"';
}

function format(node, depth) {
  const pad = '  '.repeat(depth);
  const padInner = '  '.repeat(depth + 1);
  if (node.t === 'lit') return node.v;
  if (node.t === 'num') return node.v;
  if (node.t === 'str') return formatString(node.v);
  if (node.t === 'arr') {
    if (node.v.length === 0) return '[]';
    const items = node.v.map(x => padInner + format(x, depth + 1));
    return '[\n' + items.join(',\n') + '\n' + pad + ']';
  }
  if (node.t === 'obj') {
    if (node.v.size === 0) return '{}';
    const keys = Array.from(node.v.keys()).sort();
    const items = keys.map(k => padInner + formatString(k) + ': ' + format(node.v.get(k), depth + 1));
    return '{\n' + items.join(',\n') + '\n' + pad + '}';
  }
  throw new Error('unknown');
}

main();
