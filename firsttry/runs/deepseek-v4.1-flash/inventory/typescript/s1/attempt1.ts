import * as readline from "readline";

type OrderState = "reserved" | "shipped" | "cancelled";

interface Order {
  sku: string;
  qty: number;
  state: OrderState;
}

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

function handle(tokens: string[]): string {
  if (tokens.length === 0) return "";
  const cmd = tokens[0];

  if (cmd === "ADD") {
    if (tokens.length !== 3) return "ERR bad command";
    const sku = tokens[1];
    const q = tokens[2];
    if (!isPositiveInt(q)) return "ERR qty";
    stock.set(sku, (stock.get(sku) ?? 0) + parseInt(q, 10));
    return "OK";
  }

  if (cmd === "RESERVE") {
    if (tokens.length !== 4) return "ERR bad command";
    const orderId = tokens[1];
    const sku = tokens[2];
    const q = tokens[3];
    if (orders.has(orderId)) return "ERR order exists";
    if (!isPositiveInt(q)) return "ERR qty";
    if (!stock.has(sku)) return "ERR unknown sku";
    const n = parseInt(q, 10);
    if (n > available(sku)) return "ERR insufficient";
    orders.set(orderId, { sku, qty: n, state: "reserved" });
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
    return `${available(sku)} ${held(sku)}`;
  }

  return "ERR bad command";
}

const rl = readline.createInterface({ input: process.stdin, terminal: false });

rl.on("line", (line: string) => {
  const trimmed = line.trim();
  if (trimmed === "") return;
  const tokens = trimmed.split(/\s+/);
  const result = handle(tokens);
  if (result !== "") process.stdout.write(result + "\n");
});

rl.on("close", () => {
  process.exit(0);
});
