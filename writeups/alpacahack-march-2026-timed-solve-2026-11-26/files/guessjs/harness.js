// Independent model of the challenge logic for payload testing (not the challenge file).
const fs = require("node:fs");
const guess = fs.readFileSync(process.argv[2], "utf8").split("\n")[0];
const S = Array.from({ length: 16 }, () => "abcdefghijklmnopqrstuvwxyz"[Math.floor(Math.random() * 26)]).join("");
globalThis[S] = 0;
const r = Function(guess, `if (${S} === 1337) { return "WIN"; } else { return "Failed..."; }`)(1337);
console.log(S, r);
