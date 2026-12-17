type SkuState = { stock: number };

type OrderState = {
  sku: string;
  qty: number;
  status: "reserved" | "shipped" | "cancelled";
};

const skus = new Map<string, SkuState>();
const orders = new Map<string, OrderState>();

function isValidQty(s: string): boolean {
  return /^[1-9][0-9]*$/.test(s);
}

function available(sku: string): number {
  const state = skus.get(sku);
  if (!state) return 0;
  let held = 0;
  for (const o of orders.values()) {
    if (o.sku === sku && o.status === "reserved") held += o.qty;
  }
  return state.stock - held;
}

function held(sku: string): number {
  let h = 0;
  for (const o of orders.values()) {
    if (o.sku === sku && o.status === "reserved") h += o.qty;
  }
  return h;
}

function handle(line: string): string {
  const tokens = line.split(/\s+/).filter((t) => t.length > 0);
  if (tokens.length === 0) return "";
  const cmd = tokens[0];

  if (cmd === "ADD") {
    if (tokens.length !== 3) return "ERR bad command";
    const sku = tokens[1];
    const q = tokens[2];
    if (!isValidQty(q)) return "ERR qty";
    const qty = Number(q);
    const existing = skus.get(sku);
    if (existing) existing.stock += qty;
    else skus.set(sku, { stock: qty });
    return "OK";
  }

  if (cmd === "RESERVE") {
    if (tokens.length !== 4) return "ERR bad command";
    const orderId = tokens[1];
    const sku = tokens[2];
    const q = tokens[3];
    if (orders.has(orderId)) return "ERR order exists";
    if (!isValidQty(q)) return "ERR qty";
    if (!skus.has(sku)) return "ERR unknown sku";
    const qty = Number(q);
    if (qty > available(sku)) return "ERR insufficient";
    orders.set(orderId, { sku, qty, status: "reserved" });
    return "OK";
  }

  if (cmd === "SHIP") {
    if (tokens.length !== 2) return "ERR bad command";
    const orderId = tokens[1];
    const o = orders.get(orderId);
    if (!o) return "ERR unknown order";
    if (o.status !== "reserved") return "ERR not reserved";
    o.status = "shipped";
    const s = skus.get(o.sku)!;
    s.stock -= o.qty;
    return "OK";
  }

  if (cmd === "CANCEL") {
    if (tokens.length !== 2) return "ERR bad command";
    const orderId = tokens[1];
    const o = orders.get(orderId);
    if (!o) return "ERR unknown order";
    if (o.status !== "reserved") return "ERR not reserved";
    o.status = "cancelled";
    return "OK";
  }

  if (cmd === "STOCK") {
    if (tokens.length !== 2) return "ERR bad command";
    const sku = tokens[1];
    if (!skus.has(sku)) return "ERR unknown sku";
    return `${available(sku)} ${held(sku)}`;
  }

  return "ERR bad command";
}

async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const buf = new Uint8Array(65536);
  let partial = "";
  const out: string[] = [];
  const encoder = new TextEncoder();

  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    partial += decoder.decode(buf.subarray(0, n), { stream: true });
    let idx: number;
    while ((idx = partial.indexOf("\n")) >= 0) {
      const line = partial.slice(0, idx).replace(/\r$/, "");
      partial = partial.slice(idx + 1);
      if (line.trim().length === 0) continue;
      const res = handle(line);
      if (res.length > 0) out.push(res);
      if (out.length >= 1024) {
        await Deno.stdout.write(encoder.encode(out.join("\n") + "\n"));
        out.length = 0;
      }
    }
  }
  partial += decoder.decode();
  if (partial.trim().length > 0) {
    const line = partial.replace(/\r$/, "");
    const res = handle(line);
    if (res.length > 0) out.push(res);
  }
  if (out.length > 0) {
    await Deno.stdout.write(encoder.encode(out.join("\n") + "\n"));
  }
}

await main();
