// Live check of database.rules.json on the real database (Leonardo, 28 December 2026). Run in the console of
// goalquista.com once the rules are published: three anonymous users (host, guest, outsider) on throwaway rooms,
// deleted at the end. Every line says what should happen and what did.
(async () => {
  const load = src => new Promise((ok, ko) => { const s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = ko; document.head.appendChild(s); });
  if (typeof firebase === 'undefined' || !firebase.database) { for (const f of ['app', 'auth', 'database']) await load(`/vendor/firebase-${f}-compat.js`); }
  const mk = async n => { const a = firebase.apps.find(x => x.name === n) || firebase.initializeApp(window.GQ_FB, n); await a.auth().signInAnonymously(); return { app: a, uid: a.auth().currentUser.uid, db: a.database() }; };
  const H = await mk('rt-h'), G = await mk('rt-g'), X = await mk('rt-x');
  const TS = firebase.database.ServerValue.TIMESTAMP, out = [];
  const t = async (name, expectOk, f) => { let ok; try { await f(); ok = true; } catch (e) { ok = false; } out.push((ok === expectOk ? 'PASS ' : 'FAIL ') + name + (ok ? ' (allowed)' : ' (refused)')); };
  const S = (seq, by, kind, turn, extra = {}) => ({ seq, by, kind, turn, v: 2, G: { round: 1 }, at: TS, ...extra });
  const R1 = 'QZRA', R2 = 'QZRB', OLD = 'QZRC';
  const room = (u, half = 0) => ({ created: TS, host: { uid: u, name: 'Host' }, half, v: 2 });

  await t('old-version room (no v) refused', false, () => H.db.ref('rooms/' + OLD).set({ created: TS, host: { uid: H.uid, name: 'Old' } }));
  await t('host creates a room', true, () => H.db.ref('rooms/' + R1).set(room(H.uid)));
  await t('guest joins', true, () => G.db.ref('rooms/' + R1 + '/guest').set({ uid: G.uid, name: 'Guest' }));
  // Missions
  await t('host cards from the other half refused', false, () => H.db.ref(`missions/${R1}/a/offers`).set(['ucl', 'isles', 'med']));
  await t('host cards from own half', true, () => H.db.ref(`missions/${R1}/a/offers`).set(['wc', 'euros', 'ko']));
  await t('host cards drawn again refused', false, () => H.db.ref(`missions/${R1}/a/offers`).set(['fort', 'army', 'chain']));
  await t('guest cards from own half', true, () => G.db.ref(`missions/${R1}/b/offers`).set(['ucl', 'isles', 'med']));
  await t('guest writes host cards refused', false, () => G.db.ref(`missions/${R1}/a/pick`).set('wc'));
  await t('guest pick not among its cards refused', false, () => G.db.ref(`missions/${R1}/b/pick`).set('north'));
  await t('guest picks', true, () => G.db.ref(`missions/${R1}/b/pick`).set('isles'));
  await t('host picks', true, () => H.db.ref(`missions/${R1}/a/pick`).set('wc'));
  await t('host changes its pick refused', false, () => H.db.ref(`missions/${R1}/a/pick`).set('euros'));
  await t('guest reads host mission during the game refused', false, () => G.db.ref(`missions/${R1}/a`).once('value'));
  await t('host reads its own mission', true, () => H.db.ref(`missions/${R1}/a`).once('value'));
  // Live question and turns
  const L = (by, key, p, s) => ({ by, key, p, s, terr: 'ESP', lvl: 2, k: 'atk', t: 20, hide: [], at: TS });
  await t('host shows its kick-off question', true, () => H.db.ref(`rooms/${R1}/live`).set(L('a', 'K1', -2, 0)));
  await t('guest writes the live question out of turn refused', false, () => G.db.ref(`rooms/${R1}/live`).set(L('b', 'X', -2, 0)));
  await t('host swaps an unanswered question refused', false, () => H.db.ref(`rooms/${R1}/live`).set(L('a', 'K2', -2, 0)));
  await t('host answers', true, () => H.db.ref(`rooms/${R1}/live`).set(L('a', 'K1', 1, 0)));
  await t('host changes its answer refused', false, () => H.db.ref(`rooms/${R1}/live`).set(L('a', 'K1', 2, 0)));
  await t('host deletes its question while on turn refused', false, () => H.db.ref(`rooms/${R1}/live`).remove());
  await t('guest writes the first move refused', false, () => G.db.ref(`rooms/${R1}/state`).set(S(1, 'b', 'base', 'a')));
  await t('host move without version refused', false, () => H.db.ref(`rooms/${R1}/state`).set({ seq: 1, by: 'a', kind: 'base', turn: 'b', G: {}, at: TS }));
  await t('host base (move 1)', true, () => H.db.ref(`rooms/${R1}/state`).set(S(1, 'a', 'base', 'b')));
  await t('host deletes its question after the turn passed', true, () => H.db.ref(`rooms/${R1}/live`).remove());
  await t('host moves again out of turn refused', false, () => H.db.ref(`rooms/${R1}/state`).set(S(2, 'a', 'turn', 'b')));
  await t('guest writes a wrong move number refused', false, () => G.db.ref(`rooms/${R1}/state`).set(S(5, 'b', 'base', 'a')));
  await t('guest pretends to be the host refused', false, () => G.db.ref(`rooms/${R1}/state`).set(S(2, 'a', 'base', 'a')));
  await t('guest base (move 2)', true, () => G.db.ref(`rooms/${R1}/state`).set(S(2, 'b', 'base', 'a')));
  await t('host attack question', true, () => H.db.ref(`rooms/${R1}/live`).set(L('a', 'A1', -2, 2)));
  await t('host answers it wrong', true, () => H.db.ref(`rooms/${R1}/live`).set(L('a', 'A1', 0, 2)));
  await t('host new question after an answer (VAR, extra turn)', true, () => H.db.ref(`rooms/${R1}/live`).set(L('a', 'A2', -2, 2)));
  await t('host shot (move 3), the turn goes to the defender', true, () => H.db.ref(`rooms/${R1}/state`).set(S(3, 'a', 'shot', 'b', { move: { id: 'ESP', lvl: 3 } })));
  await t('defender shows its save question', true, () => G.db.ref(`rooms/${R1}/live`).set(L('b', 'D1', -2, 3)));
  await t('defender save (move 4), keeps the turn', true, () => G.db.ref(`rooms/${R1}/state`).set(S(4, 'b', 'save', 'b')));
  await t('attacker plays a turn after the save refused', false, () => H.db.ref(`rooms/${R1}/state`).set(S(5, 'a', 'turn', 'b')));
  await t('attacker ends the game after the save (its mission done)', true, () => H.db.ref(`rooms/${R1}/state`).set(S(5, 'a', 'over', 'a', { win: 'a' })));
  await t('a move after the end refused', false, () => G.db.ref(`rooms/${R1}/state`).set(S(6, 'b', 'turn', 'a')));
  await t('guest reads the host mission after the end', true, () => G.db.ref(`missions/${R1}/a/pick`).once('value'));
  await t('outsider reads the host mission after the end refused', false, () => X.db.ref(`missions/${R1}/a/pick`).once('value'));
  // Forfeit and quit
  await t('guest quits out of turn in a third room', true, async () => { await H.db.ref('rooms/QZRD').set(room(H.uid)); await G.db.ref('rooms/QZRD/guest').set({ uid: G.uid, name: 'Guest' }); await H.db.ref('rooms/QZRD/state').set(S(1, 'a', 'base', 'b')); await G.db.ref('rooms/QZRD/state').set(S(2, 'b', 'base', 'a')); await G.db.ref('rooms/QZRD/state').set(S(3, 'b', 'quit', 'a')); await H.db.ref('rooms/QZRD').remove(); });
  await t('second room', true, () => H.db.ref('rooms/' + R2).set(room(H.uid, 1)));
  await t('guest joins it', true, () => G.db.ref('rooms/' + R2 + '/guest').set({ uid: G.uid, name: 'Guest' }));
  await t('host cards from half 1 when the room says half 1', true, () => H.db.ref(`missions/${R2}/a/offers`).set(['ucl', 'twelve', 'iron']));
  await t('host base', true, () => H.db.ref(`rooms/${R2}/state`).set(S(1, 'a', 'base', 'b')));
  await t('guest base, the turn goes to the host', true, () => G.db.ref(`rooms/${R2}/state`).set(S(2, 'b', 'base', 'a')));
  await t('host is here', true, () => H.db.ref(`rooms/${R2}/on/a`).set(true));
  await t('guest claims a forfeit while the host is here refused', false, () => G.db.ref(`rooms/${R2}/state`).set(S(3, 'b', 'forfeit', 'b', { win: 'b' })));
  await t('host goes away', true, () => H.db.ref(`rooms/${R2}/on/a`).remove());
  await t('guest wins by forfeit once the host is away', true, () => G.db.ref(`rooms/${R2}/state`).set(S(3, 'b', 'forfeit', 'b', { win: 'b' })));
  // Cleanup (host)
  for (const c of [R1, R2]) {
    await t('cleanup chats ' + c, true, () => H.db.ref('chats/' + c).remove());
    await t('cleanup missions ' + c, true, () => H.db.ref('missions/' + c).remove());
    await t('cleanup room ' + c, true, () => H.db.ref('rooms/' + c).remove());
  }
  for (const a of [H, G, X]) { await a.app.auth().signOut(); await a.app.delete(); }
  return out;
})()
