type OrderState = "reserved" | "shipped" | "cancelled";

interface Order {
  sku: string;
  qty: number;
  state: OrderState;
}

const stock = new Map<string, number>();
const orders = new Map<string, Order>();

function isPositiveInt(s: string): boolean {
  if (s.length === 0) return false;
  if (s.length > 1 && s[0] === "0") return false;
  for (let i = 0; i < s.length; i++) {
    const c = s.charCodeAt(i);
    if (c < 48 || c > 57) return false;
  }
  return true;
}

function parseQty(s: string): number | null {
  if (!isPositiveInt(s)) return null;
  const n = Number(s);
  if (!Number.isSafeInteger(n) || n <= 0) return null;
  return n;
}

function heldFor(sku: string): number {
  let held = 0;
  for (const o of orders.values()) {
    if (o.state === "reserved" && o.sku === sku) held += o.qty;
  }
  return held;
}

function availableFor(sku: string): number {
  return (stock.get(sku) ?? 0) - heldFor(sku);
}

function handle(line: string): string {
  const tokens = line.split(/\s+/).filter((t) => t.length > 0);
  if (tokens.length === 0) return "";
  const cmd = tokens[0];

  if (cmd === "ADD") {
    if (tokens.length !== 3) return "ERR bad command";
    const sku = tokens[1];
    const q = parseQty(tokens[2]);
    if (q === null) return "ERR qty";
    stock.set(sku, (stock.get(sku) ?? 0) + q);
    return "OK";
  }

  if (cmd === "RESERVE") {
    if (tokens.length !== 4) return "ERR bad command";
    const orderId = tokens[1];
    const sku = tokens[2];
    if (orders.has(orderId)) return "ERR order exists";
    const q = parseQty(tokens[3]);
    if (q === null) return "ERR qty";
    if (!stock.has(sku)) return "ERR unknown sku";
    if (q > availableFor(sku)) return "ERR insufficient";
    orders.set(orderId, { sku, qty: q, state: "reserved" });
    return "OK";
  }

  if (cmd === "SHIP") {
    if (tokens.length !== 2) return "ERR bad command";
    const orderId = tokens[1];
    const o = orders.get(orderId);
    if (!o) return "ERR unknown order";
    if (o.state !== "reserved") return "ERR not reserved";
    o.state = "shipped";
    stock.set(o.sku, (stock.get(o.sku) ?? 0) - o.qty);
    return "OK";
  }

  if (cmd === "CANCEL") {
    if (tokens.length !== 2) return "ERR bad command";
    const orderId = tokens[1];
    const o = orders.get(orderId);
    if (!o) return "ERR unknown order";
    if (o.state !== "reserved") return "ERR not reserved";
    o.state = "cancelled";
    return "OK";
  }

  if (cmd === "STOCK") {
    if (tokens.length !== 2) return "ERR bad command";
    const sku = tokens[1];
    if (!stock.has(sku)) return "ERR unknown sku";
    const held = heldFor(sku);
    const avail = (stock.get(sku) ?? 0) - held;
    return `${avail} ${held}`;
  }

  return "ERR bad command";
}

const decoder = new TextDecoder();
const encoder = new TextEncoder();
const out: string[] = [];
const buf = new Uint8Array(65536);
let leftover = "";

while (true) {
  const n = await Deno.stdin.read(buf);
  if (n === null) break;
  leftover += decoder.decode(buf.subarray(0, n), { stream: true });
  let idx: number;
  while ((idx = leftover.indexOf("\n")) >= 0) {
    const line = leftover.slice(0, idx);
    leftover = leftover.slice(idx + 1);
    if (line.trim().length === 0) continue;
    out.push(handle(line));
  }
}
leftover += decoder.decode();
if (leftover.trim().length > 0) {
  out.push(handle(leftover));
}

await Deno.stdout.write(encoder.encode(out.map((l) => l + "\n").join("")));
