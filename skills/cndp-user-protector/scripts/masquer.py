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

Limites : un nom de personne dans un texte libre n'est pas reconnu ; un
numéro mal formé peut échapper. Contrôler la copie par échantillon avant de
la confier à l'agent.
"""
from __future__ import annotations

import argparse
import csv
import io
import os
import re
import sys

MOTIFS = [
    ("EMAIL", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")),
    ("IBAN", re.compile(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){3,7}(?: ?[A-Z0-9]{1,4})?\b")),
    ("RIB", re.compile(r"\b\d{3} ?\d{3} ?\d{16} ?\d{2}\b")),
    ("CARTE", re.compile(r"\b(?:\d[ -]?){12,18}\d\b")),
    ("TEL", re.compile(r"(?:\+|00)\d{1,3}[ .-]?\(?\d{1,4}\)?(?:[ .-]?\d{2,4}){2,4}|\b0[5-7](?:[ .-]?\d{2}){4}\b")),
    ("CNIE", re.compile(r"\b[A-Z]{1,2}\d{5,6}\b")),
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
    ap.add_argument("--table", help="fichier de correspondance (contient les vraies valeurs)")
    a = ap.parse_args()

    for cible in filter(None, (a.sortie, a.table)):
        if meme_fichier(a.entree, cible):
            print("Erreur : la sortie et la table doivent être d'autres fichiers que l'entrée.", file=sys.stderr)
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
    if colonnes:
        premiere = contenu.splitlines()[0] if contenu else ""
        separateur = max(",;\t", key=premiere.count)
        lecteur = csv.reader(io.StringIO(contenu), delimiter=separateur)
        lignes = list(lecteur)
        if not lignes:
            print("Erreur : CSV vide.", file=sys.stderr)
            return 2
        entete = [h.strip().lower() for h in lignes[0]]
        manquantes = colonnes - set(entete)
        if manquantes:
            print(f"Erreur : colonnes absentes de l'en-tête : {', '.join(sorted(manquantes))}", file=sys.stderr)
            return 2
        index = {i for i, h in enumerate(entete) if h in colonnes}
        sortie = io.StringIO()
        ecrivain = csv.writer(sortie, delimiter=separateur, lineterminator="\n")
        ecrivain.writerow(lignes[0])
        for ligne in lignes[1:]:
            ecrivain.writerow([m.jeton(entete[i].upper(), v) if i in index and v.strip() else m.texte(v)
                               for i, v in enumerate(ligne)])
        resultat = sortie.getvalue()
    else:
        resultat = m.texte(contenu)

    with open(a.sortie, "w", encoding="utf-8", newline="") as f:
        f.write(resultat)
    if a.table:
        with open(a.table, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["jeton", "valeur"])
            for j, v in m.table.items():
                w.writerow([j, v])

    total = sum(m.comptes.values())
    print(f"Copie masquée : {os.path.abspath(a.sortie)}")
    print("Valeurs masquées : " + (", ".join(f"{g} {n}" for g, n in sorted(m.comptes.items())) if total else "aucune"))
    if a.table:
        print(f"Table de correspondance : {os.path.abspath(a.table)} (contient les vraies valeurs : ne pas la confier à l'agent)")
    print("Contrôler la copie par échantillon : un nom dans un texte libre n'est pas reconnu.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
