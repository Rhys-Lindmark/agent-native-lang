type Order = {
  sku: string;
  qty: number;
  status: "reserved" | "shipped" | "cancelled";
};

const stock = new Map<string, number>();
const orders = new Map<string, Order>();

function isPositiveInt(s: string): boolean {
  if (!/^[1-9][0-9]*$/.test(s)) return false;
  return true;
}

function available(sku: string): number {
  const total = stock.get(sku) ?? 0;
  let held = 0;
  for (const o of orders.values()) {
    if (o.sku === sku && o.status === "reserved") held += o.qty;
  }
  return total - held;
}

const decoder = new TextDecoder();
const buf = new Uint8Array(65536);
let pending = "";
const output: string[] = [];

function handleLine(line: string): string | null {
  const tokens = line.split(" ").filter((t) => t.length > 0);
  if (tokens.length === 0) return null;
  const cmd = tokens[0];

  switch (cmd) {
    case "ADD": {
      if (tokens.length !== 3) return "ERR bad command";
      const qty = tokens[2];
      if (!isPositiveInt(qty)) return "ERR qty";
      const q = parseInt(qty, 10);
      stock.set(tokens[1], (stock.get(tokens[1]) ?? 0) + q);
      return "OK";
    }
    case "RESERVE": {
      if (tokens.length !== 4) return "ERR bad command";
      const orderId = tokens[1];
      const sku = tokens[2];
      const qty = tokens[3];
      if (orders.has(orderId)) return "ERR order exists";
      if (!isPositiveInt(qty)) return "ERR qty";
      if (!stock.has(sku)) return "ERR unknown sku";
      const q = parseInt(qty, 10);
      if (q > available(sku)) return "ERR insufficient";
      orders.set(orderId, { sku, qty: q, status: "reserved" });
      return "OK";
    }
    case "SHIP": {
      if (tokens.length !== 2) return "ERR bad command";
      const orderId = tokens[1];
      const o = orders.get(orderId);
      if (!o) return "ERR unknown order";
      if (o.status !== "reserved") return "ERR not reserved";
      o.status = "shipped";
      stock.set(o.sku, (stock.get(o.sku) ?? 0) - o.qty);
      return "OK";
    }
    case "CANCEL": {
      if (tokens.length !== 2) return "ERR bad command";
      const orderId = tokens[1];
      const o = orders.get(orderId);
      if (!o) return "ERR unknown order";
      if (o.status !== "reserved") return "ERR not reserved";
      o.status = "cancelled";
      return "OK";
    }
    case "STOCK": {
      if (tokens.length !== 2) return "ERR bad command";
      const sku = tokens[1];
      if (!stock.has(sku)) return "ERR unknown sku";
      let held = 0;
      for (const o of orders.values()) {
        if (o.sku === sku && o.status === "reserved") held += o.qty;
      }
      const total = stock.get(sku) ?? 0;
      return `${total - held} ${held}`;
    }
    default:
      return "ERR bad command";
  }
}

function processBuffer(final: boolean) {
  let text = pending + decoder.decode(new Uint8Array(0));
  // decode incrementally handled below
}

async function main() {
  const dec = new TextDecoder();
  let leftover = "";
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    const chunk = dec.decode(buf.subarray(0, n), { stream: true });
    let text = leftover + chunk;
    let idx: number;
    while ((idx = text.indexOf("\n")) !== -1) {
      const line = text.slice(0, idx);
      text = text.slice(idx + 1);
      const res = handleLine(line);
      if (res !== null) output.push(res);
    }
    leftover = text;
  }
  const tail = leftover + dec.decode();
  if (tail.length > 0) {
    const res = handleLine(tail);
    if (res !== null) output.push(res);
  }
  if (output.length > 0) {
    await Deno.stdout.write(new TextEncoder().encode(output.join("\n") + "\n"));
  }
}

await main();
