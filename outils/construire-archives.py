"""Construit les archives de publication de CNDP All-in-One.

Usage : python outils/construire-archives.py   (depuis la racine du dépôt ou d'ailleurs)
Produit dans dist/ :
- <skill>.zip et <skill>.skill pour chacun des quatre skills : le seul dossier du skill,
  pour le téléversement dans Claude (Customize > Skills) ou dans ChatGPT (Plugins > Skills > Add) ;
- cndp-all-in-one-plugin.zip : le paquet complet (plugin.json, README.md, LICENSE, pages,
  skills/), pour un annuaire de plugins.
Contrôles avant construction (arrêt avec code 1 si l'un échoue) :
- les deux copies de perimetre-cndp.md sont identiques ;
- aucune valeur A-REMPLACER ne subsiste ;
- chaque skill a un SKILL.md dont le champ name est le nom de son dossier.
Seuls les fichiers suivis par git entrent dans les archives (avec git), et jamais
un fichier de secrets, de garde ou de journal (liste REFUSES).
Les dates des entrées ZIP sont fixes, pour des archives reproductibles.
"""
import fnmatch, os, re, subprocess, sys, zipfile

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(RACINE, 'skills')
DIST = os.path.join(RACINE, 'dist')
PAQUET = 'cndp-all-in-one'
NOMS = ['cndp-submission', 'cndp-code-guard', 'cndp-user-protector', 'cndp-submission-humanizer']
DATE = (2026, 12, 20, 0, 0, 0)
IGNORES = {'.DS_Store', 'Thumbs.db', 'desktop.ini', '__pycache__', '.git'}
HORS_PAQUET = ('.git', '.claude-plugin', 'dist', 'outils', '.gitignore', '.gitattributes', '.github')


# Jamais dans une archive, même suivis par git : secrets, garde et journaux locaux, dossiers de travail.
REFUSES = ('.env', '.env.*', '*.pem', '*.key', '*.p12', '*.pfx', '.cndp-protege', '*.jsonl',
           'cndp-perimetre.json', 'PERIMETRE-DECLARE-CNDP.md', 'CNDP-JOURNAL-CODE.md', '*.tmp')


def suivis():
    """Fichiers suivis par git (chemins absolus), ou None hors d'un dépôt git."""
    try:
        r = subprocess.run(['git', '-c', 'core.quotePath=false', 'ls-files', '-z', '--cached'],
                           cwd=RACINE, capture_output=True)
    except OSError:
        return None
    if r.returncode != 0:
        return None
    return {os.path.normcase(os.path.join(RACINE, p.decode('utf-8'))) for p in r.stdout.split(b'\0') if p}


SUIVIS = suivis()


def fichiers(base):
    for racine, dossiers, noms in os.walk(base):
        dossiers[:] = sorted(d for d in dossiers if d not in IGNORES)
        for n in sorted(noms):
            p = os.path.join(racine, n)
            if n in IGNORES or n.endswith('.pyc') or any(fnmatch.fnmatch(n, m) for m in REFUSES):
                continue
            if SUIVIS is not None and os.path.normcase(p) not in SUIVIS:
                continue  # fichier non suivi par git : jamais publié
            yield p


def ecrire(zip_path, entrees):
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
        for chemin, nom in entrees:
            info = zipfile.ZipInfo(nom.replace(os.sep, '/'), DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            with open(chemin, 'rb') as f:
                z.writestr(info, f.read())
    print('écrit', os.path.relpath(zip_path, RACINE), os.path.getsize(zip_path), 'octets')


def lire(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def controles():
    erreurs = []
    copies = [os.path.join(SKILLS, n, 'references', 'perimetre-cndp.md') for n in ('cndp-submission', 'cndp-code-guard')]
    if not all(os.path.exists(c) for c in copies):
        erreurs.append('perimetre-cndp.md absent de cndp-submission ou de cndp-code-guard')
    elif lire(copies[0]) != lire(copies[1]):
        erreurs.append('les deux copies de perimetre-cndp.md diffèrent')
    for nom in NOMS:
        sk = os.path.join(SKILLS, nom, 'SKILL.md')
        if not os.path.exists(sk):
            erreurs.append(nom + ' : SKILL.md absent')
            continue
        m = re.search(r'^name:\s*(\S+)\s*$', lire(sk), re.M)
        if not m or m.group(1) != nom:
            erreurs.append(nom + ' : le champ name de SKILL.md ne correspond pas au dossier')
    for p in fichiers(RACINE):
        rel = os.path.relpath(p, RACINE)
        if rel.split(os.sep)[0] in ('dist', '.git'):
            continue
        if p.endswith(('.json', '.md')) and 'A-REMPLACER' in lire(p):
            erreurs.append(rel + ' : valeur A-REMPLACER')
    if not os.path.exists(os.path.join(RACINE, 'LICENSE')):
        erreurs.append('LICENSE absent')
    return erreurs


erreurs = controles()
if erreurs:
    print('Construction arrêtée :')
    for e in erreurs:
        print(' -', e)
    sys.exit(1)

os.makedirs(DIST, exist_ok=True)
for nom in NOMS:
    dossier = os.path.join(SKILLS, nom)
    entrees = [(p, os.path.join(nom, os.path.relpath(p, dossier))) for p in fichiers(dossier)]
    for ext in ('.zip', '.skill'):
        ecrire(os.path.join(DIST, nom + ext), entrees)

complet = [(p, os.path.relpath(p, RACINE)) for p in fichiers(RACINE)
           if os.path.relpath(p, RACINE).split(os.sep)[0] not in HORS_PAQUET]
ecrire(os.path.join(DIST, PAQUET + '-plugin.zip'), complet)
