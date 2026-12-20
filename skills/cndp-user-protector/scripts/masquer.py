#!/usr/bin/env python3
"""Masque les données personnelles d'un fichier texte AVANT que l'agent le lise.

Le fichier d'origine n'est jamais lu par l'agent : l'utilisateur (ou l'agent,
sans afficher le contenu) lance ce script, qui écrit une copie masquée et
n'affiche que des comptes. L'agent ne lit ensuite que la copie.

Masqués : adresses électroniques, numéros de téléphone marocains et
internationaux, numéros de CNIE, RIB marocains (24 chiffres), IBAN, numéros
de carte bancaire (contrôle de Luhn), adresses IPv4. Avec --colonnes, des
colonnes entières d'un CSV (noms, prénoms, adresses…).

Usage :
  python masquer.py --entree clients.csv --sortie clients-masque.csv
         [--colonnes nom,prenom,adresse] [--table table-correspondance.csv]

--table écrit la correspondance jeton -> valeur réelle : ce fichier contient
les données d'origine ; il reste chez l'utilisateur, ne se lit pas par
l'agent et se protège (.cndp-protege).

Les sorties sont des fichiers neufs : un fichier existant n'est jamais écrasé.

Limites : c'est une pseudonymisation partielle, jamais une anonymisation. Un nom
de personne dans un texte libre n'est pas reconnu ; un numéro mal formé peut
échapper. Contrôler la copie par échantillon avant de
la confier à l'agent.
"""
from __future__ import annotations

import argparse
import csv
import io
import os
import re
import sys
import tempfile

MOTIFS = [
    ("EMAIL", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")),
    ("IBAN", re.compile(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){3,7}(?: ?[A-Z0-9]{1,4})?\b")),
    ("RIB", re.compile(r"\b\d{3} ?\d{3} ?\d{16} ?\d{2}\b")),
    ("CARTE", re.compile(r"\b(?:\d[ -]?){12,18}\d\b")),
    ("TEL", re.compile(r"(?:\+|00)\d{1,3}[ .-]?\(?\d{1,4}\)?(?:[ .-]?\d{2,4}){2,4}|\b0[5-7](?:[ .-]?\d{2}){4}\b")),
    ("CNIE", re.compile(r"\b(?:[A-Z]{1,2}[ .-]?|[A-Za-z]{1,2}-?)\d{5,7}\b")),
    ("IP", re.compile(r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b")),
]


def luhn(chiffres: str) -> bool:
    total, double = 0, False
    for c in reversed(chiffres):
        n = int(c)
        if double:
            n = n * 2 - 9 if n > 4 else n * 2
        total += n
        double = not double
    return total % 10 == 0


class Masqueur:
    def __init__(self) -> None:
        self.table: dict[str, str] = {}
        self.inverse: dict[tuple[str, str], str] = {}
        self.comptes: dict[str, int] = {}

    def jeton(self, genre: str, valeur: str) -> str:
        cle = (genre, valeur)
        if cle not in self.inverse:
            self.comptes[genre] = self.comptes.get(genre, 0) + 1
            j = f"[{genre}_{self.comptes[genre]}]"
            self.inverse[cle] = j
            self.table[j] = valeur
        return self.inverse[cle]

    def texte(self, t: str) -> str:
        for genre, rx in MOTIFS:
            def remplacer(m: re.Match, genre=genre) -> str:
                v = m.group(0)
                if genre == "CARTE":
                    chiffres = re.sub(r"\D", "", v)
                    if not (13 <= len(chiffres) <= 19 and luhn(chiffres)):
                        return v
                return self.jeton(genre, v)
            t = rx.sub(remplacer, t)
        return t


def meme_fichier(a: str, b: str) -> bool:
    if os.path.exists(a) and os.path.exists(b):
        try:
            if os.path.samefile(a, b):
                return True
        except OSError:
            pass
    return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))


def neutraliser(v: str) -> str:
    """Empêche un tableur d'interpréter une cellule comme une formule."""
    if v[:1] in ("=", "+", "-", "@", "\t", "\r") and not re.fullmatch(r"[+-]?[\d .,]+", v):
        return "'" + v
    return v


def publier(chemin: str, contenu: str) -> None:
    """Écrit un fichier neuf, lisible par son seul propriétaire, sans jamais écraser."""
    fd, temporaire = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(chemin)), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(contenu)
        if os.name == "nt":
            os.rename(temporaire, chemin)  # échoue si la destination existe
        else:
            os.link(temporaire, chemin)
    finally:
        if os.path.exists(temporaire):
            os.remove(temporaire)


def masquer_csv(contenu: str, colonnes: set, separateur: str | None, m: Masqueur) -> str:
    if not contenu.strip():
        raise ValueError("CSV vide")
    premiere = contenu.splitlines()[0]
    if not separateur:
        presents = [c for c in ",;\t" if c in premiere]
        if len(presents) > 1:
            raise ValueError("séparateur ambigu : préciser --separateur")
        separateur = presents[0] if presents else ","
    try:
        lignes = list(csv.reader(io.StringIO(contenu), delimiter=separateur, strict=True))
    except csv.Error as e:
        raise ValueError("CSV mal formé") from e
    entete = [h.strip().lower() for h in lignes[0]]
    if len(set(entete)) != len(entete):
        raise ValueError("en-tête avec des colonnes en double")
    if any(m.texte(h) != h for h in lignes[0]):
        raise ValueError("l'en-tête contient des données : la première ligne doit nommer les colonnes")
    manquantes = colonnes - set(entete)
    if manquantes:
        raise ValueError(f"colonnes absentes de l'en-tête : {', '.join(sorted(manquantes))}")
    irregulieres = [n for n, ligne in enumerate(lignes[1:], 2) if ligne and len(ligne) != len(entete)]
    if irregulieres:
        raise ValueError(f"lignes de largeur différente de l'en-tête : {irregulieres[:5]}")
    index = {i for i, h in enumerate(entete) if h in colonnes}
    sortie = io.StringIO()
    ecrivain = csv.writer(sortie, delimiter=separateur, lineterminator="\n")
    ecrivain.writerow([neutraliser(h) for h in lignes[0]])
    for ligne in lignes[1:]:
        ecrivain.writerow([m.jeton(entete[i].upper(), v) if i in index and v.strip() else neutraliser(m.texte(v))
                           for i, v in enumerate(ligne)])
    return sortie.getvalue()


def main() -> int:
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--entree", required=True)
    ap.add_argument("--sortie", required=True)
    ap.add_argument("--colonnes", default="", help="colonnes CSV à masquer en entier, séparées par des virgules")
    ap.add_argument("--separateur", choices=[",", ";", "\t"], help="séparateur du CSV s'il est ambigu")
    ap.add_argument("--table", help="fichier de correspondance (contient les vraies valeurs)")
    a = ap.parse_args()

    for cible in filter(None, (a.sortie, a.table)):
        if meme_fichier(a.entree, cible) or os.path.lexists(cible):
            print(f"Erreur : {cible} existe déjà ; la sortie et la table doivent être des fichiers neufs.",
                  file=sys.stderr)
            return 2
    if a.table and meme_fichier(a.sortie, a.table):
        print("Erreur : la table doit être un autre fichier que la sortie.", file=sys.stderr)
        return 2
    try:
        with open(a.entree, encoding="utf-8-sig", newline="") as f:
            contenu = f.read()
    except UnicodeDecodeError:
        print("Erreur : fichier non UTF-8 ; l'enregistrer en UTF-8 (ou exporter en CSV UTF-8) et relancer.", file=sys.stderr)
        return 2
    except OSError as e:
        print(f"Erreur : {e.strerror} : {a.entree}", file=sys.stderr)
        return 2

    m = Masqueur()
    colonnes = {c.strip().lower() for c in a.colonnes.split(",") if c.strip()}
    try:
        resultat = masquer_csv(contenu, colonnes, a.separateur, m) if colonnes else m.texte(contenu)
        publier(a.sortie, resultat)
        if a.table:
            table = io.StringIO()
            w = csv.writer(table)
            w.writerow(["jeton", "valeur"])
            for j, v in m.table.items():
                w.writerow([j, neutraliser(v)])
            try:
                publier(a.table, table.getvalue())
            except OSError:
                os.remove(a.sortie)
                raise
    except ValueError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 2
    except OSError as e:
        print(f"Erreur : écriture impossible ({type(e).__name__}) ; rien n'a été produit.", file=sys.stderr)
        return 2

    total = sum(m.comptes.values())
    print(f"Copie masquée : {os.path.abspath(a.sortie)}")
    print("Valeurs masquées : " + (", ".join(f"{g} {n}" for g, n in sorted(m.comptes.items())) if total else "aucune"))
    if a.table:
        print(f"Table de correspondance : {os.path.abspath(a.table)} (vraies valeurs : la garder hors de portée de "
              "l'agent et la supprimer dès qu'elle ne sert plus)")
    print("Pseudonymisation partielle, pas une anonymisation : contrôler la copie avant de la confier à l'agent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
