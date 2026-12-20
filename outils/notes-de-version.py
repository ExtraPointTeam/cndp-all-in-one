"""Extrait de CHANGELOG.md les notes d'une version, dans les cinq langues.

Usage : python outils/notes-de-version.py <version>   (écrit le Markdown sur la sortie standard)
Sortie avec code 1 si une langue ne décrit pas cette version.
"""
import os, re, sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TITRES = {
    'English': ('Release notes', 'Installation: see README.md.'),
    'Français': ('Notes de version', 'Installation : voir README.md.'),
    'Español': ('Notas de la versión', 'Instalación: consulta README.md.'),
    'Italiano': ('Note di rilascio', 'Installazione: vedi README.md.'),
    'العربية': ('ملاحظات الإصدار', 'التثبيت: راجع README.md.'),
}


def notes(texte, version):
    blocs = re.split(r'^#### (.+)$', texte, flags=re.M)
    langues = dict(zip(blocs[1::2], blocs[2::2]))
    sortie = []
    for langue, (titre, installation) in TITRES.items():
        m = re.search(r'^### ' + re.escape(version) + r' — (.+?)$(.*?)(?=^### |^\*\*\*|^</div>|\Z)',
                      langues.get(langue, ''), re.M | re.S)
        if not m:
            sys.exit(f'CHANGELOG.md : version {version} absente pour {langue}')
        partie = (f'#### {langue}\n\n# CNDP All-in-One {version}\n\n## {titre} — {m.group(1).strip()}\n\n'
                  f'{m.group(2).strip()}\n\n{installation}')
        if langue == 'العربية':
            partie = f'<div dir="rtl" lang="ar">\n\n{partie}\n\n</div>'
        sortie.append('***\n\n' + partie)
    return '\n\n'.join(sortie) + '\n'


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(os.path.join(RACINE, 'CHANGELOG.md'), encoding='utf-8') as f:
        sys.stdout.buffer.write(notes(f.read(), sys.argv[1]).encode('utf-8'))
