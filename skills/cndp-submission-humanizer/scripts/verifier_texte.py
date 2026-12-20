#!/usr/bin/env python3
"""Relit un courriel ou un document avant envoi (cndp-submission-humanizer).

Usage :
  python verifier_texte.py <fichier> [<fichier>...] [--langue fr|ar|en]
         [--interdits "Nom 1,Nom 2"] [--reference <version d'origine>] [--montrer-valeurs]

Formats : .txt .md .eml .html .htm, .docx (corps, en-têtes, pieds de page et
notes), .pdf (si pymupdf ou pypdf est installé). Les pages scannées ne sont pas lues.

C'est un contrôle lexical partiel : il ne comprend pas le sens. Le signataire
relit toujours. Les valeurs trouvées ne sont pas affichées (numéro de ligne
seulement), sauf --montrer-valeurs, pour une lecture par l'utilisateur.

BLOQUANT (code de sortie 1) :
  - mention d'un outil de rédaction ou d'une IA ;
  - reste de modèle : [à compléter], <...>, {{...}}, TODO, XXX, A-REMPLACER ;
  - nom interdit passé par --interdits ;
  - avec --reference : un fait (nombre, date, référence, formulaire, article,
    adresse électronique, site) présent dans l'original et absent du texte
    réécrit, ou présent dans le texte et absent de l'original.
REVUE (code 3) : le nombre de négations diffère de l'original.
STYLE (avertissements, français) : tournures toutes faites, ponctuation et mise
en forme qui alourdissent un courrier administratif.

Codes de sortie : 0 ; 1 = bloquant ; 2 = contrôle impossible (format, encodage,
texte vide) ; 3 = revue requise.
"""
from __future__ import annotations

import argparse
import html
import os
import re
import sys
import unicodedata
import zipfile

MENTIONS_OUTIL = [
    r"\bchat ?gpt\b", r"\bopenai\b", r"\bclaude\b", r"\banthropic\b", r"\bgemini\b", r"\bcopilot\b",
    r"\bmistral\b", r"\bllama\b", r"\bgpt-?\d", r"intelligence artificielle", r"\b(?:une|l')\s?ia\b",
    r"\bassistant (?:virtuel|ia)\b", r"en tant qu(?:e|')\s?(?:ia|mod[eè]le|assistant)", r"\bas an ai\b",
    r"\blanguage model\b", r"mod[eè]le de langage", r"g[ée]n[ée]r[ée] (?:par|avec|automatiquement)",
    r"r[ée]dig[ée] (?:par|avec) (?:un|une|l')", r"ذكاء اصطناعي",
]
RESTES = [r"\[[^\]\n]{0,60}(?:compl[ée]ter|ins[ée]rer|nom|date|num[ée]ro|adresse|xxx|\.\.\.|…)[^\]\n]{0,40}\]",
          r"<(?![^<>\n]*@)(?!\s*(?:https?:|mailto:|www\.))[^<>\n]{1,40}>(?![^<]*</)", r"\{\{[^}]*\}\}", r"\bTODO\b", r"\bXXX\b", r"A-REMPLACER", r"\blorem ipsum\b"]

# Tournures qui sonnent apprêtées dans un courrier administratif marocain.
TOURNURES = [
    "dans un monde en constante évolution", "il est important de noter", "il convient de souligner",
    "il est essentiel de", "il est crucial de", "en conclusion", "en somme", "en définitive",
    "plonger dans", "naviguer dans", "au cœur de", "pierre angulaire", "témoigne de", "incontournable",
    "véritable", "holistique", "synergie", "levier", "robuste", "fluide", "sans précédent",
    "révolutionn", "paysage", "écosystème", "j'espère que ce message vous trouve", "j'espère que vous allez bien",
    "nous espérons que ce message", "n'hésitez surtout pas", "absolument", "excellente question",
    "je serais ravi", "nous serions ravis", "avec plaisir !", "voici", "ci-dessous vous trouverez",
    "en résumé", "force est de constater", "dans le cadre de notre engagement", "à l'ère du numérique",
    "tirer parti", "mettre en lumière", "un large éventail", "une myriade",
]

RE_FAITS = [
    ("adresse électronique", re.compile(r"[\w.+-]{1,64}@[\w-]{1,63}(?:\.[\w-]{1,63}){1,10}")),
    ("site", re.compile(r"\bhttps?://[^\s)>\]]+|\bwww\.[^\s)>\]]+")),
    ("formulaire", re.compile(r"\bF\d{3}\b")),
    ("délibération", re.compile(r"\bD-\d{2,4}-\d{4}\b")),
    ("article", re.compile(r"\bart(?:icle|\.)\s*\d+(?:-\d+)?", re.I)),
    ("date", re.compile(r"\b\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}\b|\b\d{4}-\d{2}-\d{2}\b")),
    ("nombre", re.compile(r"(?:(?<![\w.,])-)?\b(?:\d[\d  .,]*\d|\d)\b"
                          r"(?:\s?(?:%|€|(?:DH|MAD|dirhams?|euros?|jours?|jour|mois|ans?|années?|semaines?|heures?|minutes?|"
                          r"Mo|Go|days?|months?|years?|weeks?|hours?|يوم|أيام|شهر|أشهر|سنة|سنوات|درهم)(?!\w)))?", re.I)),
]
RE_NEGATIONS = re.compile(r"\b(?:pas|aucune?|jamais|sans|non|ni|not|never|no|without|cannot)\b|n't\b|(?<!\w)(?:لا|لم|لن|ليس|بدون)(?!\w)", re.I)
FORMATS = {".txt", ".md", ".eml", ".html", ".htm", ".docx", ".docm", ".pdf"}


class Illisible(Exception):
    pass


def sans_balises(t: str) -> str:
    t = re.sub(r"(?is)<(script|style).*?</\1>", "", t)
    # L'adresse d'un lien est un fait : la garder à côté de son texte.
    t = re.sub(r"""(?is)<a\b[^>]{0,500}?href\s*=\s*(["'])([^"']{0,2000})\1[^>]{0,500}>(.{0,20000}?)</a>""", r"\3 \2 ", t)
    return html.unescape(re.sub(r"<[^>]+>", " ", t))


def sans_accents(t: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")


def lire_texte(chemin: str) -> str:
    ext = os.path.splitext(chemin)[1].lower()
    if ext not in FORMATS:
        raise Illisible(f"format {ext or 'sans extension'} non pris en charge")
    try:
        texte = extraire(chemin, ext)
    except Illisible:
        raise
    except ImportError as e:
        raise Illisible("bibliothèque PDF absente (pip install pymupdf)") from e
    except Exception as e:  # le détail d'une erreur peut reprendre le contenu
        raise Illisible(f"extraction impossible ({type(e).__name__})") from e
    if not texte.strip():
        raise Illisible("aucun texte extrait (document vide ou scanné)")
    return texte


def extraire(chemin: str, ext: str) -> str:
    if ext in (".docx", ".docm"):
        with zipfile.ZipFile(chemin) as z:
            parties = sorted(n for n in z.namelist()
                             if re.fullmatch(r"word/(?:document|header\d*|footer\d*|footnotes|endnotes)\.xml", n))
            if "word/document.xml" not in parties or sum(z.getinfo(n).file_size for n in parties) > 50_000_000:
                raise Illisible("document Word invalide ou trop volumineux")
            xml = "".join(z.read(n).decode("utf-8") for n in parties)
        xml = re.sub(r"</w:p>", "\n", xml)
        return html.unescape(re.sub(r"<[^>]+>", "", xml))
    if ext == ".pdf":
        try:
            import pymupdf
        except ImportError:
            import pypdf
            return "\n".join(p.extract_text() or "" for p in pypdf.PdfReader(chemin).pages)
        with pymupdf.open(chemin) as d:
            return "\n".join(p.get_text() for p in d)
    if ext == ".eml":  # objet, destinataires et noms des pièces jointes font partie des faits
        import email
        from email import policy
        with open(chemin, "rb") as f:
            msg = email.message_from_binary_file(f, policy=policy.default)
        corps = msg.get_body(preferencelist=("plain", "html"))
        texte = corps.get_content() if corps else ""
        if corps is not None and corps.get_content_type() == "text/html":
            texte = sans_balises(texte)
        if not texte.strip():
            raise Illisible("message sans corps lisible")
        entetes = "".join(f"{k} : {msg[k]}\n" for k in ("Subject", "To", "Cc", "Bcc") if msg[k])
        jointes = "".join(f"Pièce jointe : {p.get_filename()}\n" for p in msg.iter_attachments())
        return f"{entetes}{jointes}\n{texte}"
    with open(chemin, encoding="utf-8-sig") as f:
        t = f.read()
    return sans_balises(t) if ext in (".html", ".htm") else t


def normaliser_fait(genre: str, v: str) -> str:
    v = v.strip().rstrip(".,;:")
    if genre == "nombre":
        m = re.match(r"(-?[\d\s  .,]*\d)(.*)", v, re.S)
        # Espaces = milliers. La virgule est décimale : « 10,50 » n'est pas « 1050 ».
        nombre = re.sub(r"[\s  ]", "", m.group(1)).replace(",", ".")
        return (nombre + " " + m.group(2).strip().lower().rstrip("s")).strip()
    if genre == "article":
        return re.sub(r"\s+", "", v.lower()).replace("article", "art.")
    return v.lower()


def faits(texte: str) -> dict[tuple[str, str], int]:
    """Faits trouvés, chacun avec la position de sa première occurrence."""
    trouves, restant = {}, texte
    for genre, rx in RE_FAITS:
        for m in rx.finditer(restant):
            trouves.setdefault((genre, normaliser_fait(genre, m.group(0))), m.start())
        # un fait n'est compté qu'une fois, sous son genre le plus précis (positions gardées)
        restant = rx.sub(lambda m: " " + "\x00" * (len(m.group(0)) - 1), restant)
    return trouves


def numero_ligne(texte: str, pos: int) -> int:
    return texte.count("\n", 0, pos) + 1


INVISIBLES = re.compile("[\u00ad\u200b-\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069\ufeff]")
RE_MOT = re.compile(r"\w+")


def alphabet(c: str) -> str | None:
    if not c.isalpha():
        return None
    nom = unicodedata.name(c, "")
    for a in ("LATIN", "CYRILLIC", "GREEK", "ARABIC"):
        if nom.startswith(a):
            return a
    return "AUTRE"


def verifier(chemin: str, interdits: list[str], reference: str | None, autorises: list[str] | None = None,
             langue: str = "fr", montrer: bool = False) -> int:
    texte = lire_texte(chemin)
    bas = texte.lower()
    bloquants, style, revue = [], [], []
    autorises = [x.lower() for x in (autorises or [])]
    arabe = re.search("[\u0600-\u06ff]", texte) is not None

    def valeur(v: str) -> str:
        return f" « {v[:60]} »" if montrer else ""

    for m in INVISIBLES.finditer(texte):
        n, code = numero_ligne(texte, m.start()), ord(m.group(0))
        if arabe and (code in (0x200E, 0x200F) or 0x202A <= code <= 0x202E or 0x2066 <= code <= 0x2069):
            style.append((n, f"marque de sens d'écriture U+{code:04X} : normale en texte bilingue, à vérifier"))
        else:
            bloquants.append((n, f"caractère invisible U+{code:04X} : à retirer"))
    for m in RE_MOT.finditer(texte):
        alphabets = {alphabet(c) for c in m.group(0)} - {None}
        if len(alphabets) > 1 and alphabets & {"CYRILLIC", "GREEK"}:
            bloquants.append((numero_ligne(texte, m.start()), f"mot qui mélange des alphabets (homoglyphes){valeur(m.group(0))}"))
    for motif in MENTIONS_OUTIL:
        for m in re.finditer(motif, bas, re.I):
            if m.group(0).lower().strip() in autorises:
                continue  # fait du dossier (prestataire déclaré), autorisé par l'utilisateur
            bloquants.append((numero_ligne(texte, m.start()), f"mention d'outil ou d'IA : « {m.group(0)} »"))
    for motif in RESTES:
        for m in re.finditer(motif, texte, re.I):
            bloquants.append((numero_ligne(texte, m.start()), f"reste de modèle{valeur(m.group(0))}"))
    for k, nom in enumerate(interdits, 1):
        for m in re.finditer(re.escape(sans_accents(nom.lower())), sans_accents(bas)):
            bloquants.append((numero_ligne(texte, m.start()), f"nom interdit n° {k} de --interdits"))
    if langue == "fr":
        for t in TOURNURES:
            for m in re.finditer(re.escape(t), bas):
                style.append((numero_ligne(texte, m.start()), f"tournure toute faite : « {t} »"))
    tirets = texte.count("—")
    if tirets and langue == "fr":
        style.append((0, f"{tirets} tiret(s) cadratin(s) « — » : préférer des virgules, des deux-points ou deux phrases"))
    exclam = texte.count("!")
    if exclam:
        style.append((0, f"{exclam} point(s) d'exclamation : à retirer d'un courrier administratif"))
    if os.path.splitext(chemin)[1].lower() in (".txt", ".eml") and re.search(r"\*\*[^*]+\*\*|^#{1,6} ", texte, re.M):
        style.append((0, "mise en forme Markdown (gras, titres) : un courriel administratif s'écrit en texte simple"))
    if re.search(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", texte):
        style.append((0, "émoji : à retirer"))
    phrases = [p for p in re.split(r"(?<=[.!?])\s+", texte) if len(p.split()) > 3]
    longues = [p for p in phrases if len(p.split()) > 40]
    if longues:
        style.append((0, f"{len(longues)} phrase(s) de plus de 40 mots : couper"))

    if reference:
        source = lire_texte(reference)
        f_ref, f_txt = faits(source), faits(texte)
        for genre, v in sorted(set(f_ref) - set(f_txt)):
            bloquants.append((0, f"fait de l'original absent du texte : {genre}, original ligne "
                                 f"{numero_ligne(source, f_ref[genre, v])}{valeur(v)}"))
        for genre, v in sorted(set(f_txt) - set(f_ref)):
            bloquants.append((numero_ligne(texte, f_txt[genre, v]),
                              f"fait absent de l'original ajouté dans le texte : {genre}{valeur(v)}"))
        avant, apres = len(RE_NEGATIONS.findall(source)), len(RE_NEGATIONS.findall(texte))
        if avant != apres:
            revue.append(f"négations : {avant} dans l'original, {apres} dans le texte ; comparer le sens phrase à phrase")

    print(chemin)
    for n, msg in sorted(bloquants):
        print(f"  ! BLOQUANT{f' (ligne {n})' if n else ''} : {msg}")
    for msg in revue:
        print(f"  ? REVUE : {msg}")
    for n, msg in sorted(style):
        print(f"  - STYLE{f' (ligne {n})' if n else ''} : {msg}")
    if not bloquants and not style and not revue:
        print("  rien à signaler par ce contrôle lexical")
    return 1 if bloquants else 3 if revue else 0


def main() -> int:
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fichiers", nargs="+")
    ap.add_argument("--interdits", default="", help="noms qui ne doivent apparaître nulle part, séparés par des virgules")
    ap.add_argument("--reference", help="version d'origine dont les faits doivent être conservés à l'identique")
    ap.add_argument("--autoriser", default="", help="mentions qui sont des faits du dossier (prestataire d'IA déclaré), "
                    "écrites en entier, séparées par des virgules ; à justifier par écrit")
    ap.add_argument("--langue", choices=["fr", "ar", "en"], default="fr")
    ap.add_argument("--montrer-valeurs", action="store_true", help="pour l'utilisateur sur son poste")
    a = ap.parse_args()
    interdits = [n.strip() for n in a.interdits.split(",") if n.strip()]
    autorises = [x.strip() for x in a.autoriser.split(",") if x.strip()]
    codes = []
    for f in a.fichiers:
        try:
            for chemin in filter(None, (f, a.reference)):
                if not os.path.isfile(chemin):
                    raise Illisible(f"fichier introuvable : {chemin}")
            codes.append(verifier(f, interdits, a.reference, autorises, a.langue, a.montrer_valeurs))
        except Illisible as e:
            print(f"{f} : CONTRÔLE IMPOSSIBLE : {e}")
            codes.append(2)
    for code in (1, 2, 3):
        if code in codes:
            return code
    return 0


if __name__ == "__main__":
    sys.exit(main())
