// Warehouse stock tracker
// Deno 2, strict mode, no npm packages.

type OrderState = "reserved" | "shipped" | "cancelled";

interface Order {
  sku: string;
  qty: number;
  state: OrderState;
}

const stock = new Map<string, number>(); // total units added (never decreases except on ship? Actually stock = available + reserved)
// We track: totalStock (units physically in warehouse, including reserved),
// and reserved per sku. Available = totalStock - reserved.
const totalStock = new Map<string, number>();
const reservedBySku = new Map<string, number>();
const orders = new Map<string, Order>();

function isPositiveIntNoLeadingZero(s: string): boolean {
  if (!/^[1-9][0-9]*$/.test(s)) return false;
  const n = Number(s);
  return Number.isSafeInteger(n) && n > 0;
}

function out(line: string): void {
  console.log(line);
}

function handleLine(line: string): void {
  const tokens = line.split(" ").filter((t) => t.length > 0);
  // Note: tokens separated by spaces. If line has multiple spaces, filter empties.
  // But "wrong number of tokens" — we should split by single spaces? Task says tokens separated by spaces.
  // We'll split on whitespace runs; blank lines already skipped.
  const cmd = tokens[0];

  if (cmd === undefined) {
    // blank line, skip (handled by caller)
    return;
  }

  switch (cmd) {
    case "ADD": {
      if (tokens.length !== 3) {
        out("ERR bad command");
        return;
      }
      const [, sku, qStr] = tokens;
      if (!isPositiveIntNoLeadingZero(qStr)) {
        out("ERR qty");
        return;
      }
      const q = Number(qStr);
      totalStock.set(sku, (totalStock.get(sku) ?? 0) + q);
      if (!reservedBySku.has(sku)) reservedBySku.set(sku, 0);
      out("OK");
      return;
    }
    case "RESERVE": {
      if (tokens.length !== 4) {
        out("ERR bad command");
        return;
      }
      const [, orderId, sku, qStr] = tokens;
      if (orders.has(orderId)) {
        out("ERR order exists");
        return;
      }
      if (!isPositiveIntNoLeadingZero(qStr)) {
        out("ERR qty");
        return;
      }
      const q = Number(qStr);
      if (!totalStock.has(sku)) {
        out("ERR unknown sku");
        return;
      }
      const total = totalStock.get(sku)!;
      const reserved = reservedBySku.get(sku) ?? 0;
      const available = total - reserved;
      if (q > available) {
        out("ERR insufficient");
        return;
      }
      reservedBySku.set(sku, reserved + q);
      orders.set(orderId, { sku, qty: q, state: "reserved" });
      out("OK");
      return;
    }
    case "SHIP": {
      if (tokens.length !== 2) {
        out("ERR bad command");
        return;
      }
      const [, orderId] = tokens;
      const order = orders.get(orderId);
      if (!order) {
        out("ERR unknown order");
        return;
      }
      if (order.state !== "reserved") {
        out("ERR not reserved");
        return;
      }
      // Ship: units leave stock
      order.state = "shipped";
      const total = totalStock.get(order.sku)!;
      totalStock.set(order.sku, total - order.qty);
      const reserved = reservedBySku.get(order.sku) ?? 0;
      reservedBySku.set(order.sku, reserved - order.qty);
      out("OK");
      return;
    }
    case "CANCEL": {
      if (tokens.length !== 2) {
        out("ERR bad command");
        return;
      }
      const [, orderId] = tokens;
      const order = orders.get(orderId);
      if (!order) {
        out("ERR unknown order");
        return;
      }
      if (order.state !== "reserved") {
        out("ERR not reserved");
        return;
      }
      order.state = "cancelled";
      const reserved = reservedBySku.get(order.sku) ?? 0;
      reservedBySku.set(order.sku, reserved - order.qty);
      out("OK");
      return;
    }
    case "STOCK": {
      if (tokens.length !== 2) {
        out("ERR bad command");
        return;
      }
      const [, sku] = tokens;
      if (!totalStock.has(sku)) {
        out("ERR unknown sku");
        return;
      }
      const total = totalStock.get(sku)!;
      const reserved = reservedBySku.get(sku) ?? 0;
      const available = total - reserved;
      out(`${available} ${reserved}`);
      return;
    }
    default: {
      out("ERR bad command");
      return;
    }
  }
}

async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const buf = new Uint8Array(65536);
  let pending = "";
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    pending += decoder.decode(buf.subarray(0, n), { stream: true });
    let idx: number;
    while ((idx = pending.indexOf("\n")) !== -1) {
      let line = pending.slice(0, idx);
      pending = pending.slice(idx + 1);
      if (line.endsWith("\r")) line = line.slice(0, -1);
      if (line.trim().length === 0) continue;
      handleLine(line);
    }
  }
  pending += decoder.decode();
  if (pending.length > 0) {
    let line = pending;
    if (line.endsWith("\r")) line = line.slice(0, -1);
    if (line.trim().length > 0) handleLine(line);
  }
}

await main();
