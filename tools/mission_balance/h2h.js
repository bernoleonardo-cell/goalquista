const m = require('./logic.js'); const P = require('./part.json');
const { game, rand } = require('./sim.js');
let wa = 0, n = +process.argv[2] || 20000, fa = 0, fn = 0;
for (let i = 0; i < n; i++) { const a = P.A[Math.floor(rand() * 10)], b = P.B[Math.floor(rand() * 10)], first = i % 2 === 0;
  const r = game(a, b, first); const s = r.w === 'A' ? 1 : r.w === 'D' ? 0.5 : 0; wa += s; if (first) { fa += s; fn++; } }
console.log(JSON.stringify({ halfA_wins: wa / n, halfA_wins_when_moving_first: fa / fn, halfA_wins_when_moving_second: (wa - fa) / (n - fn), n }));
