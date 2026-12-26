# True-or-false questions (Leonardo, 26 December 2026): 10 per territory, mostly easy. For the 14 smaller territories
# they are about famous players (where they played, role, national team, trophies); for the others about the
# sticker legends. Every statement is built from data already checked against Wikipedia:
#   - tools/clubs_raw.txt: full senior club careers (infoboxes, 25/12/2026) — the only source used for "never played";
#   - STICKER_INFO in the game file: role, career years, caps and goals, major trophies (24/12/2026).
# A "false" trophy statement is only made for World Cup, Euro and Ballon d'Or, and only for players whose
# international or club career is over (so it cannot turn true later).
# Usage: python3 tools/tf_q.py game.dc.html tools/clubs_raw.txt questions-extra.json
import json, random, re, sys, unicodedata

rnd = random.Random(20261226)
game = open(sys.argv[1], encoding='utf-8').read()
SI = json.loads(re.search(r'const STICKER_INFO = (\{.*?\});\n', game).group(1))
st = re.search(r'const STICKERS = (\{[\s\S]*?\n\});', game).group(1)
STK = {}
for t, body in re.findall(r"(\w{3}): \[(.*?)\]", st):
    for n in re.findall(r"'([^']*)'", body):
        STK[n.lstrip('*')] = t
assert len(STK) == len(SI), (len(STK), len(SI))

SMALL = ['SUI', 'AUT', 'SCO', 'WAL', 'IRL', 'BEL', 'POL', 'CEU', 'BAL', 'GRE', 'TUR', 'CRO', 'REU', 'SCA']
TERRS = sorted(set(STK.values()))
assert len(TERRS) == 21 and set(SMALL) <= set(TERRS)

IT_NAME = {'Bayern Munich': 'Bayern Monaco', 'Barcelona': 'Barcellona', 'Red Star Belgrade': 'Stella Rossa', 'Sporting CP': 'Sporting Lisbona',
           'Dynamo Kyiv': 'Dinamo Kiev', 'Steaua București': 'Steaua Bucarest', 'Dinamo București': 'Dinamo Bucarest', 'Sparta Prague': 'Sparta Praga',
           'Slavia Prague': 'Slavia Praga', 'Austria Wien': 'Austria Vienna', 'Rapid Wien': 'Rapid Vienna', 'Werder Bremen': 'Werder Brema',
           'Köln': 'Colonia', 'Sevilla': 'Siviglia', 'Marseille': 'Marsiglia', 'Copenhagen': 'Copenaghen', 'Legia Warsaw': 'Legia Varsavia',
           'Bayern': 'Bayern Monaco', 'Dukla Prague': 'Dukla Praga', 'Ferencváros': 'Ferencváros', 'Atlético Madrid': 'Atlético Madrid'}
FEM = {'Steaua', 'Dinamo', 'Juventus', 'Roma', 'Lazio', 'Fiorentina', 'Sampdoria', 'Atalanta', 'Udinese', 'Salernitana', 'Spezia', 'Stella Rossa', 'Steaua Bucarest',
       'Dinamo Bucarest', 'Dinamo Kiev', 'Dinamo Zagreb', 'Real Sociedad', 'Lokomotiv Moscow', 'Austria Vienna', 'Reggina', 'Ternana', 'Cremonese',
       'Triestina', 'Lucchese', 'Pistoiese', 'Fiorentina'}
it = lambda c: IT_NAME.get(c, c)
def nel(c):
    c = it(c)
    if c in FEM: return ("nell'" if c[0] in 'AEIOUaeiou' else 'nella ') + c
    return ("nell'" if c[0] in 'AEIOUaeiou' else 'nel ') + c
def played(c, cl): return any(c == x or c in x or x in c for x in cl)

ITALY_TOP = ['Juventus', 'Inter', 'Milan', 'Roma', 'Lazio', 'Napoli', 'Fiorentina', 'Atalanta', 'Torino', 'Bologna', 'Sampdoria', 'Genoa',
             'Udinese', 'Parma']
BIG = ['Real Madrid', 'Barcelona', 'Bayern Munich', 'Manchester United', 'Chelsea', 'Arsenal', 'Liverpool', 'Paris Saint-Germain', 'Ajax',
       'Benfica', 'Porto', 'Borussia Dortmund', 'Celtic', 'Manchester City', 'Atlético Madrid', 'Tottenham Hotspur']
rows = []
for line in open(sys.argv[2], encoding='utf-8'):
    if line.startswith('#') or not line.strip(): continue
    t, n, cl = line.strip().split('|')
    rows.append((t, n, [c.strip() for c in cl.split(';')]))

ROLE_IT = {'G': 'portiere', 'D': 'difensore', 'M': 'centrocampista', 'F': 'attaccante'}
ROLE_EN = {'G': 'goalkeeper', 'D': 'defender', 'M': 'midfielder', 'F': 'forward'}
TROPHY = {'wc': ('the World Cup', 'il Mondiale'), 'eu': ('the European Championship', "l'Europeo"), 'bo': ("the Ballon d'Or", "il Pallone d'Oro"),
          'cl': ('the European Cup or Champions League', 'la Coppa dei Campioni o Champions League')}
OUT, COUNT = {}, {}
def add(terr, lvl, en, itx, truth, fact_en, fact_it, src):
    k = COUNT.get(terr, 0) + 1; COUNT[terr] = k
    OUT.setdefault(terr, []).append({'id': f'TF-{terr}-{k:02d}', 'lvl': lvl, 'fmt': 'TF', 'tf': True, 'text': en, 'o': ['True', 'False'],
        'a': 0 if truth else 1, 'fact': ('True: ' if truth else 'False: ') + fact_en, 'src': src,
        'it': {'text': itx, 'o': ['Vero', 'Falso'], 'fact': ('Vero: ' if truth else 'Falso: ') + fact_it}})

WON = {'wc': {'ITA', 'ENG', 'ESP', 'GER', 'FRA'}, 'eu': {'ITA', 'ESP', 'GER', 'FRA', 'NED', 'POR', 'GRE'}}
def sticker_items(n, t):
    """Candidate statements for one sticker legend: (lvl, truth, en, it, fact_en, fact_it)."""
    role, career, clubs, caps, tro = SI[n]
    active = career.startswith('since')
    was_en, was_it = ('plays', 'gioca') if active else ('played', 'giocava')
    out = []
    other = rnd.choice([r for r in 'GDMF' if r != role and (role == 'G' or r != 'G' or True)])
    out.append((1, True, f'{n} {was_en} as a {ROLE_EN[role]}.', f'{n} {was_it} da {ROLE_IT[role]}.',
                f'{n} is a {ROLE_EN[role]}.' if active else f'{n} was a {ROLE_EN[role]}.', f'{n} è un {ROLE_IT[role]}.' if active else f'{n} era un {ROLE_IT[role]}.'))
    out.append((1, False, f'{n} {was_en} as a {ROLE_EN[other]}.', f'{n} {was_it} da {ROLE_IT[other]}.',
                f'{n} is a {ROLE_EN[role]}.' if active else f'{n} was a {ROLE_EN[role]}.', f'{n} è un {ROLE_IT[role]}.' if active else f'{n} era un {ROLE_IT[role]}.'))
    have = {k: v for k, v in tro if k in TROPHY}
    for k in ('wc', 'eu', 'bo', 'cl'):
        if k in have:
            lvl = 1 if k in ('wc', 'eu') else 2
            out.append((lvl, True, f'{n} won {TROPHY[k][0]}.', f'{n} ha vinto {TROPHY[k][1]}.',
                        f'{n} won it in {have[k]}.', f'vinto nel {have[k]}.' if k != 'cl' else f'vinta nel {have[k]}.'))
        # "Never won the World Cup / Euro" only where his country has won it: otherwise the answer is too obvious.
        elif k != 'cl' and not active and (k == 'bo' or caps and t in WON[k]):
            out.append((1 if k != 'bo' else 2, False, f'{n} won {TROPHY[k][0]}.', f'{n} ha vinto {TROPHY[k][1]}.',
                        f'{n} never won {TROPHY[k][0]}.', f'{n} non ha mai vinto {TROPHY[k][1]}.'))
    if caps:
        c, g, span = caps
        for lim in (50, 100):
            if abs(c - lim) >= 15:
                out.append((2, c > lim, f'{n} played more than {lim} games for his national team.', f'{n} ha giocato più di {lim} partite in nazionale.',
                            f'{c} caps ({span}).', f'{c} presenze ({span}).'))
    for c in clubs.split(' · ')[:2]:
        out.append((1, True, f'{n} played for {c}.', f'{n} ha giocato {nel(c)}.', f'his main clubs: {clubs}.', f'i suoi club principali: {", ".join(it(x) for x in clubs.split(" · "))}.'))
    return out

def club_items(n, cl):
    """Statements from a full club career: where he played and where he never did."""
    out, mine = [], list(dict.fromkeys(cl))
    path_en, path_it = ' → '.join(mine), ' → '.join(it(c) for c in mine)
    ital = [c for c in mine if c in ITALY_TOP]
    known = ital + [c for c in mine if c in BIG]
    for c in known[:2]:
        out.append((1 if c in ital else 2, True, f'{n} played for {c}.', f'{n} ha giocato {nel(c)}.', f'his clubs: {path_en}.', f'i suoi club: {path_it}.'))
    nev = [c for c in ITALY_TOP + BIG if not played(c, cl)]
    rnd.shuffle(nev)
    for c in nev[:2]:
        out.append((1 if c in ITALY_TOP else 2, False, f'{n} played for {c}.', f'{n} ha giocato {nel(c)}.', f'his clubs: {path_en}.', f'i suoi club: {path_it}.'))
    return out

for t in TERRS:
    pool = []   # (source, items)
    for n, tt in STK.items():
        if tt == t: pool.append(('Wikipedia, ' + n, sticker_items(n, t)))
    if t in SMALL:
        for tt, n, cl in rows:
            if tt == t: pool.append(('Wikipedia infobox, ' + n, club_items(n, cl)))
    # Ten statements: one or two per player, half true and half false, about 7 easy and 3 medium.
    rnd.shuffle(pool)
    chosen, used_text = [], set()
    want = {(1, True): 4, (1, False): 3, (2, True): 1, (2, False): 2}
    for rnd_pass in range(3):
        for src, items in pool:
            rnd.shuffle(items)
            for it_ in items:
                key = (it_[0], it_[1])
                if want.get(key, 0) > 0 and it_[3] not in used_text and sum(1 for c in chosen if c[1][2].split(' ')[0] == it_[2].split(' ')[0]) < 2 + rnd_pass:
                    chosen.append((src, it_)); used_text.add(it_[3]); want[key] -= 1
                    break
    # Fill any gap with whatever is left, keeping true and false balanced.
    for src, items in pool:
        for it_ in items:
            if len(chosen) >= 10: break
            if it_[3] in used_text: continue
            tr = sum(1 for c in chosen if c[1][1])
            if (it_[1] and tr < 5) or (not it_[1] and len(chosen) - tr < 5):
                chosen.append((src, it_)); used_text.add(it_[3])
    assert len(chosen) == 10, (t, len(chosen))
    for src, (lvl, truth, en, itx, fen, fit) in chosen:
        add(t, lvl, en, itx, truth, fen, fit, src)

tot = sum(len(v) for v in OUT.values())
print(tot, {t: (len(v), sum(q['a'] == 0 for q in v), sum(q['lvl'] == 1 for q in v)) for t, v in OUT.items()})
assert tot == 210
p = sys.argv[3]; X = json.load(open(p, encoding='utf-8'))
X['TF_Q'] = OUT
json.dump(X, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
