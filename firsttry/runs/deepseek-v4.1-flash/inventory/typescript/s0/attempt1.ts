import * as readline from "node:readline";

type OrderState = "reserved" | "shipped" | "cancelled";

interface Order {
  sku: string;
  qty: number;
  state: OrderState;
}

const stock = new Map<string, number>();
const orders = new Map<string, Order>();

function isValidQty(s: string): boolean {
  if (!/^[1-9][0-9]*$/.test(s)) return false;
  const n = Number(s);
  return Number.isSafeInteger(n) && n > 0;
}

function available(sku: string): number {
  const total = stock.get(sku) ?? 0;
  let held = 0;
  for (const o of orders.values()) {
    if (o.state === "reserved" && o.sku === sku) held += o.qty;
  }
  return total - held;
}

function held(sku: string): number {
  let h = 0;
  for (const o of orders.values()) {
    if (o.state === "reserved" && o.sku === sku) h += o.qty;
  }
  return h;
}

function handle(line: string): string {
  const tokens = line.split(/\s+/).filter((t) => t.length > 0);
  if (tokens.length === 0) return "";

  const cmd = tokens[0];

  switch (cmd) {
    case "ADD": {
      if (tokens.length !== 3) return "ERR bad command";
      const sku = tokens[1];
      const q = tokens[2];
      if (!isValidQty(q)) return "ERR qty";
      const n = Number(q);
      stock.set(sku, (stock.get(sku) ?? 0) + n);
      return "OK";
    }
    case "RESERVE": {
      if (tokens.length !== 4) return "ERR bad command";
      const order = tokens[1];
      const sku = tokens[2];
      const q = tokens[3];
      if (orders.has(order)) return "ERR order exists";
      if (!isValidQty(q)) return "ERR qty";
      if (!stock.has(sku)) return "ERR unknown sku";
      const n = Number(q);
      if (n > available(sku)) return "ERR insufficient";
      orders.set(order, { sku, qty: n, state: "reserved" });
      return "OK";
    }
    case "SHIP": {
      if (tokens.length !== 2) return "ERR bad command";
      const order = tokens[1];
      const o = orders.get(order);
      if (!o) return "ERR unknown order";
      if (o.state !== "reserved") return "ERR not reserved";
      o.state = "shipped";
      stock.set(o.sku, (stock.get(o.sku) ?? 0) - o.qty);
      return "OK";
    }
    case "CANCEL": {
      if (tokens.length !== 2) return "ERR bad command";
      const order = tokens[1];
      const o = orders.get(order);
      if (!o) return "ERR unknown order";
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

const rl = readline.createInterface({
  input: process.stdin,
  crlfDelay: Infinity,
});

const out: string[] = [];

rl.on("line", (line: string) => {
  const trimmed = line.trim();
  if (trimmed.length === 0) return;
  const res = handle(trimmed);
  if (res.length > 0) out.push(res);
});

rl.on("close", () => {
  if (out.length > 0) {
    process.stdout.write(out.join("\n") + "\n");
  }
  process.exitCode = 0;
});
