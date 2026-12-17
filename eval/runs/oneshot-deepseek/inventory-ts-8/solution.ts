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
    if (o.sku === sku && o.state === "reserved") held += o.qty;
  }
  return (stock.get(sku) ?? 0) - held;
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

function readAll(): string {
  let result = "";
  while (true) {
    const n = Deno.stdin.readSync(buf);
    if (n === null) break;
    result += decoder.decode(buf.subarray(0, n));
  }
  return result;
}

const input = readAll();
const lines = input.split("\n");
const out: string[] = [];

for (const rawLine of lines) {
  const line = rawLine.replace(/\r$/, "");
  if (line.trim() === "") continue;
  const tokens = line.trim().split(/\s+/);
  const cmd = tokens[0];

  if (cmd === "ADD") {
    if (tokens.length !== 3) {
      out.push("ERR bad command");
      continue;
    }
    const sku = tokens[1];
    const q = tokens[2];
    if (!isPositiveInt(q)) {
      out.push("ERR qty");
      continue;
    }
    stock.set(sku, (stock.get(sku) ?? 0) + parseInt(q, 10));
    out.push("OK");
  } else if (cmd === "RESERVE") {
    if (tokens.length !== 4) {
      out.push("ERR bad command");
      continue;
    }
    const order = tokens[1];
    const sku = tokens[2];
    const q = tokens[3];
    if (orders.has(order)) {
      out.push("ERR order exists");
      continue;
    }
    if (!isPositiveInt(q)) {
      out.push("ERR qty");
      continue;
    }
    if (!stock.has(sku)) {
      out.push("ERR unknown sku");
      continue;
    }
    const qty = parseInt(q, 10);
    if (qty > available(sku)) {
      out.push("ERR insufficient");
      continue;
    }
    orders.set(order, { sku, qty, state: "reserved" });
    out.push("OK");
  } else if (cmd === "SHIP") {
    if (tokens.length !== 2) {
      out.push("ERR bad command");
      continue;
    }
    const order = tokens[1];
    const o = orders.get(order);
    if (!o) {
      out.push("ERR unknown order");
      continue;
    }
    if (o.state !== "reserved") {
      out.push("ERR not reserved");
      continue;
    }
    o.state = "shipped";
    stock.set(o.sku, (stock.get(o.sku) ?? 0) - o.qty);
    out.push("OK");
  } else if (cmd === "CANCEL") {
    if (tokens.length !== 2) {
      out.push("ERR bad command");
      continue;
    }
    const order = tokens[1];
    const o = orders.get(order);
    if (!o) {
      out.push("ERR unknown order");
      continue;
    }
    if (o.state !== "reserved") {
      out.push("ERR not reserved");
      continue;
    }
    o.state = "cancelled";
    out.push("OK");
  } else if (cmd === "STOCK") {
    if (tokens.length !== 2) {
      out.push("ERR bad command");
      continue;
    }
    const sku = tokens[1];
    if (!stock.has(sku)) {
      out.push("ERR unknown sku");
      continue;
    }
    out.push(`${available(sku)} ${held(sku)}`);
  } else {
    out.push("ERR bad command");
  }
}

if (out.length > 0) {
  Deno.stdout.writeSync(new TextEncoder().encode(out.join("\n") + "\n"));
}
