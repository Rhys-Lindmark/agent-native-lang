type OrderState = "reserved" | "shipped" | "cancelled";

interface Order {
  sku: string;
  qty: number;
  state: OrderState;
}

const stock = new Map<string, number>();
const orders = new Map<string, Order>();

function parseQty(s: string): number | null {
  if (!/^[1-9][0-9]*$/.test(s)) return null;
  const n = Number(s);
  if (!Number.isSafeInteger(n)) return null;
  return n;
}

function available(sku: string): number {
  const total = stock.get(sku) ?? 0;
  let held = 0;
  for (const o of orders.values()) {
    if (o.sku === sku && o.state === "reserved") held += o.qty;
  }
  return total - held;
}

function held(sku: string): number {
  let h = 0;
  for (const o of orders.values()) {
    if (o.sku === sku && o.state === "reserved") h += o.qty;
  }
  return h;
}

const decoder = new TextDecoder();
const buf = new Uint8Array(65536);

async function main() {
  let pending = "";
  const out: string[] = [];

  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    pending += decoder.decode(buf.subarray(0, n), { stream: true });
    let idx: number;
    while ((idx = pending.indexOf("\n")) >= 0) {
      const line = pending.slice(0, idx);
      pending = pending.slice(idx + 1);
      const r = processLine(line);
      if (r !== null) out.push(r);
    }
  }
  if (pending.length > 0) {
    const r = processLine(pending);
    if (r !== null) out.push(r);
  }

  await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + (out.length ? "\n" : "")));
}

function processLine(line: string): string | null {
  const trimmed = line.trim();
  if (trimmed === "") return null;
  const tokens = trimmed.split(/\s+/);
  const cmd = tokens[0];

  switch (cmd) {
    case "ADD": {
      if (tokens.length !== 3) return "ERR bad command";
      const sku = tokens[1];
      const q = parseQty(tokens[2]);
      if (q === null) return "ERR qty";
      stock.set(sku, (stock.get(sku) ?? 0) + q);
      return "OK";
    }
    case "RESERVE": {
      if (tokens.length !== 4) return "ERR bad command";
      const orderId = tokens[1];
      const sku = tokens[2];
      if (orders.has(orderId)) return "ERR order exists";
      const q = parseQty(tokens[3]);
      if (q === null) return "ERR qty";
      if (!stock.has(sku)) return "ERR unknown sku";
      if (q > available(sku)) return "ERR insufficient";
      orders.set(orderId, { sku, qty: q, state: "reserved" });
      return "OK";
    }
    case "SHIP": {
      if (tokens.length !== 2) return "ERR bad command";
      const orderId = tokens[1];
      const o = orders.get(orderId);
      if (o === undefined) return "ERR unknown order";
      if (o.state !== "reserved") return "ERR not reserved";
      o.state = "shipped";
      stock.set(o.sku, (stock.get(o.sku) ?? 0) - o.qty);
      return "OK";
    }
    case "CANCEL": {
      if (tokens.length !== 2) return "ERR bad command";
      const orderId = tokens[1];
      const o = orders.get(orderId);
      if (o === undefined) return "ERR unknown order";
      if (o.state !== "reserved") return "ERR not reserved";
      o.state = "cancelled";
      return "OK";
    }
    case "STOCK": {
      if (tokens.length !== 2) return "ERR bad command";
      const sku = tokens[1];
      if (!stock.has(sku)) return "ERR unknown sku";
      return `${available(sku)} ${held(sku)}`;
    }
    default:
      return "ERR bad command";
  }
}

await main();
