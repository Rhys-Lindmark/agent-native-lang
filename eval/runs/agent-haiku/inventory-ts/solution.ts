// Warehouse stock tracker with order reservations.
// Reads commands from stdin (one per line), prints one result line per command.

type OrderState = "reserved" | "shipped" | "cancelled";

interface Order {
  sku: string;
  qty: bigint;
  state: OrderState;
}

// A positive integer with no sign and no leading zero.
const QTY_RE = /^[1-9][0-9]*$/;

// Total units on hand per sku (a sku exists once it has been added).
const stock = new Map<string, bigint>();
// Units currently held by reserved (not yet shipped or cancelled) orders, per sku.
const held = new Map<string, bigint>();
// Every order id ever reserved; ids are never reused.
const orders = new Map<string, Order>();

function parseQty(token: string): bigint | null {
  return QTY_RE.test(token) ? BigInt(token) : null;
}

function available(sku: string): bigint {
  return (stock.get(sku) ?? 0n) - (held.get(sku) ?? 0n);
}

function handle(tokens: string[]): string {
  const cmd = tokens[0];
  const args = tokens.slice(1);

  switch (cmd) {
    case "ADD": {
      if (args.length !== 2) return "ERR bad command";
      const [sku, qToken] = args;
      const qty = parseQty(qToken);
      if (qty === null) return "ERR qty";
      stock.set(sku, (stock.get(sku) ?? 0n) + qty);
      return "OK";
    }

    case "RESERVE": {
      if (args.length !== 3) return "ERR bad command";
      const [orderId, sku, qToken] = args;
      if (orders.has(orderId)) return "ERR order exists";
      const qty = parseQty(qToken);
      if (qty === null) return "ERR qty";
      if (!stock.has(sku)) return "ERR unknown sku";
      if (qty > available(sku)) return "ERR insufficient";
      orders.set(orderId, { sku, qty, state: "reserved" });
      held.set(sku, (held.get(sku) ?? 0n) + qty);
      return "OK";
    }

    case "SHIP": {
      if (args.length !== 1) return "ERR bad command";
      const order = orders.get(args[0]);
      if (order === undefined) return "ERR unknown order";
      if (order.state !== "reserved") return "ERR not reserved";
      order.state = "shipped";
      stock.set(order.sku, (stock.get(order.sku) ?? 0n) - order.qty);
      held.set(order.sku, (held.get(order.sku) ?? 0n) - order.qty);
      return "OK";
    }

    case "CANCEL": {
      if (args.length !== 1) return "ERR bad command";
      const order = orders.get(args[0]);
      if (order === undefined) return "ERR unknown order";
      if (order.state !== "reserved") return "ERR not reserved";
      order.state = "cancelled";
      held.set(order.sku, (held.get(order.sku) ?? 0n) - order.qty);
      return "OK";
    }

    case "STOCK": {
      if (args.length !== 1) return "ERR bad command";
      const sku = args[0];
      if (!stock.has(sku)) return "ERR unknown sku";
      return `${available(sku)} ${held.get(sku) ?? 0n}`;
    }

    default:
      return "ERR bad command";
  }
}

async function readAllStdin(): Promise<string> {
  const chunks: Uint8Array[] = [];
  let total = 0;
  for await (const chunk of Deno.stdin.readable) {
    chunks.push(chunk);
    total += chunk.length;
  }
  const buf = new Uint8Array(total);
  let offset = 0;
  for (const chunk of chunks) {
    buf.set(chunk, offset);
    offset += chunk.length;
  }
  return new TextDecoder().decode(buf);
}

async function writeAllStdout(text: string): Promise<void> {
  const bytes = new TextEncoder().encode(text);
  let written = 0;
  while (written < bytes.length) {
    written += await Deno.stdout.write(bytes.subarray(written));
  }
}

const input = await readAllStdin();
const outLines: string[] = [];
for (const raw of input.split("\n")) {
  const line = raw.trim();
  if (line === "") continue;
  outLines.push(handle(line.split(/\s+/)));
}
await writeAllStdout(outLines.map((l) => l + "\n").join(""));
