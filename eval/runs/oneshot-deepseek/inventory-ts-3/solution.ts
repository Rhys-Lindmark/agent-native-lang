type Order = { sku: string; qty: number; status: "reserved" | "shipped" | "cancelled" };
const stock = new Map<string, number>();
const orders = new Map<string, Order>();

function isPositiveInt(s: string): boolean {
  return /^[1-9][0-9]*$/.test(s);
}

function available(sku: string): number {
  let held = 0;
  for (const o of orders.values()) {
    if (o.status === "reserved" && o.sku === sku) held += o.qty;
  }
  return (stock.get(sku) ?? 0) - held;
}

const decoder = new TextDecoder();
let buf = "";
const chunks: Uint8Array[] = [];
const temp = new Uint8Array(65536);
while (true) {
  const n = await Deno.stdin.read(temp);
  if (n === null) break;
  chunks.push(temp.slice(0, n));
}
for (const c of chunks) buf += decoder.decode(c);

const out: string[] = [];
for (const rawLine of buf.split("\n")) {
  const line = rawLine.trim();
  if (line === "") continue;
  const tokens = line.split(/\s+/);
  const cmd = tokens[0];

  if (cmd === "ADD") {
    if (tokens.length !== 3) { out.push("ERR bad command"); continue; }
    const sku = tokens[1];
    const q = tokens[2];
    if (!isPositiveInt(q)) { out.push("ERR qty"); continue; }
    stock.set(sku, (stock.get(sku) ?? 0) + Number(q));
    out.push("OK");
  } else if (cmd === "RESERVE") {
    if (tokens.length !== 4) { out.push("ERR bad command"); continue; }
    const order = tokens[1];
    const sku = tokens[2];
    const q = tokens[3];
    if (orders.has(order)) { out.push("ERR order exists"); continue; }
    if (!isPositiveInt(q)) { out.push("ERR qty"); continue; }
    if (!stock.has(sku)) { out.push("ERR unknown sku"); continue; }
    const qty = Number(q);
    if (qty > available(sku)) { out.push("ERR insufficient"); continue; }
    orders.set(order, { sku, qty, status: "reserved" });
    out.push("OK");
  } else if (cmd === "SHIP") {
    if (tokens.length !== 2) { out.push("ERR bad command"); continue; }
    const order = tokens[1];
    const o = orders.get(order);
    if (!o) { out.push("ERR unknown order"); continue; }
    if (o.status !== "reserved") { out.push("ERR not reserved"); continue; }
    stock.set(o.sku, (stock.get(o.sku) ?? 0) - o.qty);
    o.status = "shipped";
    out.push("OK");
  } else if (cmd === "CANCEL") {
    if (tokens.length !== 2) { out.push("ERR bad command"); continue; }
    const order = tokens[1];
    const o = orders.get(order);
    if (!o) { out.push("ERR unknown order"); continue; }
    if (o.status !== "reserved") { out.push("ERR not reserved"); continue; }
    o.status = "cancelled";
    out.push("OK");
  } else if (cmd === "STOCK") {
    if (tokens.length !== 2) { out.push("ERR bad command"); continue; }
    const sku = tokens[1];
    if (!stock.has(sku)) { out.push("ERR unknown sku"); continue; }
    out.push(`${available(sku)} ${(stock.get(sku) ?? 0) - available(sku)}`);
  } else {
    out.push("ERR bad command");
  }
}

if (out.length > 0) {
  await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + "\n"));
}
