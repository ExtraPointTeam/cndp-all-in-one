#!/usr/bin/env python3
"""Relit un courriel ou un document avant envoi (cndp-submission-humanizer).

Usage :
  python verifier_texte.py <fichier> [<fichier>...]
         [--interdits "Nom 1,Nom 2"] [--reference <version d'origine>]

Formats : .txt .md .eml .html .htm, .docx (texte du document), .pdf (si
pymupdf ou pypdf est installé).

BLOQUANT (code de sortie 1) :
  - mention d'un outil de rédaction ou d'une IA ;
  - reste de modèle : [à compléter], <...>, {{...}}, TODO, XXX, A-REMPLACER ;
  - nom interdit passé par --interdits ;
  - avec --reference : un fait (nombre, date, référence, formulaire, article,
    adresse électronique, site) présent dans l'original et absent du texte
    réécrit, ou présent dans le texte et absent de l'original.
STYLE (avertissements) : tournures toutes faites, ponctuation et mise en
forme qui alourdissent un courrier administratif.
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
    ("adresse électronique", re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")),
    ("site", re.compile(r"\bhttps?://[^\s)>\]]+|\bwww\.[^\s)>\]]+")),
    ("formulaire", re.compile(r"\bF\d{3}\b")),
    ("délibération", re.compile(r"\bD-\d{2,4}-\d{4}\b")),
    ("article", re.compile(r"\bart(?:icle|\.)\s*\d+(?:-\d+)?", re.I)),
    ("date", re.compile(r"\b\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}\b|\b\d{4}-\d{2}-\d{2}\b")),
    ("nombre", re.compile(r"\b\d[\d  .,]*\d\b|\b\d\b")),
]


def sans_accents(t: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")


def lire_texte(chemin: str) -> str:
    ext = os.path.splitext(chemin)[1].lower()
    if ext in (".docx", ".docm"):
        with zipfile.ZipFile(chemin) as z:
            xml = z.read("word/document.xml").decode("utf-8", "replace")
        xml = re.sub(r"</w:p>", "\n", xml)
        return html.unescape(re.sub(r"<[^>]+>", "", xml))
    if ext == ".pdf":
        try:
            import pymupdf as fitz
        except ImportError:
            try:
                import fitz  # type: ignore
            except ImportError:
                fitz = None
        if fitz:
            with fitz.open(chemin) as d:
                return "\n".join(p.get_text() for p in d)
        import pypdf
        return "\n".join(p.extract_text() or "" for p in pypdf.PdfReader(chemin).pages)
    if ext == ".eml":  # en-têtes de messagerie ignorés, sauf l'objet
        import email
        from email import policy
        with open(chemin, "rb") as f:
            msg = email.message_from_binary_file(f, policy=policy.default)
        corps = msg.get_body(preferencelist=("plain", "html"))
        texte = corps.get_content() if corps else ""
        if corps is not None and corps.get_content_type() == "text/html":
            texte = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?is)<(script|style).*?</\1>", "", texte)))
        return f"Objet : {msg.get('Subject', '')}\n\n{texte}"
    with open(chemin, encoding="utf-8", errors="replace") as f:
        t = f.read()
    if ext in (".html", ".htm"):
        t = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?is)<(script|style).*?</\1>", "", t)))
    return t


def normaliser_fait(genre: str, v: str) -> str:
    v = v.strip().rstrip(".,;:")
    if genre == "nombre":
        return re.sub(r"[\s  .,]", "", v)
    if genre == "article":
        return re.sub(r"\s+", "", v.lower()).replace("article", "art.")
    return v.lower()


def faits(texte: str) -> set[tuple[str, str]]:
    trouves, restant = set(), texte
    for genre, rx in RE_FAITS:
        for m in rx.finditer(restant):
            trouves.add((genre, normaliser_fait(genre, m.group(0))))
        restant = rx.sub(" ", restant)  # un fait n'est compté qu'une fois, sous son genre le plus précis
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


def verifier(chemin: str, interdits: list[str], reference: str | None, autorises: list[str] | None = None) -> int:
    texte = lire_texte(chemin)
    if texte.startswith("\ufeff"):
        texte = texte[1:]  # marque d'ordre d'octets d'un fichier UTF-8 : sans effet
    bas = texte.lower()
    bloquants, style = [], []
    autorises = [x.lower() for x in (autorises or [])]
    for m in INVISIBLES.finditer(texte):
        bloquants.append((numero_ligne(texte, m.start()), f"caractère invisible U+{ord(m.group(0)):04X} : à retirer"))
    for m in RE_MOT.finditer(texte):
        alphabets = {alphabet(c) for c in m.group(0)} - {None}
        if len(alphabets) > 1 and alphabets & {"CYRILLIC", "GREEK"}:
            bloquants.append((numero_ligne(texte, m.start()), f"mot qui mélange des alphabets (homoglyphes) : « {m.group(0)} »"))
    for motif in MENTIONS_OUTIL:
        for m in re.finditer(motif, bas, re.I):
            if any(x in m.group(0).lower() for x in autorises):
                continue  # fait du dossier (prestataire déclaré), autorisé par l'utilisateur
            bloquants.append((numero_ligne(texte, m.start()), f"mention d'outil ou d'IA : « {texte[m.start():m.end()]} »"))
    for motif in RESTES:
        for m in re.finditer(motif, texte, re.I):
            bloquants.append((numero_ligne(texte, m.start()), f"reste de modèle : « {m.group(0)[:50]} »"))
    for nom in interdits:
        for m in re.finditer(re.escape(sans_accents(nom.lower())), sans_accents(bas)):
            bloquants.append((numero_ligne(texte, m.start()), f"nom interdit : « {nom} »"))
    for t in TOURNURES:
        for m in re.finditer(re.escape(t), bas):
            style.append((numero_ligne(texte, m.start()), f"tournure toute faite : « {t} »"))
    tirets = texte.count("—")
    if tirets:
        style.append((0, f"{tirets} tiret(s) cadratin(s) « — » : préférer des virgules, des deux-points ou deux phrases"))
    exclam = texte.count("!")
    if exclam:
        style.append((0, f"{exclam} point(s) d'exclamation : à retirer d'un courrier administratif"))
    if re.search(r"\*\*[^*]+\*\*|^#{1,6} ", texte, re.M):
        style.append((0, "mise en forme Markdown (gras, titres) : un courriel administratif s'écrit en texte simple"))
    if re.search(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", texte):
        style.append((0, "émoji : à retirer"))
    phrases = [p for p in re.split(r"(?<=[.!?])\s+", texte) if len(p.split()) > 3]
    longues = [p for p in phrases if len(p.split()) > 40]
    if longues:
        style.append((0, f"{len(longues)} phrase(s) de plus de 40 mots : couper"))

    if reference:
        f_ref, f_txt = faits(lire_texte(reference)), faits(texte)
        for genre, v in sorted(f_ref - f_txt):
            bloquants.append((0, f"fait de l'original absent du texte : {genre} « {v} »"))
        for genre, v in sorted(f_txt - f_ref):
            bloquants.append((0, f"fait absent de l'original ajouté dans le texte : {genre} « {v} »"))

    print(chemin)
    for n, msg in sorted(bloquants):
        print(f"  ! BLOQUANT{f' (ligne {n})' if n else ''} : {msg}")
    for n, msg in sorted(style):
        print(f"  - STYLE{f' (ligne {n})' if n else ''} : {msg}")
    if not bloquants and not style:
        print("  rien à signaler")
    return 1 if bloquants else 0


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
                    "séparées par des virgules ; à justifier par écrit")
    a = ap.parse_args()
    interdits = [n.strip() for n in a.interdits.split(",") if n.strip()]
    code = 0
    for f in a.fichiers:
        if not os.path.isfile(f):
            print(f"Erreur : fichier introuvable : {f}", file=sys.stderr)
            return 2
        code = max(code, verifier(f, interdits, a.reference, [x.strip() for x in a.autoriser.split(",") if x.strip()]))
    return code


if __name__ == "__main__":
    sys.exit(main())
