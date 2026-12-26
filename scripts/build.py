#!/usr/bin/env python3
"""Fabrique fondagraph/feed.json et fondagraph/agenda.json (lus par l'app FondaGraph).

Sources : flux RSS et calendriers officiels uniquement. Aucune donnée de prix, aucun conseil.
Une source en panne ne bloque pas les autres : ses annonces déjà connues sont conservées."""
import hashlib, html, json, os, re, sys, urllib.request
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.join(ICI, '..', 'fondagraph')
AGE_MAX, NB_MAX, HORIZON = timedelta(days=60), 90, timedelta(days=150)
UA = 'FondaGraph/1.0 (+https://fondagraphcontact-svg.github.io/apps/fondagraph/; fondagraph.contact@gmail.com)'
lire = lambda n: json.load(open(os.path.join(ICI, n), encoding='utf-8'))
TYPES, SOURCES = lire('types.json'), lire('sources.json')
FR = 'Information à but pédagogique, pas un conseil en investissement.'
EN = ('Information only, not investment advice. All investing involves risk, including loss of capital. '
      'Past performance is not indicative of future results.')
MARCHES_EN = {'Indices Europe': 'European indices', 'Indices US': 'US indices', 'Indices Asie': 'Asian indices', 'Obligations': 'Bonds',
              'Or': 'Gold', 'Pétrole': 'Oil'}
en = lambda m: ', '.join(MARCHES_EN.get(x, x) for x in m)
MOIS = 'janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split()
MONTHS = 'January February March April May June July August September October November December'.split()


def charger(url):
    r = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': '*/*'})
    with urllib.request.urlopen(r, timeout=30) as f:
        return f.read(6_000_000)


# ---------- fil ----------
# (expression sur le titre anglais, type, titre français, titre anglais)
NOM = r"^(?!Bank of|Federal|Statistical)[A-ZÀ-Ž][\w.'’-]+( [A-ZÀ-Ž][\w.'’-]*){1,3}(, [A-ZÀ-Ž][\w.'’ -]+)?: "
REGLES = [
    (NOM, 'central_bank_speech', 'Prise de parole', 'Central bank remarks'),
    (r'interview|speech|remarks|statement by (governor|chair)|\bIMFC statement|lecture|keynote', 'central_bank_speech', 'Prise de parole', 'Central bank remarks'),
    (r'issues FOMC statement|monetary policy decisions?$|^bank rate (maintained|increased|reduced|cut)|monetary policy summary', 'rate_decision', 'Décision de taux directeur', 'Interest rate decision'),
    (r'minutes of the (federal open market|monetary policy)|account of the monetary policy meeting|discount rate meetings', 'minutes', 'Compte rendu de réunion', 'Meeting minutes'),
    (r'employment situation|nonfarm payroll|payroll employment', 'nfp', "Rapport sur l'emploi américain", 'US employment report'),
    (r'unemployment rate|\bunemployment\b', 'unemployment', 'Chômage', 'Unemployment'),
    (r'consumer price index|\bCPI\b|\bHICP\b|flash estimate.*inflation|annual inflation', 'cpi', 'Inflation (prix à la consommation)', 'Inflation (consumer prices)'),
    (r'^personal income and outlays', 'cpi', 'Inflation PCE et revenus des ménages US', 'PCE inflation and US household income'),
    (r'^(?!.*by (county|state))(US |real )?(GDP\b|gross domestic product)', 'gdp', 'Croissance (PIB)', 'Growth (GDP)'),
    (r'retail (and food services )?sales|sales for retail', 'retail_sales', 'Ventes au détail', 'Retail sales'),
    (r'industrial production', 'industrial_production', 'Production industrielle', 'Industrial production'),
    (r'(crude|petroleum|oil) .*(inventor|stocks)|weekly petroleum', 'eia_oil_stocks', 'Stocks de pétrole', 'Oil inventories'),
]
BANQUE = {'central_bank_speech', 'rate_decision', 'minutes'}
# Titres français pour les publications courantes sans type dédié.
AUTRES = [
    (r'^U\.S\. international trade in goods and services|^euro area balance of payments|balance of payments', 'Échanges avec l’étranger', 'Trade and payments with other countries'),
    (r'new residential construction', 'Mises en chantier US', 'US housing starts'),
    (r'new (home|residential) sales', 'Ventes de logements neufs US', 'US new home sales'),
    (r'construction spending', 'Dépenses de construction US', 'US construction spending'),
    (r'durable goods|manufacturers.? shipments', 'Commandes industrielles US', 'US factory orders'),
    (r'producer price', 'Prix à la production', 'Producer prices'),
    (r'economic projections', 'Projections économiques', 'Economic projections'),
    (r'consumer expectations survey', 'Attentes des consommateurs', 'Consumer expectations'),
    (r'wage tracker', 'Suivi des salaires', 'Wage tracker'),
    (r'monetary developments', 'Évolution de la monnaie et du crédit', 'Money and credit developments'),
    (r'bank lending survey', 'Enquête sur le crédit bancaire', 'Bank lending survey'),
    (r'financial stability (report|review)|financial policy committee record', 'Stabilité financière', 'Financial stability'),
    (r'beige book', 'Livre beige', 'Beige Book'),
    (r'capital (framework|requirement)', 'Règles de capital des banques', 'Bank capital rules'),
    (r'euro banknotes|digital euro', 'Billets et euro numérique', 'Banknotes and digital euro'),
]


def classer(titre, src):
    banque = src['type'] == 'central_bank'
    for motif, t, fr, eng in REGLES:
        if re.search(motif, titre, re.I) and (t not in BANQUE or banque):
            return t, fr, eng
    for motif, fr, eng in AUTRES:
        if re.search(motif, titre, re.I):
            return 'other', fr, eng
    return 'other', None, None


def niveau(s):
    return ('Fort', 'fort', 'high') if s >= 70 else ('Moyen', 'moyen', 'medium') if s >= 40 else ('Faible', 'faible', 'low')


def textes(t, src_fr, src_en, marches, mult, attendu, vieux=False):
    d = TYPES[t]
    score = int(d['base'] * mult * (.5 if vieux else 1) + .5)
    lab, fr, eng = niveau(score)
    x = ('%g' % mult)
    pourquoi = [f"Importance de base « {t} » : {d['base']}", 'Surprise : avant publication ou écart habituel inconnu : ×1,0',
                f"Pertinence marché : ×{x} ({', '.join(marches)})"] + (['Actualité de plus de 24 h : ÷2'] if vieux else [])
    why = [f"Base importance \"{t}\": {d['base']}", 'Surprise: before release or usual gap unknown: ×1.0',
           f'Market relevance: ×{x} ({en(marches)})'] + (['News older than 24 h: ÷2'] if vieux else [])
    return {
        'marché': marches, 'impact': {'label': lab, 'score': score},
        'explication_simple': f"Publication {'attendue' if attendu else 'officielle'} : {d['quoi']} ({src_fr}). {d['effet']} Impact estimé : {fr} ({score}/100), c'est-à-dire l'ampleur possible de la réaction, pas sa direction. {FR}",
        'explication_avancee': f"Type : {t}. Marchés liés : {', '.join(marches)}. Score {score}/100 ({lab}) calculé par règles : {' ; '.join(pourquoi)}. Le score mesure l'ampleur potentielle d'une réaction, pas son sens ; la réaction réelle dépend de l'écart entre résultat et attentes, que FondaGraph ne connaît pas. {FR}",
        'pourquoi_ce_score': pourquoi,
        'explication_simple_en': f"{'Upcoming' if attendu else 'Official'} release: {d['what']} ({src_en}). {d['effect']} Estimated impact: {eng} ({score}/100), meaning the possible size of the reaction, not its direction. {EN}",
        'explication_avancee_en': f"Type: {t}. Related markets: {en(marches)}. Score {score}/100 ({eng.capitalize()}) calculated by rules: {'; '.join(why)}. The score measures the potential size of a reaction, not its direction; the actual reaction depends on the gap between the result and expectations, which FondaGraph does not know. {EN}",
        'pourquoi_ce_score_en': why,
    }


def lire_date(s):
    if not s:
        return None
    s = s.strip()
    for f in (parsedate_to_datetime, lambda v: datetime.fromisoformat(v.replace('Z', '+00:00'))):
        try:
            d = f(s)
            return (d if d.tzinfo else d.replace(tzinfo=timezone.utc)).astimezone(timezone.utc)
        except (ValueError, TypeError):
            pass
    return None


def lire_flux(src):
    racine = ET.fromstring(charger(src['url']))
    nom = lambda e: e.tag.rsplit('}', 1)[-1].lower()
    out = []
    for e in racine.iter():
        if nom(e) not in ('item', 'entry'):
            continue
        c = {}
        for k in e:
            c.setdefault(nom(k), (k.text or '').strip() or k.get('href', ''))
        titre = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', c.get('title', '')))).strip()
        lien = c.get('link', '').strip().replace('http://', 'https://')
        d = lire_date(c.get('pubdate') or c.get('date') or c.get('updated') or c.get('published'))
        if titre and lien.startswith('https://') and d:
            out.append({'src': src['id'], 'titre': titre, 'url': re.sub(r'(?<!:)//+', '/', lien), 'date': d.isoformat()})
    return out


def fil(maintenant, avant):
    bruts = {b['url'] + b['titre']: b for b in avant}
    ok, ko = [], []
    for s in SOURCES:
        try:
            l = lire_flux(s)
            if not l:
                raise ValueError('flux vide')
            for b in l:
                bruts[b['url'] + b['titre']] = b
            ok.append(s['id'])
        except Exception as e:  # une source en panne ne doit pas arrêter les autres
            print('KO', s['id'], repr(e)[:200])
            ko.append(s['id'])
    if 'bls_latest' in ko:
        cal = lire('calendrier.json')
        for cle, nom, page in (('nfp', 'Employment Situation', 'empsit'), ('cpi', 'Consumer Price Index', 'cpi')):
            for d in cal[cle]:
                h = datetime.fromisoformat(d + 'T14:00:00+00:00')
                if h <= maintenant:
                    j = date.fromisoformat(d).replace(day=1) - timedelta(days=1)
                    b = {'src': 'bls_latest', 'titre': f'{nom} – {MONTHS[j.month-1]} {j.year}', 'url': f'https://www.bls.gov/news.release/{page}.nr0.htm#{d}', 'date': h.isoformat(), 'cal': 1}
                    bruts[b['url'] + b['titre']] = b
    par_id, vus, items, gardes = {s['id']: s for s in SOURCES}, set(), [], []
    for b in sorted(bruts.values(), key=lambda b: b['date'], reverse=True):
        d = datetime.fromisoformat(b['date'])
        if b['url'] in vus or d > maintenant + timedelta(hours=1) or maintenant - d > AGE_MAX or b['src'] not in par_id:
            continue
        vus.add(b['url'])
        s = par_id[b['src']]
        t, fr, eng = classer(b['titre'], s)
        # Seules les publications d'un type suivi sont gardées (ni sanctions, ni nominations, ni études locales).
        if not fr or (s['id'] == 'eurostat_maj' and t == 'other'):
            continue
        court = s['nom'].split(' – ')[0]
        titre = f'{fr} – {court}' if fr else b['titre']
        titre_en = f"{eng} – {s['nom_en'].split(' – ')[0]}" if eng else b['titre']
        gardes.append(b)
        items.append({'id': f"{s['id']}-{hashlib.sha1(b['url'].encode()).hexdigest()[:16]}", 'titre': titre, 'titre_en': titre_en,
                      'titre_original': b['titre'], 'type': t, 'source': s['nom'], 'source_en': s['nom_en'], 'url': b['url'],
                      'date': d.strftime('%Y-%m-%dT%H:%M:%S.000Z'),
                      **({'a_verifier': 'Date issue du calendrier officiel ; ouvrez la source pour confirmer la publication.'} if b.get('cal') else {}),
                      **textes(t, s['nom'], s['nom_en'], list(s['marches']), max(s['marches'].values()), False, maintenant - d > timedelta(hours=24))})
        if b.get('cal'):
            items[-1]['explication_simple'] += ' Date tirée du calendrier officiel : ouvrez la source pour lire les résultats.'
            items[-1]['explication_simple_en'] += ' Date taken from the official calendar: open the source to read the results.'
        if len(items) >= NB_MAX:
            break
    return items, gardes, ok, ko


# ---------- agenda ----------
US = ['USD', 'Indices US', 'Or']
FED = ['USD', 'Indices US', 'EUR/USD', 'Or', 'Crypto']
EMETTEURS = {'www.federalreserve.gov': ('Fed', 'Fed'), 'www.ecb.europa.eu': ('BCE', 'ECB'), 'www.bankofengland.co.uk': ('Banque d’Angleterre', 'Bank of England'),
             'www.boj.or.jp': ('Banque du Japon', 'Bank of Japan'), 'www.bls.gov': ('BLS', 'BLS'), 'www.bea.gov': ('BEA', 'BEA'), 'www.eia.gov': ('EIA', 'EIA'), 'ec.europa.eu': ('Eurostat', 'Eurostat')}
BCE = ['EUR', 'EUR/USD', 'Indices Europe', 'Obligations']


def agenda(aujourd):
    cal, L = lire('calendrier.json'), []
    def ajoute(d, titre, titre_en, t, marches, mult, url, heure=None, note=None, note_en=None):
        L.append(dict(date=d, titre=titre, titre_en=titre_en, type=t, marche=marches, mult=mult, url=url, heure=heure, note=note, note_en=note_en))
    for b in lire('agenda_base.json'):
        L.append(b)
    lu, lu_en = cal['verifie_le_fr'], cal['verifie_le_en']
    def officiel(q): return f'Date lue sur le calendrier officiel ({q}) le {lu}.'
    def official(q): return f'Date read from the official calendar ({q}) on {lu_en}.'
    fed = 'https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm'
    for d in cal['fomc']:
        ajoute(d, 'Décision de politique monétaire de la Fed (FOMC)', 'Fed monetary policy decision (FOMC)', 'rate_decision', FED, 1, fed,
               note='La Fed précise que chaque date reste provisoire jusqu’à la réunion précédente.', note_en='The Fed states that each date is tentative until confirmed at the preceding meeting.')
        j = date.fromisoformat(d)
        ajoute((j + timedelta(days=21)).isoformat(), f'Compte rendu de la réunion de la Fed du {j.day} {MOIS[j.month-1]} {j.year}', f'Minutes of the Fed meeting of {j.day} {MONTHS[j.month-1]} {j.year}',
               'minutes', FED, 1, fed, '14:00 (heure de New York)', 'Publié en principe trois semaines après la décision.', 'Normally released three weeks after the decision.')
    for cle, fr, eng, marches, url, q in (
        ('bce', 'de la BCE (conférence de presse)', 'ECB monetary policy decision (press conference)', BCE, 'https://www.ecb.europa.eu/press/calendars/mgcgc/html/index.en.html', 'BCE'),
        ('boe', 'de la Banque d’Angleterre', 'Bank of England monetary policy decision', ['GBP'], 'https://www.bankofengland.co.uk/monetary-policy/upcoming-mpc-dates', 'Bank of England'),
        ('boj', 'de la Banque du Japon', 'Bank of Japan monetary policy decision', ['JPY', 'Indices Asie'], 'https://www.boj.or.jp/en/mopo/mpmsche_minu/index.htm', 'Banque du Japon')):
        for d in cal[cle]:
            ajoute(d, f'Décision de politique monétaire {fr}', eng, 'rate_decision', marches, 1, url, note=officiel(q), note_en=official(q.replace('BCE', 'ECB').replace('Banque du Japon', 'Bank of Japan')))
    ny = '08:30 (heure de New York)'
    def mois_avant(d):
        j = date.fromisoformat(d).replace(day=1) - timedelta(days=1)
        return f'{MOIS[j.month-1]} {j.year}', f'{MONTHS[j.month-1]} {j.year}'
    for d in cal['nfp']:
        m, n = mois_avant(d)
        ajoute(d, f'Emploi et chômage US (NFP) – {m}', f'US jobs and unemployment (NFP) – {n}', 'nfp', US, .9, 'https://www.bls.gov/schedule/news_release/empsit.htm', ny, officiel('BLS'), official('BLS'))
    for d in cal['cpi']:
        m, n = mois_avant(d)
        ajoute(d, f'Inflation US (CPI) – {m}', f'US inflation (CPI) – {n}', 'cpi', US, .9, 'https://www.bls.gov/schedule/news_release/cpi.htm', ny, officiel('BLS'), official('BLS'))
    # BEA : calendrier officiel lu à chaque passage ; en cas de panne, dernier calendrier connu.
    cache = os.path.join(ICI, 'bea.json')
    try:
        bea = json.loads(charger('https://apps.bea.gov/API/signup/release_dates.json'))
        vus = []
        for nom, v in bea.items():
            if not isinstance(v, dict) or not re.fullmatch(r'Gross Domestic Product|Personal Income and Outlays', nom):
                continue
            vus += [[nom, x] for x in v.get('release_dates', [])]
        if vus:
            json.dump(vus, open(cache, 'w'), indent=0)
    except Exception as e:
        print('KO bea', repr(e)[:200])
    for nom, x in (json.load(open(cache)) if os.path.exists(cache) else []):
        d = lire_date(x)
        if not d:
            continue
        pib = nom.startswith('Gross')
        ajoute(d.date().isoformat(), 'Croissance US (PIB)' if pib else 'Inflation PCE et revenus des ménages US', 'US growth (GDP)' if pib else 'PCE inflation and US household income',
               'gdp' if pib else 'cpi', US, .9, 'https://www.bea.gov/news/schedule', ny,
               'Date lue sur le calendrier officiel (BEA).' if pib else "Indicateur d'inflation suivi de près par la Fed.",
               'Date read from the official calendar (BEA).' if pib else 'Inflation indicator closely watched by the Fed.')
    # EIA : chaque mercredi à 10:30, sauf exceptions publiées par l'EIA.
    j = aujourd + timedelta(days=(2 - aujourd.weekday()) % 7)
    for k in range(8):
        d = (j + timedelta(days=7 * k)).isoformat()
        exc = cal['eia_exceptions'].get(d)
        r = date.fromisoformat(exc[0] if exc else d)
        ajoute(r.isoformat(), 'Stocks de pétrole brut US (EIA)', 'US crude oil inventories (EIA)', 'eia_oil_stocks', ['Pétrole', 'CAD'], 1, 'https://www.eia.gov/petroleum/supply/weekly/schedule.php',
               f"{exc[1] if exc else '10:30'} (heure de New York)", 'Rapport hebdomadaire, en principe le mercredi ; il peut être décalé les semaines avec un jour férié.',
               'Weekly report, normally on Wednesday; it may be delayed in weeks with a public holiday.')
    items, vus = [], set()
    for e in sorted(L, key=lambda e: (e['date'], -TYPES[e['type']]['base'], e['titre'])):
        if not aujourd - timedelta(days=1) <= date.fromisoformat(e['date']) <= aujourd + HORIZON:
            continue
        if (e['date'], e['titre_en']) in vus:
            continue
        vus.add((e['date'], e['titre_en']))
        hote = re.sub(r'https://([^/]+)/.*', r'\1', e['url'])
        h = e['heure']
        nom, nom_en = EMETTEURS.get(hote, (hote, hote))
        items.append({'id': 'evt-' + hashlib.sha1((e['date'] + e['titre_en']).encode()).hexdigest()[:12], 'titre': e['titre'], 'titre_en': e['titre_en'], 'type': e['type'],
                      'source': nom, 'source_en': nom_en, 'url': e['url'], 'date': e['date'], 'heure': h,
                      'heure_en': h and h.replace('heure de New York', 'New York time').replace('heure de Luxembourg', 'Luxembourg time').replace('heure de Paris', 'Paris time').replace('heure de Londres', 'London time'),
                      'date_confirmee': True, **textes(e['type'], nom, nom_en, e['marche'], e['mult'], True), 'note': e['note'], 'note_en': e['note_en']})
    return items


def main():
    maintenant = datetime.now(timezone.utc)
    memoire = os.path.join(ICI, 'memoire.json')
    avant = json.load(open(memoire)) if os.path.exists(memoire) else []
    items, gardes, ok, ko = fil(maintenant, avant)
    if not ok:
        sys.exit('Aucune source joignable : fichiers inchangés.')
    tete = {'genere_le': maintenant.strftime('%Y-%m-%dT%H:%M:%S.000Z'), 'mention': FR, 'mention_en': EN}
    os.makedirs(SORTIE, exist_ok=True)
    def ecrire(n, d):
        json.dump(d, open(os.path.join(SORTIE, n), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    a = agenda(maintenant.date())
    ecrire('feed.json', {**tete, 'sources_ok': ok, 'sources_ko': ko, 'items': items})
    ecrire('agenda.json', {**tete, 'items': a})
    json.dump(gardes, open(memoire, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(len(items), 'annonces,', len(a), 'événements ; ok', ok, '; ko', ko)


if __name__ == '__main__':
    main()
