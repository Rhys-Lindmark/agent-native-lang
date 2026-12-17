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
  if (s[0] === "0") return false;
  for (let i = 0; i < s.length; i++) {
    const c = s.charCodeAt(i);
    if (c < 48 || c > 57) return false;
  }
  return true;
}

function available(sku: string): number {
  let held = 0;
  for (const o of orders.values()) {
    if (o.sku === sku && o.state === "reserved") {
      held += o.qty;
    }
  }
  return (stock.get(sku) ?? 0) - held;
}

function held(sku: string): number {
  let h = 0;
  for (const o of orders.values()) {
    if (o.sku === sku && o.state === "reserved") {
      h += o.qty;
    }
  }
  return h;
}

function processLine(line: string): string {
  const tokens = line.split(" ").filter((t) => t.length > 0);
  if (tokens.length === 0) return "";
  const cmd = tokens[0];

  switch (cmd) {
    case "ADD": {
      if (tokens.length !== 3) return "ERR bad command";
      const sku = tokens[1];
      const q = tokens[2];
      if (!isPositiveInt(q)) return "ERR qty";
      stock.set(sku, (stock.get(sku) ?? 0) + parseInt(q, 10));
      return "OK";
    }
    case "RESERVE": {
      if (tokens.length !== 4) return "ERR bad command";
      const order = tokens[1];
      const sku = tokens[2];
      const q = tokens[3];
      if (orders.has(order)) return "ERR order exists";
      if (!isPositiveInt(q)) return "ERR qty";
      if (!stock.has(sku)) return "ERR unknown sku";
      const qty = parseInt(q, 10);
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
        stock.set(o.sku, (stock.get(o.sku) ?? 0) - o.qty);
        o.state = "shipped";
      } else {
        o.state = "cancelled";
      }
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

async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const buf = new Uint8Array(1 << 16);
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
      if (line.trim().length === 0) continue;
      out.push(processLine(line));
    }
  }
  pending += decoder.decode();
  if (pending.length > 0) {
    const line = pending.replace(/\r$/, "");
    if (line.trim().length > 0) out.push(processLine(line));
  }

  if (out.length > 0) {
    await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + "\n"));
  }
}

await main();
