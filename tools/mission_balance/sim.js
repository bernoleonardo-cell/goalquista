const m = require('./logic.js');
const { COUNTRIES, MISSIONS, missionStatus, attack, cpuPlan, isOver, winner, newGame, chooseCpuBase, DIFFS } = m;
let seed = 12345; const rand = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
const flipO = o => o === 'me' ? 'cpu' : o === 'cpu' ? 'me' : o;
const flip = G => { const own = {}; COUNTRIES.forEach(c => own[c.id] = flipO(G.own[c.id])); return { ...G, own, missions: { me: G.missions.cpu, cpu: G.missions.me }, myPts: G.cpuPts, cpuPts: G.myPts, last: flipO(G.last) }; };
const skill = DIFFS.pro.skill;
// One move of the side that is 'cpu' in G. Returns [G, extra turn?]
function move(G, st) {
  const plan = cpuPlan(G, rand); if (!plan) return [G, false];
  const ok = rand() < skill[plan.lvl];
  if (ok && G.own[plan.id] === 'me' && plan.lvl >= G.troops[plan.id] && rand() < skill[3]) { st.s = 0; return [{ ...G, last: 'cpu' }, false]; }   // saved
  let [G2] = attack(G, 'cpu', plan.id, plan.lvl, ok, rand);
  st.s = ok ? st.s + 1 : 0; let extra = false;
  if (st.s >= 3) { st.s = 0; const r = rand();
    if (r < 1 / 3) { const mine = COUNTRIES.map(c => c.id).filter(id => G2.own[id] === 'cpu'); const id = mine.sort((a, b) => G2.troops[a] - G2.troops[b])[0]; G2 = { ...G2, troops: { ...G2.troops, [id]: G2.troops[id] + 2 + Math.floor(rand() * 2) } }; }
    else if (r < 2 / 3) extra = true; }
  return [G2, extra];
}
// Game between mission a (player A, perspective 'me') and mission b; A moves first if aFirst.
function game(a, b, aFirst) {
  const ids = COUNTRIES.map(c => c.id), ba = ids[Math.floor(rand() * ids.length)], bb = chooseCpuBase(ba, rand);
  let G = { ...newGame(ba, bb, { me: a, cpu: b }), diff: 'pro' }, sa = { s: 0 }, sb = { s: 0 }, doneA = 0;
  const order = aFirst ? ['A', 'B'] : ['B', 'A'];
  for (let round = 1; round <= 40; round++) {
    for (const who of order) {
      let extra = true;
      while (extra) {
        if (who === 'B') { [G, extra] = move(G, sb); } else { let F; [F, extra] = move(flip(G), sa); G = flip(F); }
        if (isOver(G)) { const w = winner(G); return { w: w === 'me' ? 'A' : w === 'cpu' ? 'B' : 'D', round, missA: missionStatus(G, 'me', a).done }; }
      }
    }
    G = { ...G, round: round + 1 };
  }
  const w = winner(G); return { w: w === 'me' ? 'A' : w === 'cpu' ? 'B' : 'D', round: 41, missA: false };
}
module.exports = { game, rand };
if (require.main === module) {
const N = +process.argv[2] || 1500, ids = MISSIONS.map(x => x.id), res = {};
for (const a of ids) {
  let win = 0, comp = 0, rounds = [];
  for (let i = 0; i < N; i++) {
    const others = ids.filter(x => x !== a), b = others[Math.floor(rand() * others.length)];
    const r = game(a, b, i % 2 === 0);
    if (r.w === 'A') win++; else if (r.w === 'D') win += 0.5;
    if (r.missA) { comp++; rounds.push(r.round); }
  }
  rounds.sort((x, y) => x - y);
  res[a] = { win: win / N, comp: comp / N, med: rounds.length ? rounds[Math.floor(rounds.length / 2)] : null };
}
console.log(JSON.stringify(res));
}
