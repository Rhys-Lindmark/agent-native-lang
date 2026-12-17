/// <reference types="node" />

type Command =
    | { type: "ADD"; sku: string; qty: number }
    | { type: "RESERVE"; order: string; sku: string; qty: number }
    | { type: "SHIP"; order: string }
    | { type: "CANCEL"; order: string }
    | { type: "STOCK"; sku: string };

type OrderStatus = "reserved" | "shipped" | "cancelled";

interface Warehouse {
    stock: Record<string, number>;
    reserved: Record<string, Record<string, number>>; // sku -> {order: qty}
    orders: Record<string, OrderStatus>;
}

function parseCommand(line: string): Command | "skip" | "invalid" {
    const tokens = line.trim().split(/\s+/).filter(Boolean);
    if (tokens.length === 0) return "skip";

    const [cmd, ...rest] = tokens;
    switch (cmd) {
        case "ADD": {
            if (rest.length !== 2) return "invalid";
            const [sku, qtyStr] = rest;
            if (!/^[1-9]\d*$/.test(qtyStr)) return "invalid";
            const qty = parseInt(qtyStr, 10);
            return { type: "ADD", sku, qty };
        }
        case "RESERVE": {
            if (rest.length !== 3) return "invalid";
            const [order, sku, qtyStr] = rest;
            if (!/^[1-9]\d*$/.test(qtyStr)) return "invalid";
            const qty = parseInt(qtyStr, 10);
            return { type: "RESERVE", order, sku, qty };
        }
        case "SHIP": {
            if (rest.length !== 1) return "invalid";
            const [order] = rest;
            return { type: "SHIP", order };
        }
        case "CANCEL": {
            if (rest.length !== 1) return "invalid";
            const [order] = rest;
            return { type: "CANCEL", order };
        }
        case "STOCK": {
            if (rest.length !== 1) return "invalid";
            const [sku] = rest;
            return { type: "STOCK", sku };
        }
        default:
            return "invalid";
    }
}

function processCommand(warehouse: Warehouse, cmd: Command): string {
    switch (cmd.type) {
        case "ADD": {
            warehouse.stock[cmd.sku] = (warehouse.stock[cmd.sku] || 0) + cmd.qty;
            return "OK";
        }
        case "RESERVE": {
            if (warehouse.orders[cmd.order] !== undefined) return "ERR order exists";

            if (!/^[1-9]\d*$/.test(cmd.qty.toString())) return "ERR qty";
            if (warehouse.stock[cmd.sku] === undefined) return "ERR unknown sku";

            const available = warehouse.stock[cmd.sku] - (warehouse.reserved[cmd.sku]?.["total"] || 0);
            if (cmd.qty > available) return "ERR insufficient";

            warehouse.orders[cmd.order] = "reserved";
            warehouse.reserved[cmd.sku] = (warehouse.reserved[cmd.sku] || {});
            warehouse.reserved[cmd.sku][cmd.order] = (warehouse.reserved[cmd.sku][cmd.order] || 0) + cmd.qty;
            warehouse.reserved[cmd.sku]["total"] = (warehouse.reserved[cmd.sku]["total"] || 0) + cmd.qty;

            return "OK";
        }
        case "SHIP": {
            if (warehouse.orders[cmd.order] === undefined) return "ERR unknown order";
            if (warehouse.orders[cmd.order] !== "reserved") return "ERR not reserved";

            warehouse.orders[cmd.order] = "shipped";

            // Find the SKU that was reserved for this order
            let foundSku = "";
            for (const sku in warehouse.reserved) {
                if (warehouse.reserved[sku][cmd.order] !== undefined) {
                    foundSku = sku;
                    break;
                }
            }

            if (foundSku) {
                const reservedForOrder = warehouse.reserved[foundSku][cmd.order];
                warehouse.stock[foundSku] -= reservedForOrder;
                delete warehouse.reserved[foundSku][cmd.order];
                warehouse.reserved[foundSku]["total"] -= reservedForOrder;
            }

            return "OK";
        }
        case "CANCEL": {
            if (warehouse.orders[cmd.order] === undefined) return "ERR unknown order";
            if (warehouse.orders[cmd.order] !== "reserved") return "ERR not reserved";

            warehouse.orders[cmd.order] = "cancelled";

            // Find the SKU that was reserved for this order
            let foundSku = "";
            for (const sku in warehouse.reserved) {
                if (warehouse.reserved[sku][cmd.order] !== undefined) {
                    foundSku = sku;
                    break;
                }
            }

            if (foundSku) {
                const reservedForOrder = warehouse.reserved[foundSku][cmd.order];
                warehouse.stock[foundSku] += reservedForOrder;
                delete warehouse.reserved[foundSku][cmd.order];
                warehouse.reserved[foundSku]["total"] -= reservedForOrder;
            }

            return "OK";
        }
        case "STOCK": {
            if (warehouse.stock[cmd.sku] === undefined) return "ERR unknown sku";

            const reservedTotal = warehouse.reserved[cmd.sku]?.["total"] || 0;
            const available = warehouse.stock[cmd.sku] - reservedTotal;
            return `${available} ${reservedTotal}`;
        }
    }
}

function main() {
    const warehouse: Warehouse = {
        stock: {},
        reserved: {},
        orders: {}
    };

    process.stdin.setEncoding("utf8");
    process.stdin.on("data", (chunk) => {
        const lines = chunk.toString().split("\n");
        for (const line of lines) {
            const cmd = parseCommand(line);
            if (cmd === "skip") continue;
            if (cmd === "invalid") {
                console.log("ERR bad command");
                continue;
            }

            const result = processCommand(warehouse, cmd);
            console.log(result);
        }
    });

    process.stdin.on("end", () => {
        process.exit(0);
    });
}

main();
