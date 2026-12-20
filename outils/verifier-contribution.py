#!/usr/bin/env python3
"""Contrôle une contribution avant fusion : données personnelles et secrets.

Usage :
  python outils/verifier-contribution.py --base origin/main   lignes ajoutées depuis la base
  python outils/verifier-contribution.py --tout               tous les fichiers suivis

Cherche : adresses électroniques hors liste admise, numéros de téléphone, chemins
de poste de travail, secrets connus (jetons, clés privées), mentions d'auteur ou de
copyright autres qu'Extra Point (contribution seulement), adresses d'auteur de commit autres que les adresses
« noreply » de GitHub. Aucune valeur trouvée n'est affichée : seulement le fichier,
la ligne et la catégorie.

Ce contrôle automatique ne remplace pas la relecture humaine : il ne reconnaît pas
un nom de personne.

Codes de sortie : 0 rien trouvé ; 1 problème à corriger ; 2 contrôle impossible ;
3 revue humaine requise (mention d'auteur, adresse d'auteur de commit).
Bibliothèque standard seulement, aucun appel réseau.
"""
import argparse
import os
import re
import subprocess
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

COURRIEL = re.compile(r"[\w.+-]{1,64}@([\w-]{1,63}(?:\.[\w-]{1,63}){1,10})")
DOMAINES_ADMIS = ("extrapoint.ma", "cndp.ma", "users.noreply.github.com", "example.com", "example.org",
                  "example.net", "example.ma", "example.fr")
COURRIELS_ADMIS = ("git@github.com",)
TELEPHONE = re.compile(r"(?<![\w.])(?:(?:\+|00)\d[\d .-]{8,16}\d|0[5-7](?:[ .-]?\d{2}){4})(?![\w])")
CHEMIN_POSTE = re.compile(r"[A-Za-z]:\\+(?:Users|Documents and Settings)\\|/Users/[A-Za-z]|/home/[a-z][\w.-]*/")
SECRETS = re.compile(
    r"ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|gh[ousr]_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|"
    r"sk-[A-Za-z0-9]{20,}|xox[baprs]-[A-Za-z0-9-]{10,}|AIza[0-9A-Za-z_-]{35}|"
    r"-----BEGIN [A-Z ]{0,20}PRIVATE KEY-----")
AUTEUR = re.compile(r"(?i)\b(?:auteur|author|signed-off-by|co-authored-by)\b\s*[:=]|©|\bcopyright\b")
AUTEUR_ADMIS = re.compile(r"(?i)extra point|creative commons|cc by|licen[cs]e|licence|licenza")
FICHIERS_IGNORES = ("LICENSE",)


def git(*args: str) -> str:
    r = subprocess.run(["git", "-c", "core.quotePath=false", *args], cwd=RACINE, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.decode("utf-8", "replace").strip() or "git a échoué")
    return r.stdout.decode("utf-8", "replace")


def courriel_admis(texte: str, domaine: str) -> bool:
    return domaine.lower().endswith(DOMAINES_ADMIS) or any(c in texte for c in COURRIELS_ADMIS)


def examiner(fichier: str, numero: int, ligne: str, problemes: list, revues: list, auteurs: bool) -> None:
    for m in COURRIEL.finditer(ligne):
        if not courriel_admis(m.group(0), m.group(1)):
            problemes.append(f"{fichier}:{numero} : adresse électronique")
    if TELEPHONE.search(ligne):
        problemes.append(f"{fichier}:{numero} : numéro de téléphone")
    if CHEMIN_POSTE.search(ligne):
        problemes.append(f"{fichier}:{numero} : chemin d'un poste de travail")
    if SECRETS.search(ligne):
        problemes.append(f"{fichier}:{numero} : secret ou clé")
    if auteurs and AUTEUR.search(ligne) and not AUTEUR_ADMIS.search(ligne):
        revues.append(f"{fichier}:{numero} : mention d'auteur ou de copyright à relire")


def lignes_ajoutees(base: str):
    fichier = None
    numero = 0
    for ligne in git("diff", "-U0", "--no-color", f"{base}...HEAD").splitlines():
        if ligne.startswith("+++ "):
            fichier = ligne[6:] if ligne.startswith("+++ b/") else None
        elif ligne.startswith("@@"):
            m = re.search(r"\+(\d+)", ligne)
            numero = int(m.group(1)) - 1 if m else 0
        elif ligne.startswith("+") and fichier:
            numero += 1
            yield fichier, numero, ligne[1:]


def lignes_de_tous_les_fichiers():
    for nom in git("ls-files").splitlines():
        chemin = os.path.join(RACINE, nom)
        if not os.path.isfile(chemin):
            continue
        try:
            with open(chemin, encoding="utf-8") as f:
                for i, ligne in enumerate(f, 1):
                    yield nom, i, ligne.rstrip("\n")
        except (UnicodeDecodeError, OSError):
            continue


def main() -> int:
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--base", help="référence git de départ, par exemple origin/main")
    g.add_argument("--tout", action="store_true", help="contrôler tous les fichiers suivis")
    a = p.parse_args()
    problemes, revues = [], []
    try:
        source = lignes_de_tous_les_fichiers() if a.tout else lignes_ajoutees(a.base)
        for fichier, numero, ligne in source:
            if fichier in FICHIERS_IGNORES:
                continue
            examiner(fichier, numero, ligne, problemes, revues, auteurs=not a.tout)
        if a.base:
            for courriel in sorted(set(git("log", "--format=%ae%n%ce", f"{a.base}..HEAD").split())):
                if not courriel.lower().endswith("@users.noreply.github.com"):
                    revues.append("historique : un commit porte une adresse d'auteur qui n'est pas une adresse "
                                  "« noreply » GitHub (à confirmer avec l'auteur)")
                    break
    except (RuntimeError, OSError) as e:
        print(f"Contrôle impossible : {e}", file=sys.stderr)
        return 2
    for x in dict.fromkeys(problemes):
        print("ANOMALIE", x)
    for x in dict.fromkeys(revues):
        print("REVUE", x)
    if problemes:
        return 1
    if revues:
        return 3
    print("Aucune donnée personnelle ni secret trouvé par le contrôle automatique. "
          "La relecture humaine reste nécessaire (noms de personnes, données réelles).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
