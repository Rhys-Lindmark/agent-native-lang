async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const chunks: Uint8Array[] = [];
  for await (const chunk of Deno.stdin.readable) {
    chunks.push(chunk);
  }
  let total = 0;
  for (const c of chunks) total += c.length;
  const buf = new Uint8Array(total);
  let off = 0;
  for (const c of chunks) {
    buf.set(c, off);
    off += c.length;
  }
  const text = decoder.decode(buf);

  // Parse integers
  const nums: number[] = [];
  let i = 0;
  const len = text.length;
  while (i < len) {
    while (i < len && (text.charCodeAt(i) <= 32)) i++;
    if (i >= len) break;
    let sign = 1;
    if (text.charCodeAt(i) === 45) { // '-'
      sign = -1;
      i++;
    }
    let val = 0;
    let hasDigit = false;
    while (i < len) {
      const c = text.charCodeAt(i);
      if (c >= 48 && c <= 57) {
        val = val * 10 + (c - 48);
        hasDigit = true;
        i++;
      } else {
        break;
      }
    }
    if (hasDigit) nums.push(sign * val);
  }

  if (nums.length === 0) return;
  const n = nums[0];
  if (n <= 0) return;

  const intervals: [number, number][] = [];
  let idx = 1;
  for (let k = 0; k < n; k++) {
    const a = nums[idx++];
    const b = nums[idx++];
    intervals.push([a, b]);
  }

  intervals.sort((x, y) => (x[0] - y[0]) || (x[1] - y[1]));

  const merged: [number, number][] = [];
  let curA = intervals[0][0];
  let curB = intervals[0][1];
  for (let k = 1; k < intervals.length; k++) {
    const [a, b] = intervals[k];
    // Adjacent or overlapping: a <= curB + 1
    if (a <= curB + 1) {
      if (b > curB) curB = b;
    } else {
      merged.push([curA, curB]);
      curA = a;
      curB = b;
    }
  }
  merged.push([curA, curB]);

  let out = "";
  for (const [a, b] of merged) {
    out += `${a} ${b}\n`;
  }
  const encoder = new TextEncoder();
  await Deno.stdout.write(encoder.encode(out));
}

await main();
