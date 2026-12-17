type OrderState = "reserved" | "shipped" | "cancelled";

interface Order {
  sku: string;
  qty: number;
  state: OrderState;
}

const stock = new Map<string, number>();
const orders = new Map<string, Order>();

const QTY_RE = /^[1-9][0-9]*$/;

function parseQty(s: string): number | null {
  if (!QTY_RE.test(s)) return null;
  return Number(s);
}

function available(sku: string): number {
  const total = stock.get(sku) ?? 0;
  let held = 0;
  for (const o of orders.values()) {
    if (o.sku === sku && o.state === "reserved") held += o.qty;
  }
  return total - held;
}

function handle(line: string): string {
  const tokens = line.split(/\s+/).filter((t) => t.length > 0);
  if (tokens.length === 0) return "";
  const cmd = tokens[0];

  switch (cmd) {
    case "ADD": {
      if (tokens.length !== 3) return "ERR bad command";
      const qty = parseQty(tokens[2]);
      if (qty === null) return "ERR qty";
      const sku = tokens[1];
      stock.set(sku, (stock.get(sku) ?? 0) + qty);
      return "OK";
    }
    case "RESERVE": {
      if (tokens.length !== 4) return "ERR bad command";
      const order = tokens[1];
      const sku = tokens[2];
      if (orders.has(order)) return "ERR order exists";
      const qty = parseQty(tokens[3]);
      if (qty === null) return "ERR qty";
      if (!stock.has(sku)) return "ERR unknown sku";
      if (qty > available(sku)) return "ERR insufficient";
      orders.set(order, { sku, qty, state: "reserved" });
      return "OK";
    }
    case "SHIP":
    case "CANCEL": {
      if (tokens.length !== 2) return "ERR bad command";
      const order = tokens[1];
      const o = orders.get(order);
      if (!o) return "ERR unknown order";
      if (o.state !== "reserved") return "ERR not reserved";
      if (cmd === "SHIP") {
        o.state = "shipped";
        stock.set(o.sku, (stock.get(o.sku) ?? 0) - o.qty);
      } else {
        o.state = "cancelled";
      }
      return "OK";
    }
    case "STOCK": {
      if (tokens.length !== 2) return "ERR bad command";
      const sku = tokens[1];
      if (!stock.has(sku)) return "ERR unknown sku";
      let held = 0;
      for (const o of orders.values()) {
        if (o.sku === sku && o.state === "reserved") held += o.qty;
      }
      return `${available(sku)} ${held}`;
    }
    default:
      return "ERR bad command";
  }
}

const decoder = new TextDecoder();
const buf = new Uint8Array(65536);
let pending = "";
const out: string[] = [];

while (true) {
  const n = await Deno.stdin.read(buf);
  if (n === null) break;
  pending += decoder.decode(buf.subarray(0, n), { stream: true });
  let idx: number;
  while ((idx = pending.indexOf("\n")) >= 0) {
    const line = pending.slice(0, idx).replace(/\r$/, "");
    pending = pending.slice(idx + 1);
    if (line.trim() === "") continue;
    out.push(handle(line));
  }
}

if (pending.trim() !== "") {
  out.push(handle(pending.replace(/\r$/, "")));
}

if (out.length > 0) {
  await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + "\n"));
}
