type OrderStatus = "reserved" | "shipped" | "cancelled";

interface Order {
  sku: string;
  qty: number;
  status: OrderStatus;
}

const stock = new Map<string, number>();
const orders = new Map<string, Order>();

const QTY_RE = /^[1-9][0-9]*$/;

function parseQty(s: string): number | null {
  if (!QTY_RE.test(s)) return null;
  return parseInt(s, 10);
}

function available(sku: string): number {
  let held = 0;
  for (const o of orders.values()) {
    if (o.sku === sku && o.status === "reserved") held += o.qty;
  }
  return (stock.get(sku) ?? 0) - held;
}

function held(sku: string): number {
  let h = 0;
  for (const o of orders.values()) {
    if (o.sku === sku && o.status === "reserved") h += o.qty;
  }
  return h;
}

function processLine(line: string): string {
  const tokens = line.split(/\s+/).filter((t) => t.length > 0);
  if (tokens.length === 0) return ""; // shouldn't happen since we skip blanks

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
      const order = tokens[1];
      const sku = tokens[2];
      if (orders.has(order)) return "ERR order exists";
      const q = parseQty(tokens[3]);
      if (q === null) return "ERR qty";
      if (!stock.has(sku)) return "ERR unknown sku";
      if (q > available(sku)) return "ERR insufficient";
      orders.set(order, { sku, qty: q, status: "reserved" });
      return "OK";
    }
    case "SHIP": {
      if (tokens.length !== 2) return "ERR bad command";
      const order = tokens[1];
      const o = orders.get(order);
      if (!o) return "ERR unknown order";
      if (o.status !== "reserved") return "ERR not reserved";
      o.status = "shipped";
      stock.set(o.sku, (stock.get(o.sku) ?? 0) - o.qty);
      return "OK";
    }
    case "CANCEL": {
      if (tokens.length !== 2) return "ERR bad command";
      const order = tokens[1];
      const o = orders.get(order);
      if (!o) return "ERR unknown order";
      if (o.status !== "reserved") return "ERR not reserved";
      o.status = "cancelled";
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
  const buf = new Uint8Array(65536);
  let leftover = "";
  const out: string[] = [];

  const handleLine = (line: string): void => {
    const trimmed = line.trim();
    if (trimmed === "") return;
    out.push(processLine(trimmed));
  };

  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    leftover += decoder.decode(buf.subarray(0, n), { stream: true });
    let idx: number;
    while ((idx = leftover.indexOf("\n")) !== -1) {
      const line = leftover.slice(0, idx);
      leftover = leftover.slice(idx + 1);
      handleLine(line);
    }
  }
  leftover += decoder.decode();
  if (leftover.length > 0) {
    handleLine(leftover);
  }

  if (out.length > 0) {
    await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + "\n"));
  }
}

await main();
