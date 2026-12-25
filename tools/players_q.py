# Player questions for the 14 smaller territories (Leonardo, 25 December 2026): where a famous player played,
# where he never played, which club he came from — mostly players who passed through Serie A. 25 per territory.
# Every club list is the full senior career from the player's Wikipedia infobox (tools/clubs_raw.txt, read 25/12/2026).
# A "never played" answer is checked against the whole list, and also against any listed club whose name contains it
# (so "Real Madrid" is never offered for a player who was at "Real Madrid C").
import json, random, sys

rnd = random.Random(20261225)
ITALY = ['Juventus', 'Inter', 'Milan', 'Roma', 'Lazio', 'Napoli', 'Fiorentina', 'Atalanta', 'Torino', 'Bologna', 'Sampdoria', 'Genoa',
         'Udinese', 'Parma', 'Hellas Verona', 'Brescia', 'Cagliari', 'Palermo', 'Bari', 'Sassuolo', 'Empoli', 'Venezia', 'Spezia',
         'Livorno', 'Piacenza', 'Salernitana', 'Benevento', 'Ascoli', 'Cesena', 'Como', 'SPAL', 'Treviso', 'Rimini', 'Ancona']
ART = {'Juventus': 'alla', 'Inter': "all'", 'Milan': 'al', 'Roma': 'alla', 'Lazio': 'alla', 'Napoli': 'al', 'Fiorentina': 'alla',
       'Atalanta': "all'", 'Torino': 'al', 'Bologna': 'al', 'Sampdoria': 'alla', 'Genoa': 'al', 'Udinese': "all'", 'Parma': 'al',
       'Hellas Verona': "all'", 'Brescia': 'al', 'Palermo': 'al', 'Bari': 'al', 'Sassuolo': 'al', 'Venezia': 'al', 'Piacenza': 'al',
       'Liverpool': 'al', 'Real Madrid': 'al', 'Bayern Munich': 'al', 'Manchester United': 'al', 'Chelsea': 'al', 'Manchester City': 'al',
       'Aston Villa': "all'", 'Barcelona': 'al', 'Ajax': "all'", 'Celtic': 'al'}
IT_NAME = {'Bayern Munich': 'Bayern Monaco', 'Barcelona': 'Barcellona', 'Red Star Belgrade': 'Stella Rossa', 'Sporting CP': 'Sporting Lisbona',
           'Dynamo Kyiv': 'Dinamo Kiev', 'Shakhtar Donetsk': 'Shakhtar Donetsk', 'Steaua București': 'Steaua Bucarest',
           'Dinamo București': 'Dinamo Bucarest', 'Sparta Prague': 'Sparta Praga', 'Slavia Prague': 'Slavia Praga', 'Dukla Prague': 'Dukla Praga',
           'Austria Wien': 'Austria Vienna', 'Rapid Wien': 'Rapid Vienna', 'Werder Bremen': 'Werder Brema', 'Köln': 'Colonia',
           'Borussia Mönchengladbach': 'Borussia Mönchengladbach', 'Sevilla': 'Siviglia', 'Marseille': 'Marsiglia', 'Lille': 'Lille',
           'Anderlecht': 'Anderlecht', 'Club Brugge': 'Club Brugge', 'Copenhagen': 'Copenaghen', 'Legia Warsaw': 'Legia Varsavia'}
BIG = ['Real Madrid', 'Barcelona', 'Bayern Munich', 'Manchester United', 'Chelsea', 'Arsenal', 'Liverpool', 'Paris Saint-Germain', 'Ajax',
       'Benfica', 'Porto', 'Borussia Dortmund', 'Galatasaray', 'Celtic', 'Marseille', 'Monaco', 'Atlético Madrid', 'Tottenham Hotspur',
       'Manchester City', 'Fenerbahçe', 'Olympiacos', 'Dinamo Zagreb', 'Red Star Belgrade', 'Dynamo Kyiv', 'Anderlecht', 'Club Brugge',
       'Rangers', 'Newcastle United', 'Leeds United', 'Everton', 'Aston Villa', 'Valencia', 'Sevilla', 'Lyon', 'PSV Eindhoven', 'Feyenoord',
       'Wolfsburg', 'Bayer Leverkusen', 'Schalke 04', 'Werder Bremen', 'Hamburger SV', 'Beşiktaş']
# Club a non-Serie A player is asked about for "which club did he join X from".
TARGET = {'Kenny Dalglish': 'Liverpool', 'Gareth Bale': 'Real Madrid', 'Robert Lewandowski': 'Bayern Munich', 'Roy Keane': 'Manchester United',
          'Damien Duff': 'Chelsea', 'Shay Given': 'Manchester City', 'Paul McGrath': 'Aston Villa', 'Denis Irwin': 'Manchester United',
          'Andreas Herzog': 'Bayern Munich', 'Hans Krankl': 'Barcelona', 'Marcel Sabitzer': 'Bayern Munich', 'Angelos Charisteas': 'Ajax',
          'Arda Turan': 'Barcelona', 'Mark Hughes': 'Barcelona'}
NO_FROM = {'Ethan Ampadu', 'Pavel Nedvěd', 'Merih Demiral', 'Nainggolan', 'Radja Nainggolan', 'Piotr Zieliński', 'Kenan Yıldız', 'Dejan Kulusevski'}
NAMES = {'SUI': ('Switzerland', 'Svizzera'), 'AUT': ('Austria', 'Austria'), 'SCO': ('Scotland', 'Scozia'), 'WAL': ('Wales', 'Galles'),
         'IRL': ('Ireland', 'Irlanda'), 'BEL': ('Belgium', 'Belgio'), 'POL': ('Poland', 'Polonia'), 'CEU': ('Central Europe', 'Europa centrale'),
         'BAL': ('Balkans', 'Balcani'), 'GRE': ('Greece', 'Grecia'), 'TUR': ('Turkey', 'Turchia'), 'CRO': ('Croatia', 'Croazia'),
         'REU': ('Rest of Europe', "Resto d'Europa"), 'SCA': ('Scandinavia', 'Scandinavia')}

rows = []
for line in open(sys.argv[1], encoding='utf-8'):
    if line.startswith('#') or not line.strip(): continue
    t, n, cl = line.strip().split('|')
    rows.append((t, n, [c.strip() for c in cl.split(';')]))
assert len(rows) == 109, len(rows)
it = lambda c: IT_NAME.get(c, c)
def dedupe(cl):
    out = []
    for c in cl:
        if not out or out[-1] != c: out.append(c)
    return out
def played(c, cl):  # also catches "Real Madrid" against "Real Madrid C", "Inter" against "Inter Zaprešić"
    return any(c == x or c in x or x in c for x in cl)
nation_clubs = {}
for t, n, cl in rows: nation_clubs.setdefault(t, set()).update(cl)
ITALY_TOP = ITALY[:19]  # wrong Italian options come from clubs people know
def distract(cl, k, italian=None, prefer=()):
    if italian: prefer = [c for c in prefer if c in ITALY_TOP]
    pool = list(prefer) + (ITALY_TOP if italian else []) + ([] if italian else BIG)
    if italian is None: pool = list(prefer) + ITALY_TOP + BIG
    seen, out = set(), []
    pool = [c for c in pool if c not in seen and not seen.add(c)]
    head, tail = pool[:len(prefer)], pool[len(prefer):]
    rnd.shuffle(head); rnd.shuffle(tail)
    for c in head + tail:
        if not played(c, cl) and c not in out: out.append(c)
        if len(out) == k: return out
    raise SystemExit(f'not enough distractors for {cl}')
def place(right, wrong):
    o = list(wrong); k = rnd.randrange(4); o.insert(k, right); return o, k

OUT, COUNT = {}, {}
def add(t, lvl, en, itx, o, a, n, cl):
    assert len(set(o)) == 4
    k = COUNT[t] = COUNT.get(t, 0) + 1
    path = ' → '.join(dedupe(cl)); path_it = ' → '.join(it(c) for c in dedupe(cl))
    OUT.setdefault(t, []).append({'id': f'PL-{t}-{k:02d}', 'lvl': lvl, 'text': en, 'o': o, 'a': a,
        'fact': f"{n}'s clubs: {path}.", 'src': f'Wikipedia, {n} (senior career)',
        'it': {'text': itx, 'o': [it(x) for x in o], 'fact': f'I club di {n}: {path_it}.'}})

for t in NAMES:
    cands = []
    for _, n, cl in [r for r in rows if r[0] == t]:
        its = [c for c in dedupe(cl) if c in ITALY]
        fors = [c for c in dedupe(cl) if c not in ITALY]
        qs = []
        if its:  # A: an Italian club he played for
            right = rnd.choice(its)
            qs.append((2, f'Which of these Italian clubs did {n} play for?', f'In quale di queste squadre italiane ha giocato {n}?',
                       right, distract(cl, 3, italian=True)))
        # B: a club he never played for at senior level
        mine = list(dict.fromkeys(cl))
        known = [c for c in mine if c in ITALY or c in BIG]; rest = [c for c in mine if c not in known]
        rnd.shuffle(known); rnd.shuffle(rest)
        mine3 = (known + rest)[:3] if len(mine) >= 3 else None
        if mine3 and len(set(mine3)) == 3:
            never = distract(cl, 1, italian=None, prefer=[c for c in nation_clubs[t] if c in ITALY_TOP or c in BIG])[0]
            qs.append((3, f'Which of these clubs did {n} never play for at senior level?', f'In quale di queste squadre {n} non ha mai giocato in prima squadra?',
                       never, mine3))
        # C: which club he came from
        tgt = its[0] if its else TARGET.get(n)
        if tgt and n not in NO_FROM:
            d = dedupe(cl); i = d.index(tgt)
            if i > 0 and d[i - 1] not in ITALY:
                prev = d[i - 1]
                wrong = distract(cl, 3, italian=False, prefer=[c for c in nation_clubs[t] if c not in ITALY])
                a_it = ART.get(tgt, 'al')
                sp = '' if a_it.endswith("'") else ' '
                qs.append((3, f'Which club did {n} join {tgt} from?', f'Da quale squadra arrivò {n} {a_it}{sp}{it(tgt)}?', prev, wrong))
        # D: a club outside Italy he played for
        if fors and its:
            right = rnd.choice(fors)
            qs.append((2, f'Which of these clubs outside Italy did {n} play for?', f"In quale di queste squadre fuori dall'Italia ha giocato {n}?",
                       right, distract(cl, 3, italian=False, prefer=[c for c in nation_clubs[t] if c not in ITALY])))
        elif fors and not its:
            right = rnd.choice(fors)
            qs.append((2, f'Which of these clubs did {n} play for?', f'In quale di queste squadre ha giocato {n}?',
                       right, distract(cl, 3, italian=False, prefer=[c for c in nation_clubs[t] if c not in ITALY])))
        cands.append((n, cl, qs))
    # Take questions round-robin across players until 25; if short, a second "never played" set per player.
    picked, r = [], 0
    while len(picked) < 25:
        progress = False
        for n, cl, qs in cands:
            if r < len(qs) and len(picked) < 25: picked.append((n, cl, qs[r])); progress = True
        r += 1
        if not progress:
            for n, cl, _ in cands:
                if len(picked) >= 25: break
                mine = dedupe(cl)
                if len(set(mine)) < 3: continue
                never = distract(cl, 1, italian=None)[0]
                picked.append((n, cl, (3, f'Which of these clubs did {n} never play for at senior level?',
                               f'In quale di queste squadre {n} non ha mai giocato in prima squadra?', never, rnd.sample(list(dict.fromkeys(mine)), 3))))
    for n, cl, (lvl, en, itx, right, wrong) in picked:
        o, a = place(right, wrong)
        # self-checks: the right answer is right and every wrong option is wrong
        if 'never play' in en:
            assert not played(right, cl) and all(w in cl for w in wrong), (n, right, wrong)
        elif 'join' in en:
            assert right in cl and all(not played(w, cl) for w in wrong), (n, right, wrong)
        else:
            assert right in cl and all(not played(w, cl) for w in wrong), (n, right, wrong)
        add(n and [x[0] for x in rows if x[1] == n][0], lvl, en, itx, o, a, n, cl)

assert all(v == 25 for v in COUNT.values()) and len(COUNT) == 14, COUNT
p = sys.argv[2]; X = json.load(open(p, encoding='utf-8'))
X['PLAYERS_Q'] = OUT
json.dump(X, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(sum(COUNT.values()), COUNT)
