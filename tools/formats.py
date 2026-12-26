# Four new question formats, 40 questions each (Leonardo, 24 December 2026):
#   PM  "Più o meno"            which of four players scored more (or fewer) goals in a competition
#   OR  "Metti in ordine"       four events to tap from the oldest to the most recent (seq = right order)
#   XI  "Completa la formazione" nine starters of a final on a pitch, find the two missing ones
#   RS  "Indovina il risultato" the score of a famous match from 2000 on
# Every number, line-up and score below comes from the sources noted in each table.
import json, random, sys

rnd = random.Random(20261224)
OUT = {}
COUNT = {}

def add(fmt, terr, lvl, en, it, o_en, o_it, a, fact_en, fact_it, src, seq=None):
    assert len(o_en) == 4 and len(set(o_en)) == 4, (en, o_en)
    assert len(o_it) == 4 and len(set(o_it)) == 4, (it, o_it)
    k = COUNT.setdefault(fmt, {}).get(terr, 0) + 1
    COUNT[fmt][terr] = k
    q = {'id': f'{fmt}-{terr}-{k:02d}', 'lvl': lvl, 'fmt': fmt, 'text': en, 'o': o_en, 'a': a, 'fact': fact_en,
         'src': src, 'it': {'text': it, 'o': o_it, 'fact': fact_it}}
    if seq is not None:
        q['seq'] = seq
    OUT.setdefault(terr, []).append(q)

def place(right, wrong):
    """Put the right answer at a random position among the wrong ones."""
    k = rnd.randrange(4)
    o = list(wrong)
    o.insert(k, right)
    return o, k

IT_NUM = lambda n: f'{n:,}'.replace(',', '.')

# ---------------------------------------------------------------- PM: più o meno
# Goal totals. F = career in that competition is over, so the total cannot change; A = still active, the total can only grow.
# A wrong option must be F when the question asks "most" (an active player could overtake), the right answer
# must be F when it asks "fewest". Sources: Premier League totals ESPN/NBC Sports 2026; Serie A RSSSF and
# worldfootball.net (Piola 274/280 and Nordahl 224/225 differ by source, so they only meet players far below);
# Bundesliga DFB/bundesliga.com; Champions League UEFA via Wikipedia; World Cup FIFA/Opta.
PL = {'Alan Shearer': (260, 'F'), 'Harry Kane': (213, 'A'), 'Wayne Rooney': (208, 'F'), 'Mohamed Salah': (193, 'A'),
      'Andy Cole': (187, 'F'), 'Sergio Agüero': (184, 'F'), 'Frank Lampard': (177, 'F'), 'Thierry Henry': (175, 'F'),
      'Robbie Fowler': (163, 'F'), 'Jermain Defoe': (162, 'F'), 'Michael Owen': (150, 'F'), 'Les Ferdinand': (149, 'F'),
      'Teddy Sheringham': (146, 'F'), 'Robin van Persie': (144, 'F'), 'Nicolas Anelka': (125, 'F')}
SA = {'Silvio Piola': (274, 'F'), 'Francesco Totti': (250, 'F'), 'Gunnar Nordahl': (225, 'F'), 'Giuseppe Meazza': (216, 'F'),
      'José Altafini': (216, 'F'), 'Antonio Di Natale': (209, 'F'), 'Roberto Baggio': (205, 'F'), 'Kurt Hamrin': (190, 'F'),
      'Giuseppe Signori': (188, 'F'), 'Alessandro Del Piero': (188, 'F')}
BL = {'Gerd Müller': (365, 'F'), 'Robert Lewandowski': (312, 'F'), 'Klaus Fischer': (268, 'F'), 'Jupp Heynckes': (220, 'F'),
      'Manfred Burgsmüller': (213, 'F'), 'Claudio Pizarro': (197, 'F'), 'Ulf Kirsten': (182, 'F'), 'Stefan Kuntz': (179, 'F')}
CL = {'Cristiano Ronaldo': (140, 'F'), 'Lionel Messi': (129, 'F'), 'Robert Lewandowski': (109, 'A'), 'Karim Benzema': (90, 'F'),
      'Kylian Mbappé': (76, 'A'), 'Raúl': (71, 'F'), 'Erling Haaland': (62, 'A'), 'Harry Kane': (58, 'A'), 'Thomas Müller': (57, 'F'),
      'Ruud van Nistelrooy': (56, 'F'), 'Thierry Henry': (50, 'F'), 'Andriy Shevchenko': (48, 'F'), 'Zlatan Ibrahimović': (48, 'F'),
      'Filippo Inzaghi': (46, 'F'), 'Didier Drogba': (44, 'F'), 'Alessandro Del Piero': (42, 'F'), 'Sergio Agüero': (41, 'F'),
      'Fernando Morientes': (33, 'F'), 'Arjen Robben': (31, 'F'), 'Kaká': (30, 'F'), 'Patrick Kluivert': (29, 'F'), 'David Trezeguet': (29, 'F')}
WC = {'Miroslav Klose': (16, 'F'), 'Ronaldo (Brazil)': (15, 'F'), 'Gerd Müller': (14, 'F'), 'Just Fontaine': (13, 'F'), 'Jürgen Klinsmann': (11, 'F')}
BDO = {'Lionel Messi': (8, 'F'), 'Cristiano Ronaldo': (5, 'F'), 'Ronaldinho': (1, 'F'), 'Rodri': (1, 'F'), 'Kaká': (1, 'F'),
       'Luka Modrić': (1, 'F'), 'Karim Benzema': (1, 'F'), 'Eusébio': (1, 'F'), 'Luís Figo': (1, 'F'), 'Rui Costa': (0, 'F')}
# Goals for the national team, retired internationals only, from STICKER_INFO in the game file (Wikipedia, 24/12/2026).
# Used where a question sits in the player's own territory, so that all four options are compatriots (Leonardo, 26/12/2026).
import json as _json, os as _os, re as _re
_game = open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..', 'game.dc.html'), encoding='utf-8').read() \
    if _os.path.exists(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..', 'game.dc.html')) else \
    open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'game.dc.html'), encoding='utf-8').read()
_SI = _json.loads(_re.search(r'const STICKER_INFO = (\{.*?\});\n', _game).group(1))
NT = {n: (v[3][1], 'F') for n, v in _SI.items() if v[3] and not v[1].startswith('since')}
COMP = {
    'NT': (NT, 'goals for their national team', 'gol in nazionale', 'International goals (Wikipedia, player pages, 24/12/2026)'),
    'PL': (PL, 'Premier League goals', 'gol in Premier League', 'Premier League, all-time scorers (ESPN/NBC Sports, 2026)'),
    'SA': (SA, 'Serie A goals', 'gol in Serie A', 'Serie A all-time scorers (RSSSF, worldfootball.net)'),
    'BL': (BL, 'Bundesliga goals', 'gol in Bundesliga', 'Bundesliga all-time scorers (DFB, bundesliga.com)'),
    'CL': (CL, 'Champions League goals', 'gol in Champions League', 'UEFA Champions League all-time scorers (UEFA, via Wikipedia)'),
    'WC': (WC, 'World Cup goals', 'gol ai Mondiali', 'FIFA World Cup all-time scorers (FIFA, Opta)'),
}
PM = [  # (territory, level, competition, mode, four names)
    ('ENG', 1, 'PL', 'most', ['Alan Shearer', 'Wayne Rooney', 'Frank Lampard', 'Michael Owen']),
    ('ENG', 1, 'PL', 'most', ['Wayne Rooney', 'Andy Cole', 'Thierry Henry', 'Robbie Fowler']),
    ('ENG', 2, 'PL', 'most', ['Harry Kane', 'Sergio Agüero', 'Frank Lampard', 'Jermain Defoe']),
    ('ENG', 2, 'PL', 'least', ['Thierry Henry', 'Frank Lampard', 'Robbie Fowler', 'Michael Owen']),
    ('ENG', 2, 'PL', 'most', ['Sergio Agüero', 'Thierry Henry', 'Robin van Persie', 'Teddy Sheringham']),
    ('ENG', 3, 'PL', 'least', ['Alan Shearer', 'Andy Cole', 'Jermain Defoe', 'Les Ferdinand']),
    ('ENG', 3, 'PL', 'most', ['Andy Cole', 'Frank Lampard', 'Robbie Fowler', 'Michael Owen']),
    ('ENG', 2, 'PL', 'most', ['Mohamed Salah', 'Sergio Agüero', 'Frank Lampard', 'Thierry Henry']),
    ('ITA', 1, 'SA', 'most', ['Francesco Totti', 'Roberto Baggio', 'Alessandro Del Piero', 'Antonio Di Natale']),
    ('ITA', 2, 'SA', 'most', ['Silvio Piola', 'Francesco Totti', 'Roberto Baggio', 'Giuseppe Signori']),
    ('ITA', 3, 'SA', 'least', ['Francesco Totti', 'Antonio Di Natale', 'Roberto Baggio', 'Kurt Hamrin']),
    ('ITA', 3, 'SA', 'most', ['Antonio Di Natale', 'Roberto Baggio', 'Kurt Hamrin', 'Alessandro Del Piero']),
    ('ITA', 3, 'SA', 'least', ['Gunnar Nordahl', 'José Altafini', 'Roberto Baggio', 'Alessandro Del Piero']),
    ('ITA', 3, 'SA', 'most', ['Gunnar Nordahl', 'Giuseppe Meazza', 'Roberto Baggio', 'Giuseppe Signori']),
    ('ITA', 3, 'CL', 'most', ['Filippo Inzaghi', 'Alessandro Del Piero', 'Kaká', 'David Trezeguet']),
    ('GER', 1, 'BL', 'most', ['Gerd Müller', 'Robert Lewandowski', 'Klaus Fischer', 'Jupp Heynckes']),
    ('GER', 1, 'BL', 'most', ['Robert Lewandowski', 'Klaus Fischer', 'Manfred Burgsmüller', 'Claudio Pizarro']),
    ('GER', 3, 'BL', 'least', ['Klaus Fischer', 'Jupp Heynckes', 'Manfred Burgsmüller', 'Ulf Kirsten']),
    ('GER', 3, 'BL', 'most', ['Jupp Heynckes', 'Manfred Burgsmüller', 'Claudio Pizarro', 'Stefan Kuntz']),
    ('GER', 2, 'WC', 'most', ['Miroslav Klose', 'Ronaldo (Brazil)', 'Gerd Müller', 'Jürgen Klinsmann']),
    ('GER', 3, 'NT', 'most', ['Miroslav Klose', 'Gerd Müller', 'Jürgen Klinsmann', 'Lothar Matthäus']),
    ('GER', 2, 'CL', 'most', ['Harry Kane', 'Thierry Henry', 'Didier Drogba', 'Andriy Shevchenko']),
    ('POR', 2, 'NT', 'most', ['Eusébio', 'Luís Figo', 'Rui Costa', 'Paulo Futre']),
    ('ESP', 2, 'CL', 'most', ['Raúl', 'Thierry Henry', 'Andriy Shevchenko', 'Fernando Morientes']),
    ('ESP', 1, 'CL', 'most', ['Lionel Messi', 'Karim Benzema', 'Raúl', 'Thomas Müller']),
    ('ESP', 3, 'CL', 'least', ['Cristiano Ronaldo', 'Raúl', 'Karim Benzema', 'Fernando Morientes']),
    ('FRA', 2, 'CL', 'most', ['Karim Benzema', 'Raúl', 'Thierry Henry', 'Ruud van Nistelrooy']),
    ('FRA', 3, 'CL', 'least', ['Thierry Henry', 'Didier Drogba', 'Alessandro Del Piero', 'David Trezeguet']),
    ('FRA', 2, 'CL', 'most', ['Kylian Mbappé', 'Raúl', 'Thierry Henry', 'Ruud van Nistelrooy']),
    ('FRA', 3, 'NT', 'least', ['Thierry Henry', 'Michel Platini', 'Zinedine Zidane', 'Just Fontaine']),
    ('FRA', 3, 'PL', 'least', ['Thierry Henry', 'Nicolas Anelka', 'Frank Lampard', 'Robbie Fowler']),
    ('NED', 2, 'CL', 'most', ['Ruud van Nistelrooy', 'Thierry Henry', 'Didier Drogba', 'Patrick Kluivert']),
    ('NED', 3, 'CL', 'least', ['Ruud van Nistelrooy', 'Arjen Robben', 'Patrick Kluivert', 'Thierry Henry']),
    ('NED', 3, 'NT', 'most', ['Dennis Bergkamp', 'Johan Cruyff', 'Marco van Basten', 'Ruud Gullit']),
    ('REU', 3, 'NT', 'most', ['Andriy Shevchenko', 'Oleg Blokhin', 'Gheorghe Hagi', 'Gheorghe Popescu']),
    ('SCA', 2, 'NT', 'most', ['Zlatan Ibrahimović', 'Henrik Larsson', 'Ole Gunnar Solskjær', 'Brian Laudrup']),
    ('SCA', 3, 'NT', 'least', ['Michael Laudrup', 'Ole Gunnar Solskjær', 'Brian Laudrup', 'Zlatan Ibrahimović']),
    ('POL', 2, 'NT', 'most', ['Grzegorz Lato', 'Kazimierz Deyna', 'Zbigniew Boniek', 'Jakub Błaszczykowski']),
]
BDO_PM = [  # Ballon d'Or wins: 2009-12, 2015, 2019, 2021, 2023 Messi; 2008, 2013-14, 2016-17 Ronaldo (France Football)
    ('ESP', 1, ['Lionel Messi', 'Cristiano Ronaldo', 'Ronaldinho', 'Rodri']),
    ('POR', 1, ['Cristiano Ronaldo', 'Eusébio', 'Luís Figo', 'Rui Costa']),
]
IT_NAME = {'Ronaldo (Brazil)': 'Ronaldo (Brasile)'}
def num(table, n, en):
    v, st = table[n]
    return f'{v}' if st == 'F' else (f'{v}+' if en else f'{v}+')
for terr, lvl, comp, mode, names in PM:
    table, what_en, what_it, src = COMP[comp]
    vals = [table[n][0] for n in names]
    assert len(set(vals)) == 4, names
    best = max(vals) if mode == 'most' else min(vals)
    right = names[vals.index(best)]
    others = sorted(v for v in vals if v != best)
    gap = min(abs(best - v) for v in others)
    assert gap >= 1
    for n in names:
        if mode == 'most' and n != right: assert table[n][1] == 'F', (n, names)
        if mode == 'least' and n == right: assert table[n][1] == 'F', (n, names)
    # Piola and Nordahl differ by source by a few goals: keep them far from the others.
    if 'Silvio Piola' in names or 'Gunnar Nordahl' in names: assert gap >= 8, names
    wrong = [n for n in names if n != right]
    rnd.shuffle(wrong)
    o, a = place(right, wrong)
    en = f'Which of these players scored the {"most" if mode == "most" else "fewest"} {what_en}?'
    it = f'Chi di questi giocatori ha segnato {"più" if mode == "most" else "meno"} {what_it}?'
    ranked = sorted(names, key=lambda n: -table[n][0])
    fact_en = ', '.join(f'{n} {num(table, n, True)}' for n in ranked) + '.'
    fact_it = ', '.join(f'{IT_NAME.get(n, n)} {num(table, n, False)}' for n in ranked) + '.'
    add('PM', terr, lvl, en, it, o, [IT_NAME.get(x, x) for x in o], a, fact_en, fact_it, src)
for terr, lvl, names in BDO_PM:
    right = max(names, key=lambda n: BDO[n][0])
    wrong = [n for n in names if n != right]; rnd.shuffle(wrong)
    o, a = place(right, wrong)
    fact = ', '.join(f'{n} {BDO[n][0]}' for n in sorted(names, key=lambda n: -BDO[n][0])) + '.'
    add('PM', terr, lvl, "Which of these players won the most Ballon d'Or awards?", "Chi di questi giocatori ha vinto più Palloni d'Oro?",
        o, o, a, fact, fact, "Ballon d'Or winners (France Football)")

# ---------------------------------------------------------------- OR: metti in ordine
# Champions League finals 2000-2025: winner and city (UEFA, via Wikipedia).
CLF = {2000: ('Real Madrid', 'Paris', 'Parigi'), 2001: ('Bayern Munich', 'Milan', 'Milano'), 2002: ('Real Madrid', 'Glasgow', 'Glasgow'),
       2003: ('Milan', 'Manchester', 'Manchester'), 2004: ('Porto', 'Gelsenkirchen', 'Gelsenkirchen'), 2005: ('Liverpool', 'Istanbul', 'Istanbul'),
       2006: ('Barcelona', 'Paris', 'Parigi'), 2007: ('Milan', 'Athens', 'Atene'), 2008: ('Manchester United', 'Moscow', 'Mosca'),
       2009: ('Barcelona', 'Rome', 'Roma'), 2010: ('Inter', 'Madrid', 'Madrid'), 2011: ('Barcelona', 'London', 'Londra'),
       2012: ('Chelsea', 'Munich', 'Monaco di Baviera'), 2013: ('Bayern Munich', 'London', 'Londra'), 2014: ('Real Madrid', 'Lisbon', 'Lisbona'),
       2015: ('Barcelona', 'Berlin', 'Berlino'), 2016: ('Real Madrid', 'Milan', 'Milano'), 2017: ('Real Madrid', 'Cardiff', 'Cardiff'),
       2018: ('Real Madrid', 'Kyiv', 'Kiev'), 2019: ('Liverpool', 'Madrid', 'Madrid'), 2020: ('Bayern Munich', 'Lisbon', 'Lisbona'),
       2021: ('Chelsea', 'Porto', 'Porto'), 2022: ('Real Madrid', 'Paris', 'Parigi'), 2023: ('Manchester City', 'Istanbul', 'Istanbul'),
       2024: ('Real Madrid', 'London', 'Londra'), 2025: ('Paris Saint-Germain', 'Munich', 'Monaco di Baviera')}
CLUB_IT = {'Bayern Munich': 'Bayern Monaco', 'Barcelona': 'Barcellona'}
def cl_item(y):
    w, c_en, c_it = CLF[y]
    return (f'{w} in {c_en}', f'{CLUB_IT.get(w, w)} a {c_it}')
# Ballon d'Or winners who won it once since 2000 (France Football).
BDO_Y = {2000: 'Luís Figo', 2001: 'Michael Owen', 2002: 'Ronaldo Nazário', 2003: 'Pavel Nedvěd', 2004: 'Andriy Shevchenko',
         2005: 'Ronaldinho', 2006: 'Fabio Cannavaro', 2007: 'Kaká', 2018: 'Luka Modrić', 2022: 'Karim Benzema', 2024: 'Rodri', 2025: 'Ousmane Dembélé'}
# World Cup and Euro finals from 2000 (FIFA, UEFA).
WCF = {2002: ('Brazil beat Germany', 'Il Brasile batte la Germania'), 2006: ('Italy beat France on penalties', "L'Italia batte la Francia ai rigori"),
       2010: ('Spain beat the Netherlands', "La Spagna batte l'Olanda"), 2014: ('Germany beat Argentina', "La Germania batte l'Argentina"),
       2018: ('France beat Croatia', 'La Francia batte la Croazia'), 2022: ('Argentina beat France on penalties', "L'Argentina batte la Francia ai rigori")}
EUF = {2000: ('France beat Italy with a golden goal', "La Francia batte l'Italia col golden goal"), 2004: ('Greece beat Portugal', 'La Grecia batte il Portogallo'),
       2008: ('Spain beat Germany', 'La Spagna batte la Germania'), 2012: ('Spain beat Italy 4–0', "La Spagna batte l'Italia 4–0"),
       2016: ('Portugal beat France', 'Il Portogallo batte la Francia'), 2020: ('Italy beat England on penalties', "L'Italia batte l'Inghilterra ai rigori"),
       2024: ('Spain beat England', "La Spagna batte l'Inghilterra")}
# League titles that a club won only once since 2000, or a club's first title (league tables: RSSSF, Wikipedia, NBC Sports).
LEAGUE = {2000: ('Lazio win Serie A', 'La Lazio vince la Serie A'), 2001: ('Roma win Serie A', 'La Roma vince la Serie A'),
          2004: ('Werder Bremen win the Bundesliga', 'Il Werder Brema vince la Bundesliga'),
          2005: ("Chelsea's first Premier League title", 'Primo titolo di Premier League del Chelsea'),
          2007: ('Stuttgart win the Bundesliga', 'Lo Stoccarda vince la Bundesliga'), 2009: ('Wolfsburg win the Bundesliga', 'Il Wolfsburg vince la Bundesliga'),
          2010: ('Marseille win Ligue 1', 'Il Marsiglia vince la Ligue 1'), 2012: ('Montpellier win Ligue 1', 'Il Montpellier vince la Ligue 1'),
          2016: ('Leicester win the Premier League', 'Il Leicester vince la Premier League'),
          2020: ("Liverpool's first Premier League title", 'Primo titolo di Premier League del Liverpool'),
          2023: ('Napoli win Serie A after 33 years', 'Il Napoli vince la Serie A dopo 33 anni'),
          2024: ('Leverkusen win the Bundesliga', 'Il Leverkusen vince la Bundesliga')}
OR = [  # (territory, level, kind, years)
    ('ENG', 3, 'CL', [2005, 2008, 2012, 2019]), ('ENG', 3, 'CL', [2008, 2012, 2021, 2023]), ('ESP', 3, 'CL', [2000, 2006, 2014, 2018]),
    ('ESP', 3, 'CL', [2002, 2009, 2016, 2024]), ('ITA', 3, 'CL', [2003, 2007, 2010, 2015]), ('ITA', 3, 'CL', [2005, 2010, 2017, 2023]),
    ('GER', 3, 'CL', [2001, 2010, 2013, 2020]), ('GER', 3, 'CL', [2012, 2013, 2020, 2025]), ('POR', 3, 'CL', [2004, 2014, 2020, 2021]),
    ('FRA', 3, 'CL', [2006, 2016, 2022, 2025]), ('POR', 3, 'CL', [2004, 2011, 2018, 2025]), ('ENG', 2, 'CL', [2005, 2011, 2017, 2023]),
    ('ESP', 2, 'CL', [2006, 2009, 2011, 2015]), ('ITA', 2, 'CL', [2003, 2005, 2007, 2023]),
    ('POR', 2, 'BDO', [2000, 2005, 2018, 2025]), ('ENG', 2, 'BDO', [2001, 2004, 2007, 2022]), ('CEU', 2, 'BDO', [2002, 2003, 2006, 2024]),
    ('REU', 2, 'BDO', [2000, 2004, 2018, 2024]), ('ITA', 2, 'BDO', [2003, 2006, 2007, 2025]), ('CRO', 2, 'BDO', [2001, 2005, 2018, 2022]),
    ('FRA', 2, 'BDO', [2002, 2007, 2022, 2025]), ('ESP', 2, 'BDO', [2000, 2005, 2006, 2024]),
    ('CRO', 2, 'WC', [2002, 2010, 2018, 2022]), ('GER', 2, 'WC', [2002, 2006, 2014, 2022]), ('ESP', 2, 'WC', [2006, 2010, 2014, 2018]),
    ('ITA', 2, 'WC', [2002, 2006, 2018, 2022]),
    ('GRE', 2, 'EU', [2000, 2004, 2012, 2020]), ('POR', 2, 'EU', [2004, 2008, 2016, 2024]), ('ESP', 3, 'EU', [2000, 2008, 2016, 2024]),
    ('ITA', 3, 'EU', [2000, 2012, 2016, 2020]),
    ('ENG', 3, 'LG', [2004, 2005, 2016, 2020]), ('ITA', 3, 'LG', [2000, 2001, 2016, 2023]), ('GER', 3, 'LG', [2004, 2007, 2009, 2024]),
    ('FRA', 3, 'LG', [2010, 2012, 2016, 2024]), ('GER', 3, 'LG', [2001, 2005, 2009, 2023]), ('ENG', 3, 'LG', [2000, 2005, 2012, 2020]),
    ('FRA', 3, 'LG', [2004, 2010, 2012, 2020]), ('ITA', 3, 'LG', [2001, 2007, 2016, 2024]), ('GER', 2, 'LG', [2005, 2009, 2016, 2024]),
    ('ITA', 3, 'LG', [2000, 2004, 2010, 2023]),
]
OR_HEAD = {
    'CL': ('Tap these Champions League wins in order, oldest first.', 'Tocca in ordine queste vittorie della Champions League, dalla più vecchia.', 'UEFA Champions League finals (UEFA, via Wikipedia)'),
    'BDO': ("Tap these Ballon d'Or winners in order, oldest first.", "Tocca in ordine questi Palloni d'Oro, dal più vecchio.", "Ballon d'Or winners (France Football)"),
    'WC': ('Tap these World Cup finals in order, oldest first.', 'Tocca in ordine queste finali dei Mondiali, dalla più vecchia.', 'FIFA World Cup finals (FIFA)'),
    'EU': ('Tap these European Championship finals in order, oldest first.', 'Tocca in ordine queste finali degli Europei, dalla più vecchia.', 'UEFA European Championship finals (UEFA)'),
    'LG': ('Tap these league titles in order, oldest first.', 'Tocca in ordine questi titoli di campionato, dal più vecchio.', 'League champions since 2000 (RSSSF, Wikipedia, NBC Sports)'),
}
def or_item(kind, y):
    if kind == 'CL': return cl_item(y)
    if kind == 'BDO': return (BDO_Y[y], BDO_Y[y])
    if kind == 'WC': return WCF[y]
    if kind == 'EU': return EUF[y]
    return LEAGUE[y]
seen_sets = set()
for terr, lvl, kind, years in OR:
    years = sorted(years)
    assert len(set(years)) == 4 and (kind, tuple(years)) not in seen_sets, (kind, years)
    seen_sets.add((kind, tuple(years)))
    items = [or_item(kind, y) for y in years]
    order = list(range(4))
    while order == [0, 1, 2, 3] or order == [3, 2, 1, 0]:
        rnd.shuffle(order)
    o_en = [items[k][0] for k in order]; o_it = [items[k][1] for k in order]
    seq = [order.index(k) for k in range(4)]  # display positions from the oldest to the newest
    en, it, src = OR_HEAD[kind]
    fact_en = ' · '.join(f'{y} {items[k][0]}' for k, y in enumerate(years))
    fact_it = ' · '.join(f'{y} {items[k][1]}' for k, y in enumerate(years))
    add('OR', terr, lvl, en, it, o_en, o_it, seq[0], fact_en, fact_it, src, seq=seq)

# ---------------------------------------------------------------- XI: completa la formazione
# Starting line-ups of the finals, in the order the federation sheets list them (UEFA for the Euro and the
# Champions League, FIFA/DFB data centre for the World Cup). "Bench" names are players of the same team at that
# time who were NOT in that starting eleven (substitutes, suspended or injured players), used as wrong options.
XI = {
    'FRA00': ('France, Euro 2000 final', 'Francia, finale di Euro 2000', 'FRA',
              ['Barthez', 'Thuram', 'Blanc', 'Desailly', 'Lizarazu', 'Vieira', 'Deschamps', 'Djorkaeff', 'Zidane', 'Dugarry', 'Henry'], ['Wiltord', 'Trezeguet', 'Pirès', 'Petit']),
    'ITA00': ('Italy, Euro 2000 final', 'Italia, finale di Euro 2000', 'ITA',
              ['Toldo', 'Cannavaro', 'Nesta', 'Iuliano', 'Maldini', 'Pessotto', 'Albertini', 'Di Biagio', 'Fiore', 'Totti', 'Delvecchio'], ['Del Piero', 'Inzaghi', 'Zambrotta', 'Ambrosini']),
    'POR04': ('Portugal, Euro 2004 final', 'Portogallo, finale di Euro 2004', 'POR',
              ['Ricardo', 'Miguel', 'Jorge Andrade', 'Ricardo Carvalho', 'Nuno Valente', 'Costinha', 'Maniche', 'Figo', 'Deco', 'Cristiano Ronaldo', 'Pauleta'], ['Rui Costa', 'Nuno Gomes', 'Simão', 'Paulo Ferreira']),
    'GRE04': ('Greece, Euro 2004 final', 'Grecia, finale di Euro 2004', 'GRE',
              ['Nikopolidis', 'Seitaridis', 'Dellas', 'Kapsis', 'Fyssas', 'Katsouranis', 'Basinas', 'Zagorakis', 'Giannakopoulos', 'Charisteas', 'Vryzas'], ['Karagounis', 'Nikolaidis', 'Tsiartas', 'Venetidis']),
    'GER08': ('Germany, Euro 2008 final', 'Germania, finale di Euro 2008', 'GER',
              ['Lehmann', 'Friedrich', 'Mertesacker', 'Metzelder', 'Lahm', 'Frings', 'Hitzlsperger', 'Schweinsteiger', 'Ballack', 'Podolski', 'Klose'], ['Kuranyi', 'Gómez', 'Odonkor', 'Jansen']),
    'ESP08': ('Spain, Euro 2008 final', 'Spagna, finale di Euro 2008', 'ESP',
              ['Casillas', 'Ramos', 'Puyol', 'Marchena', 'Capdevila', 'Senna', 'Xavi', 'Iniesta', 'Fàbregas', 'Silva', 'Torres'], ['Villa', 'Güiza', 'Xabi Alonso', 'Cazorla']),
    'ESP12': ('Spain, Euro 2012 final', 'Spagna, finale di Euro 2012', 'ESP',
              ['Casillas', 'Arbeloa', 'Piqué', 'Ramos', 'Jordi Alba', 'Busquets', 'Xabi Alonso', 'Xavi', 'Iniesta', 'Silva', 'Fàbregas'], ['Torres', 'Pedro', 'Navas', 'Llorente']),
    'ITA12': ('Italy, Euro 2012 final', 'Italia, finale di Euro 2012', 'ITA',
              ['Buffon', 'Abate', 'Barzagli', 'Bonucci', 'Chiellini', 'Pirlo', 'De Rossi', 'Marchisio', 'Montolivo', 'Cassano', 'Balotelli'], ['Di Natale', 'Giovinco', 'Maggio', 'Thiago Motta']),
    'POR16': ('Portugal, Euro 2016 final', 'Portogallo, finale di Euro 2016', 'POR',
              ['Rui Patrício', 'Cédric', 'Pepe', 'José Fonte', 'Raphaël Guerreiro', 'William Carvalho', 'Adrien Silva', 'João Mário', 'Renato Sanches', 'Nani', 'Cristiano Ronaldo'], ['Quaresma', 'Éder', 'Moutinho', 'André Gomes']),
    'FRA16': ('France, Euro 2016 final', 'Francia, finale di Euro 2016', 'FRA',
              ['Lloris', 'Sagna', 'Koscielny', 'Umtiti', 'Evra', 'Pogba', 'Matuidi', 'Sissoko', 'Payet', 'Griezmann', 'Giroud'], ['Kanté', 'Martial', 'Gignac', 'Coman']),
    'ITA20': ('Italy, Euro 2020 final', 'Italia, finale di Euro 2020', 'ITA',
              ['Donnarumma', 'Di Lorenzo', 'Bonucci', 'Chiellini', 'Emerson', 'Barella', 'Jorginho', 'Verratti', 'Chiesa', 'Immobile', 'Insigne'], ['Belotti', 'Locatelli', 'Cristante', 'Berardi']),
    'ENG20': ('England, Euro 2020 final', 'Inghilterra, finale di Euro 2020', 'ENG',
              ['Pickford', 'Walker', 'Stones', 'Maguire', 'Trippier', 'Shaw', 'Rice', 'Phillips', 'Mount', 'Sterling', 'Kane'], ['Grealish', 'Foden', 'Saka', 'Rashford']),
    'ESP24': ('Spain, Euro 2024 final', 'Spagna, finale di Euro 2024', 'ESP',
              ['Unai Simón', 'Carvajal', 'Le Normand', 'Laporte', 'Cucurella', 'Rodri', 'Fabián Ruiz', 'Yamal', 'Olmo', 'Williams', 'Morata'], ['Oyarzabal', 'Merino', 'Ferran Torres', 'Zubimendi']),
    'ENG24': ('England, Euro 2024 final', 'Inghilterra, finale di Euro 2024', 'ENG',
              ['Pickford', 'Walker', 'Stones', 'Guéhi', 'Shaw', 'Mainoo', 'Rice', 'Saka', 'Foden', 'Bellingham', 'Kane'], ['Palmer', 'Watkins', 'Trippier', 'Gordon']),
    'ITA06': ('Italy, 2006 World Cup final', 'Italia, finale dei Mondiali 2006', 'ITA',
              ['Buffon', 'Zambrotta', 'Cannavaro', 'Materazzi', 'Grosso', 'Camoranesi', 'Gattuso', 'Pirlo', 'Perrotta', 'Totti', 'Toni'], ['Del Piero', 'Inzaghi', 'De Rossi', 'Gilardino']),
    'FRA06': ('France, 2006 World Cup final', 'Francia, finale dei Mondiali 2006', 'FRA',
              ['Barthez', 'Sagnol', 'Thuram', 'Gallas', 'Abidal', 'Makélélé', 'Vieira', 'Ribéry', 'Zidane', 'Malouda', 'Henry'], ['Trezeguet', 'Wiltord', 'Govou', 'Diarra']),
    'ESP10': ('Spain, 2010 World Cup final', 'Spagna, finale dei Mondiali 2010', 'ESP',
              ['Casillas', 'Ramos', 'Piqué', 'Puyol', 'Capdevila', 'Busquets', 'Xabi Alonso', 'Xavi', 'Iniesta', 'Pedro', 'Villa'], ['Torres', 'Fàbregas', 'Navas', 'Silva']),
    'NED10': ('Netherlands, 2010 World Cup final', 'Olanda, finale dei Mondiali 2010', 'NED',
              ['Stekelenburg', 'Van der Wiel', 'Heitinga', 'Mathijsen', 'Van Bronckhorst', 'De Jong', 'Van Bommel', 'Robben', 'Sneijder', 'Kuyt', 'Van Persie'], ['Van der Vaart', 'Elia', 'Huntelaar', 'Babel']),
    'GER14': ('Germany, 2014 World Cup final', 'Germania, finale dei Mondiali 2014', 'GER',
              ['Neuer', 'Lahm', 'Boateng', 'Hummels', 'Höwedes', 'Schweinsteiger', 'Kramer', 'Kroos', 'Özil', 'Müller', 'Klose'], ['Götze', 'Schürrle', 'Podolski', 'Mertesacker']),
    'FRA18': ('France, 2018 World Cup final', 'Francia, finale dei Mondiali 2018', 'FRA',
              ['Lloris', 'Pavard', 'Varane', 'Umtiti', 'Hernández', 'Kanté', 'Pogba', 'Matuidi', 'Griezmann', 'Mbappé', 'Giroud'], ['Dembélé', 'Fekir', 'Tolisso', 'Lemar']),
    'LIV05': ('Liverpool, 2005 Champions League final', 'Liverpool, finale di Champions League 2005', 'ENG',
              ['Dudek', 'Finnan', 'Carragher', 'Hyypiä', 'Traoré', 'Luis García', 'Xabi Alonso', 'Gerrard', 'Riise', 'Kewell', 'Baroš'], ['Hamann', 'Cissé', 'Šmicer', 'Morientes']),
    'MIL05': ('Milan, 2005 Champions League final', 'Milan, finale di Champions League 2005', 'ITA',
              ['Dida', 'Cafu', 'Stam', 'Nesta', 'Maldini', 'Pirlo', 'Gattuso', 'Seedorf', 'Kaká', 'Shevchenko', 'Crespo'], ['Rui Costa', 'Inzaghi', 'Tomasson', 'Serginho']),
    'INT10': ('Inter, 2010 Champions League final', 'Inter, finale di Champions League 2010', 'ITA',
              ['Júlio César', 'Maicon', 'Lúcio', 'Samuel', 'Chivu', 'Zanetti', 'Cambiasso', 'Pandev', 'Sneijder', 'Eto\'o', 'Milito'], ['Balotelli', 'Stanković', 'Materazzi', 'Quaresma']),
    'BAY10': ('Bayern Munich, 2010 Champions League final', 'Bayern Monaco, finale di Champions League 2010', 'GER',
              ['Butt', 'Lahm', 'Van Buyten', 'Demichelis', 'Badstuber', 'Schweinsteiger', 'Van Bommel', 'Altıntop', 'Robben', 'Müller', 'Olić'], ['Klose', 'Gómez', 'Ribéry', 'Kroos']),
    'CHE12': ('Chelsea, 2012 Champions League final', 'Chelsea, finale di Champions League 2012', 'ENG',
              ['Čech', 'Bosingwa', 'Cahill', 'David Luiz', 'Cole', 'Mikel', 'Lampard', 'Kalou', 'Mata', 'Bertrand', 'Drogba'], ['Torres', 'Ramires', 'Terry', 'Malouda']),
    'BAY12': ('Bayern Munich, 2012 Champions League final', 'Bayern Monaco, finale di Champions League 2012', 'GER',
              ['Neuer', 'Lahm', 'Boateng', 'Tymoshchuk', 'Contento', 'Schweinsteiger', 'Kroos', 'Robben', 'Müller', 'Ribéry', 'Gómez'], ['Badstuber', 'Alaba', 'Luiz Gustavo', 'Olić']),
}
XI_Q = [  # (line-up, missing player, level) — 40 questions, the famous gaps at level 2
    ('ITA06', 'Totti', 2), ('ITA06', 'Pirlo', 2), ('FRA06', 'Zidane', 2), ('FRA06', 'Makélélé', 3), ('ESP10', 'Iniesta', 2), ('ESP10', 'Busquets', 3),
    ('NED10', 'Sneijder', 2), ('NED10', 'Van Bommel', 3), ('GER14', 'Müller', 2), ('GER14', 'Kramer', 3), ('FRA18', 'Mbappé', 2), ('FRA18', 'Matuidi', 3),
    ('FRA00', 'Zidane', 2), ('FRA00', 'Dugarry', 3), ('ITA00', 'Totti', 2), ('ITA00', 'Fiore', 3), ('POR04', 'Deco', 3), ('GRE04', 'Charisteas', 2),
    ('GRE04', 'Zagorakis', 3), ('GER08', 'Ballack', 2), ('ESP08', 'Torres', 2), ('ESP08', 'Senna', 3), ('ESP12', 'Xavi', 2), ('ITA12', 'Pirlo', 2),
    ('ITA12', 'Montolivo', 3), ('POR16', 'Renato Sanches', 3), ('FRA16', 'Payet', 3), ('ITA20', 'Chiesa', 2), ('ITA20', 'Emerson', 3), ('ENG20', 'Phillips', 3),
    ('ESP24', 'Le Normand', 3), ('ENG24', 'Mainoo', 3), ('LIV05', 'Gerrard', 2), ('LIV05', 'Traoré', 3), ('MIL05', 'Shevchenko', 2), ('INT10', 'Pandev', 3),
    ('INT10', 'Milito', 2), ('BAY10', 'Olić', 3), ('CHE12', 'Kalou', 3), ('BAY12', 'Tymoshchuk', 3),
]
assert len(XI_Q) == 40 and len(set((a, b) for a, b, _ in XI_Q)) == 40
# The old one-gap version drew from rnd here: keep the same draws so the questions after this block do not change.
for key, miss, lvl in XI_Q:
    bench = XI[key][4]
    if lvl != 2: rnd.sample(bench, 3)
    rnd.randrange(4)

# Two gaps per line-up (Leonardo, 26/12/2026): a pitch with the other nine players by line, two holes, and four
# options that each name one player for each missing line. The line (DF / MF / FW) of every player, and the wrong
# options, come from the squad lists in tools/squads_raw.txt: wrong options are squad players of that team who were
# not in that starting eleven and who are listed in the same line as the hole.
import unicodedata, os
rx = random.Random(20261226)
def fold(t): return ''.join(c for c in unicodedata.normalize('NFD', t) if unicodedata.category(c) != 'Mn').lower()
SQ = {}
for line in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'squads_raw.txt'), encoding='utf-8'):
    if not line.strip() or line.startswith('#'): continue
    k, rest = line.split(':', 1)
    SQ[k.strip()] = [(e.strip()[:2], e.strip()[3:].strip()) for e in rest.split(';') if e.strip()]
SHORT = {'Rui Costa': 'Rui Costa', 'Mikel John Obi': 'Mikel', 'Jon Dahl Tomasson': 'Tomasson', 'Ferran Torres': 'Ferran Torres',
         'Fernando Torres': 'Torres', 'Sergio García': 'Sergio García', 'Paulo Ferreira': 'Paulo Ferreira', 'Jesús Navas': 'Navas',
         'Emerson Palmieri': 'Emerson', 'Thiago Motta': 'Thiago Motta', 'Hans-Jörg Butt': 'Butt', 'Mario Gómez': 'Gómez', 'Luis García': 'Luis García',
         'Javi Martínez': 'Javi Martínez', 'Ayoze Pérez': 'Ayoze Pérez', 'Fermín López': 'Fermín López', 'Xabi Alonso': 'Xabi Alonso'}
PART = {'van', 'de', 'der', 'den', 'di', 'del', 'da', 'le', 'la'}
def short(full, terr):
    if full in SHORT: return SHORT[full]
    t = full.split()
    if len(t) == 1: return full
    if terr == 'POR' and len(t) == 2: return full   # Portuguese players go by both names, as in the line-ups above
    i = len(t) - 1
    while i > 1 and t[i - 1].lower() in PART: i -= 1
    out = ' '.join(t[i:])
    return out[0].upper() + out[1:]
def find(name, squad):
    f = fold(name)
    hits = [(r, n) for r, n in squad if fold(n) == f or fold(n).endswith(' ' + f) or fold(n).startswith(f + ' ') and len(f) > 3]
    if len(hits) > 1: hits = [h for h in hits if fold(h[1]).endswith(' ' + f) or fold(h[1]) == f]
    assert len(hits) == 1, (name, hits)
    return hits[0]
LINE_IT = {'DF': 'difensore', 'MF': 'centrocampista', 'FW': 'attaccante'}
LINE_EN = {'DF': 'defender', 'MF': 'midfielder', 'FW': 'forward'}
ORDER = ['DF', 'MF', 'FW']
for n, (key, miss, lvl) in enumerate(XI_Q):
    lab_en, lab_it, terr, xi, bench = XI[key]
    squad = SQ[key]
    role = {}
    for p in xi:
        r, full = find(p, squad)
        role[p] = r
    assert role[xi[0]] == 'GK' and sum(r == 'GK' for r in role.values()) == 1, key
    # The second gap: a player of another line, picked at random but never the goalkeeper.
    others = [p for p in xi if role[p] not in ('GK', role[miss])]
    miss2 = rx.choice(others)
    gaps = sorted([miss, miss2], key=lambda p: ORDER.index(role[p]))
    starters_full = {find(p, squad)[1] for p in xi}
    shown = {short(f, terr) for f in starters_full} | set(xi)
    pools = []
    for g in gaps:
        pool = [short(f, terr) for r, f in squad if r == role[g] and f not in starters_full]
        pool = [x for x in dict.fromkeys(pool) if x not in shown]
        assert len(pool) >= 2, (key, g, pool)
        pools.append(rx.sample(pool, min(3, len(pool))))
    right = (gaps[0], gaps[1])
    if lvl == 2:   # three pairs of players who were not in the eleven
        a, b = pools
        wrong = [(a[0], b[0]), (a[1], b[1]), (a[2 % len(a)], b[2 % len(b)]) if len(a) > 2 or len(b) > 2 else (a[0], b[1])]
    else:          # harder: two wrong pairs keep one right name, so both gaps must be known
        wrong = [(gaps[0], pools[1][0]), (pools[0][0], gaps[1]), (pools[0][1], pools[1][1])]
    k = rx.randrange(4); pairs = list(wrong); pairs.insert(k, right)
    o_en = [f'{a} ({LINE_EN[role[gaps[0]]]}) · {b} ({LINE_EN[role[gaps[1]]]})' for a, b in pairs]
    o_it = [f'{a} ({LINE_IT[role[gaps[0]]]}) · {b} ({LINE_IT[role[gaps[1]]]})' for a, b in pairs]
    rows = {r: [p for p in xi if role[p] == r] for r in ['GK'] + ORDER}
    en = f'Complete the starting XI — {lab_en}: who fills the two gaps?'
    it = f'Completa la formazione — {lab_it}: chi manca nei due buchi?'
    add('XI', terr, lvl, en, it, o_en, o_it, k, f'{gaps[0]} and {gaps[1]} both started the final.',
        f'{gaps[0]} e {gaps[1]} erano tutti e due titolari nella finale.', f'Official line-up, {lab_en}; squad list from Wikipedia')
    OUT[terr][-1]['xi'] = {'rows': rows, 'gaps': gaps, 'lines': [role[g] for g in gaps]}

# ---------------------------------------------------------------- RS: indovina il risultato
# (territory, level, team A EN, team A IT, team B EN, team B IT, goals A, goals B, how, penalty score, match EN, match IT, fact EN, fact IT, source)
# how: '' = 90 minutes, 'aet' = after extra time, 'pen' = draw after extra time, decided on penalties.
RS = [
    ('GER', 1, 'Brazil', 'Brasile', 'Germany', 'Germania', 1, 7, '', '', '2014 World Cup semi-final', 'semifinale dei Mondiali 2014',
     'Belo Horizonte, 8 July 2014: Germany led 5–0 after 29 minutes.', 'Belo Horizonte, 8 luglio 2014: la Germania era sul 5–0 dopo 29 minuti.', 'DFB data centre; UEFA'),
    ('ENG', 2, 'Germany', 'Germania', 'England', 'Inghilterra', 1, 5, '', '', '2002 World Cup qualifier in Munich, 2001', 'qualificazione ai Mondiali 2002 a Monaco, 2001',
     'Michael Owen scored a hat-trick, 1 September 2001.', 'Tripletta di Michael Owen, 1 settembre 2001.', 'DFB data centre; Wikipedia'),
    ('NED', 1, 'Spain', 'Spagna', 'Netherlands', 'Olanda', 1, 5, '', '', '2014 World Cup group stage', 'fase a gironi dei Mondiali 2014',
     "Salvador: Van Persie's diving header and two goals each for him and Robben.", 'Salvador: il colpo di testa in tuffo di Van Persie, doppiette per lui e per Robben.', 'FIFA; UEFA'),
    ('ESP', 1, 'Barcelona', 'Barcellona', 'Paris Saint-Germain', 'Paris Saint-Germain', 6, 1, '', '', 'Champions League round of 16, second leg, 2017', 'ottavi di Champions League, ritorno, 2017',
     'Barcelona overturned a 4–0 first-leg defeat; Sergi Roberto scored the sixth in the 95th minute.', "Il Barcellona rimontò lo 0–4 dell'andata; Sergi Roberto segnò il sesto al 95'.", 'FC Barcelona; UEFA'),
    ('WAL', 2, 'Wales', 'Galles', 'Belgium', 'Belgio', 3, 1, '', '', 'Euro 2016 quarter-final', 'quarti di finale di Euro 2016',
     'Lille: Williams, Robson-Kanu and Vokes scored after Nainggolan put Belgium ahead.', 'Lille: Williams, Robson-Kanu e Vokes dopo il vantaggio belga di Nainggolan.', 'UEFA; 11v11'),
    ('IRL', 2, 'Italy', 'Italia', 'Republic of Ireland', "Repubblica d'Irlanda", 0, 1, '', '', 'Euro 2016 group stage', 'fase a gironi di Euro 2016',
     "Lille: Robbie Brady's header in the 85th minute.", "Lille: colpo di testa di Robbie Brady all'85'.", 'UEFA; DFB data centre'),
    ('CEU', 3, 'Netherlands', 'Olanda', 'Czech Republic', 'Repubblica Ceca', 2, 3, '', '', 'Euro 2004 group stage', 'fase a gironi di Euro 2004',
     'Aveiro: the Czechs came back from 2–0 down, Šmicer scoring the winner in the 88th minute.', "Aveiro: i cechi rimontarono dallo 0–2, gol vittoria di Šmicer all'88'.", 'UEFA; 11v11'),
    ('TUR', 3, 'Croatia', 'Croazia', 'Turkey', 'Turchia', 1, 1, 'pen', '1–3', 'Euro 2008 quarter-final', 'quarti di finale di Euro 2008',
     'Vienna: Klasnić scored in the 119th minute, Semih Şentürk equalised with the last kick; Turkey won 3–1 on penalties.', "Vienna: Klasnić al 119', pareggio di Semih Şentürk all'ultimo pallone; la Turchia vinse 3–1 ai rigori.", 'UEFA; 11v11'),
    ('SUI', 2, 'France', 'Francia', 'Switzerland', 'Svizzera', 3, 3, 'pen', '4–5', 'Euro 2020 round of 16', 'ottavi di Euro 2020',
     "Bucharest: Sommer saved Mbappé's last penalty; Switzerland won 5–4 on penalties.", "Bucarest: Sommer parò l'ultimo rigore di Mbappé; la Svizzera vinse 5–4 ai rigori.", 'UEFA; ESPN'),
    ('AUT', 2, 'Netherlands', 'Olanda', 'Austria', 'Austria', 2, 3, '', '', 'Euro 2024 group stage', 'fase a gironi di Euro 2024',
     "Berlin: Sabitzer's 80th-minute winner put Austria top of the group.", "Berlino: il gol di Sabitzer all'80' portò l'Austria in testa al girone.", 'UEFA; bundesliga.com'),
    ('SCO', 2, 'France', 'Francia', 'Scotland', 'Scozia', 0, 1, '', '', 'Euro 2008 qualifier in Paris, 2007', 'qualificazione a Euro 2008 a Parigi, 2007',
     "Parc des Princes: James McFadden's shot from 30 metres in the 64th minute.", "Parco dei Principi: tiro da 30 metri di James McFadden al 64'.", 'UEFA; FFF'),
    ('BEL', 2, 'Brazil', 'Brasile', 'Belgium', 'Belgio', 1, 2, '', '', '2018 World Cup quarter-final', 'quarti di finale dei Mondiali 2018',
     "Kazan: a Fernandinho own goal and De Bruyne's strike; Renato Augusto replied.", "Kazan: autogol di Fernandinho e gol di De Bruyne; per il Brasile Renato Augusto.", 'FIFA; Sky Sports'),
    ('POL', 2, 'Poland', 'Polonia', 'Germany', 'Germania', 2, 0, '', '', 'Euro 2016 qualifier in Warsaw, 2014', 'qualificazione a Euro 2016 a Varsavia, 2014',
     "Milik and Mila scored: Poland's first ever win over Germany, at the 19th attempt.", 'Gol di Milik e Mila: la prima vittoria di sempre della Polonia sulla Germania, al 19º tentativo.', 'UEFA; DFB'),
    ('REU', 3, 'Netherlands', 'Olanda', 'Russia', 'Russia', 1, 3, 'aet', '', 'Euro 2008 quarter-final', 'quarti di finale di Euro 2008',
     "Basel: Torbinski and Arshavin scored in extra time for Guus Hiddink's Russia.", 'Basilea: Torbinski e Arshavin segnarono ai supplementari per la Russia di Guus Hiddink.', 'UEFA; 11v11'),
    ('BAL', 1, 'Italy', 'Italia', 'North Macedonia', 'Macedonia del Nord', 0, 1, '', '', '2022 World Cup play-off semi-final', 'semifinale dei play-off per i Mondiali 2022',
     "Palermo: Trajkovski scored in the 92nd minute and Italy missed the World Cup.", "Palermo: Trajkovski segnò al 92' e l'Italia mancò i Mondiali.", 'FIGC; ESPN'),
    ('SCA', 1, 'England', 'Inghilterra', 'Iceland', 'Islanda', 1, 2, '', '', 'Euro 2016 round of 16', 'ottavi di Euro 2016',
     'Nice: Rooney scored a penalty, Ragnar Sigurdsson and Sigthórsson turned it round inside 18 minutes.', 'Nizza: rigore di Rooney, poi Ragnar Sigurdsson e Sigthórsson ribaltarono tutto in 18 minuti.', 'UEFA; The FA'),
    ('FRA', 2, 'France', 'Francia', 'Italy', 'Italia', 2, 1, 'aet', '', 'Euro 2000 final', 'finale di Euro 2000',
     "Rotterdam: Wiltord equalised in stoppage time, Trezeguet's golden goal won it.", "Rotterdam: Wiltord pareggiò nel recupero, il golden goal di Trezeguet decise.", 'UEFA'),
    ('GRE', 1, 'Portugal', 'Portogallo', 'Greece', 'Grecia', 0, 1, '', '', 'Euro 2004 final', 'finale di Euro 2004',
     "Lisbon: Charisteas headed the only goal in the 57th minute.", "Lisbona: gol di testa di Charisteas al 57'.", 'UEFA'),
    ('ESP', 2, 'Germany', 'Germania', 'Spain', 'Spagna', 0, 1, '', '', 'Euro 2008 final', 'finale di Euro 2008',
     "Vienna: Fernando Torres scored in the 33rd minute.", "Vienna: gol di Fernando Torres al 33'.", 'UEFA'),
    ('ITA', 1, 'Spain', 'Spagna', 'Italy', 'Italia', 4, 0, '', '', 'Euro 2012 final', 'finale di Euro 2012',
     'Kyiv: Spain kept the European title they had won in 2008.', 'Kiev: la Spagna difese il titolo europeo vinto nel 2008.', 'UEFA'),
    ('POR', 1, 'Portugal', 'Portogallo', 'France', 'Francia', 1, 0, 'aet', '', 'Euro 2016 final', 'finale di Euro 2016',
     "Saint-Denis: Éder scored in the 109th minute.", "Saint-Denis: gol di Éder al 109'.", 'UEFA'),
    ('ITA', 1, 'Italy', 'Italia', 'England', 'Inghilterra', 1, 1, 'pen', '3–2', 'Euro 2020 final', 'finale di Euro 2020',
     'Wembley: Shaw and Bonucci scored, Italy won 3–2 on penalties.', "Wembley: gol di Shaw e Bonucci, l'Italia vinse 3–2 ai rigori.", 'UEFA'),
    ('ENG', 1, 'Spain', 'Spagna', 'England', 'Inghilterra', 2, 1, '', '', 'Euro 2024 final', 'finale di Euro 2024',
     'Berlin: Spain won their fourth European title.', 'Berlino: quarto titolo europeo per la Spagna.', 'UEFA'),
    ('GER', 2, 'Brazil', 'Brasile', 'Germany', 'Germania', 2, 0, '', '', '2002 World Cup final', 'finale dei Mondiali 2002',
     'Yokohama: Ronaldo scored both goals.', 'Yokohama: doppietta di Ronaldo.', 'FIFA'),
    ('FRA', 2, 'Italy', 'Italia', 'France', 'Francia', 1, 1, 'pen', '5–3', '2006 World Cup final', 'finale dei Mondiali 2006',
     'Berlin: Zidane and Materazzi scored, Italy won 5–3 on penalties.', "Berlino: gol di Zidane e Materazzi, l'Italia vinse 5–3 ai rigori.", 'FIFA'),
    ('NED', 2, 'Netherlands', 'Olanda', 'Spain', 'Spagna', 0, 1, 'aet', '', '2010 World Cup final', 'finale dei Mondiali 2010',
     "Johannesburg: Iniesta scored in the 116th minute.", "Johannesburg: gol di Iniesta al 116'.", 'FIFA'),
    ('GER', 2, 'Germany', 'Germania', 'Argentina', 'Argentina', 1, 0, 'aet', '', '2014 World Cup final', 'finale dei Mondiali 2014',
     "Rio de Janeiro: Götze scored in the 113th minute.", "Rio de Janeiro: gol di Götze al 113'.", 'FIFA'),
    ('CRO', 1, 'France', 'Francia', 'Croatia', 'Croazia', 4, 2, '', '', '2018 World Cup final', 'finale dei Mondiali 2018',
     'Moscow: at 19, Mbappé became the second teenager after Pelé to score in a World Cup final.', 'Mosca: a 19 anni Mbappé diventò il secondo teenager dopo Pelé a segnare in una finale mondiale.', 'FIFA'),
    ('FRA', 1, 'Argentina', 'Argentina', 'France', 'Francia', 3, 3, 'pen', '4–2', '2022 World Cup final', 'finale dei Mondiali 2022',
     'Lusail: Mbappé scored a hat-trick, Argentina won 4–2 on penalties.', "Lusail: tripletta di Mbappé, l'Argentina vinse 4–2 ai rigori.", 'FIFA'),
    ('ENG', 1, 'Liverpool', 'Liverpool', 'Milan', 'Milan', 3, 3, 'pen', '3–2', '2005 Champions League final', 'finale di Champions League 2005',
     'Istanbul: Liverpool came back from 3–0 down at half-time and won 3–2 on penalties.', "Istanbul: il Liverpool rimontò lo 0–3 del primo tempo e vinse 3–2 ai rigori.", 'UEFA'),
    ('ITA', 2, 'Inter', 'Inter', 'Bayern Munich', 'Bayern Monaco', 2, 0, '', '', '2010 Champions League final', 'finale di Champions League 2010',
     'Madrid: Diego Milito scored both goals.', 'Madrid: doppietta di Diego Milito.', 'UEFA'),
    ('ENG', 2, 'Chelsea', 'Chelsea', 'Bayern Munich', 'Bayern Monaco', 1, 1, 'pen', '4–3', '2012 Champions League final', 'finale di Champions League 2012',
     'Munich: Drogba equalised in the 88th minute and scored the winning penalty.', "Monaco di Baviera: Drogba pareggiò all'88' e segnò il rigore decisivo.", 'UEFA'),
    ('FRA', 1, 'Paris Saint-Germain', 'Paris Saint-Germain', 'Inter', 'Inter', 5, 0, '', '', '2025 Champions League final', 'finale di Champions League 2025',
     "Munich: PSG's first Champions League title.", 'Monaco di Baviera: prima Champions League del PSG.', 'UEFA'),
    ('POR', 2, 'Porto', 'Porto', 'Monaco', 'Monaco', 3, 0, '', '', '2004 Champions League final', 'finale di Champions League 2004',
     "Gelsenkirchen: José Mourinho's Porto won the cup.", 'Gelsenkirchen: il Porto di José Mourinho vinse la coppa.', 'UEFA'),
    ('ESP', 2, 'Real Madrid', 'Real Madrid', 'Atlético Madrid', 'Atlético Madrid', 4, 1, 'aet', '', '2014 Champions League final', 'finale di Champions League 2014',
     "Lisbon: Ramos equalised in stoppage time, three more goals came in extra time.", 'Lisbona: Ramos pareggiò nel recupero, altri tre gol ai supplementari.', 'UEFA'),
    ('ITA', 2, 'Real Madrid', 'Real Madrid', 'Juventus', 'Juventus', 4, 1, '', '', '2017 Champions League final', 'finale di Champions League 2017',
     'Cardiff: Cristiano Ronaldo scored twice.', 'Cardiff: doppietta di Cristiano Ronaldo.', 'UEFA'),
    ('GER', 3, 'Bayern Munich', 'Bayern Monaco', 'Borussia Dortmund', 'Borussia Dortmund', 2, 1, '', '', '2013 Champions League final', 'finale di Champions League 2013',
     "Wembley: Robben scored the winner in the 89th minute.", "Wembley: gol vittoria di Robben all'89'.", 'UEFA'),
    ('ITA', 3, 'Milan', 'Milan', 'Juventus', 'Juventus', 0, 0, 'pen', '3–2', '2003 Champions League final', 'finale di Champions League 2003',
     'Old Trafford: Shevchenko scored the winning penalty.', 'Old Trafford: Shevchenko segnò il rigore decisivo.', 'UEFA'),
    ('ENG', 3, 'Manchester United', 'Manchester United', 'Chelsea', 'Chelsea', 1, 1, 'pen', '6–5', '2008 Champions League final', 'finale di Champions League 2008',
     'Moscow: Van der Sar saved from Anelka in sudden death.', 'Mosca: Van der Sar parò il rigore di Anelka a oltranza.', 'UEFA'),
    ('ESP', 3, 'Real Madrid', 'Real Madrid', 'Bayer Leverkusen', 'Bayer Leverkusen', 2, 1, '', '', '2002 Champions League final', 'finale di Champions League 2002',
     "Glasgow: Zidane's volley won it.", 'Glasgow: decise il tiro al volo di Zidane.', 'UEFA'),
]
assert len(RS) == 40, len(RS)
def score(ga, gb, how, en):
    s = f'{ga}–{gb}'
    if how == 'aet': return s + (' after extra time' if en else ' ai supplementari')
    if how == 'pen': return s + (', then penalties' if en else ', poi rigori')
    return s
for terr, lvl, a_en, a_it, b_en, b_it, ga, gb, how, pens, m_en, m_it, f_en, f_it, src in RS:
    # Distractors: other scorelines near the real one, never the same scoreline with a different ending.
    cands = []
    if ga == gb:
        for d in (1, -1, 2):
            if ga + d >= 0: cands.append((ga + d, gb + d, how))
        cands += [(ga + 1, gb, ''), (ga, gb + 1, ''), (ga, gb + 1, 'aet')]
    else:
        cands += [(gb, ga, how), (ga + 1, gb, ''), (ga, gb + 1, ''), (max(0, ga - 1), gb, ''), (ga, max(0, gb - 1), ''),
                  (ga + 1, gb + 1, ''), (ga, gb, '')]
    seen = {(ga, gb)}; wrong = []
    rnd.shuffle(cands)
    for c in cands:
        if (c[0], c[1]) in seen or (c[0] == c[1] and c[2] == ''): continue
        seen.add((c[0], c[1])); wrong.append(c)
        if len(wrong) == 3: break
    assert len(wrong) == 3, (a_en, b_en)
    # Draw-ending options keep the same style as the answer, so the ending gives nothing away.
    wrong = [(x, y, 'pen' if x == y else ('aet' if how == 'aet' else '')) for x, y, _ in wrong]
    opts, a = place((ga, gb, how), wrong)
    o_en = [score(*t, True) for t in opts]; o_it = [score(*t, False) for t in opts]
    right_en, right_it = o_en[a], o_it[a]
    en = f'How did {a_en} v {b_en} end ({m_en})?'
    it = f'Come finì {a_it}–{b_it} ({m_it})?'
    fe = f'{right_en.replace(", then penalties", "")}{" (" + pens + " on penalties)" if how == "pen" else ""}. {f_en}'
    fi = f'{right_it.replace(", poi rigori", "")}{" (" + pens + " ai rigori)" if how == "pen" else ""}. {f_it}'
    add('RS', terr, lvl, en, it, o_en, o_it, a, fe, fi, src)

tot = {f: sum(v.values()) for f, v in COUNT.items()}
assert tot == {'PM': 40, 'OR': 40, 'XI': 40, 'RS': 40}, tot
p = sys.argv[1]; X = json.load(open(p, encoding='utf-8'))
X['FORMATS_Q'] = OUT
json.dump(X, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(tot, {t: len(v) for t, v in sorted(OUT.items())})
