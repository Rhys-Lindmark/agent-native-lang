const fs = require("fs");
let s = 0n;
for (const t of fs.readFileSync(0, "utf8").split(/\s+/)) if (t) s += BigInt(t);
console.log(s.toString());
