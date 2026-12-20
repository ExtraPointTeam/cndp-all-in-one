#!/usr/bin/env python3
"""Journal de preuves chaîné (cndp-user-protector).

Chaque entrée est une ligne JSON ajoutée à la fin du fichier, jamais
réécrite. Elle porte l'empreinte SHA-256 de l'entrée précédente : modifier
ou supprimer une entrée ancienne casse la chaîne, et `verifier` le montre.

Une chaîne peut toutefois être entièrement réécrite par qui a accès au
fichier. Pour s'en prémunir, `sceau` affiche la dernière empreinte :
l'utilisateur la recopie hors de portée de l'agent (courriel à lui-même,
note papier, message horodaté). Une chaîne qui ne retrouve plus ce sceau
a été réécrite.

Commandes :
  ajouter   --journal F --type T --texte "..." [--fichier P]
  verifier  --journal F
  sceau     --journal F
  afficher  --journal F
  empreinte --fichier P     (SHA-256 et taille d'un fichier, sans son contenu)

Types : AVERTISSEMENT, ENGAGEMENT, LECTURE, REFUS, INCIDENT,
DECISION_UTILISATEUR, ENVOI, NOTE.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import sys

TYPES = ["AVERTISSEMENT", "ENGAGEMENT", "LECTURE", "REFUS", "INCIDENT",
         "DECISION_UTILISATEUR", "ENVOI", "NOTE"]
ORIGINE = "0" * 64


def empreinte_fichier(chemin: str) -> tuple[str, int]:
    h = hashlib.sha256()
    taille = 0
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
            taille += len(bloc)
    return h.hexdigest(), taille


def canon(entree: dict) -> str:
    return json.dumps(entree, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def calculer(entree_sans_hash: dict) -> str:
    return hashlib.sha256(canon(entree_sans_hash).encode("utf-8")).hexdigest()


def lire(journal: str) -> list[dict]:
    if not os.path.exists(journal):
        return []
    entrees = []
    with open(journal, encoding="utf-8") as f:
        for n, ligne in enumerate(f, 1):
            if ligne.strip():
                try:
                    entrees.append(json.loads(ligne))
                except json.JSONDecodeError:
                    entrees.append({"_illisible": n})
    return entrees


def verifier(entrees: list[dict]) -> tuple[bool, str]:
    prec = ORIGINE
    for i, e in enumerate(entrees, 1):
        if "_illisible" in e:
            return False, f"ligne {e['_illisible']} illisible"
        h = e.get("hash")
        corps = {k: v for k, v in e.items() if k != "hash"}
        if e.get("n") != i:
            return False, f"entrée {i} : numéro {e.get('n')} au lieu de {i} (entrée supprimée ou insérée)"
        if e.get("prev") != prec:
            return False, f"entrée {i} : chaînage rompu (l'entrée précédente a été modifiée ou supprimée)"
        if calculer(corps) != h:
            return False, f"entrée {i} : contenu modifié après écriture"
        prec = h
    return True, prec


def main() -> int:
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sous = ap.add_subparsers(dest="commande", required=True)
    a = sous.add_parser("ajouter")
    a.add_argument("--journal", required=True)
    a.add_argument("--type", required=True, choices=TYPES)
    a.add_argument("--texte", required=True)
    a.add_argument("--fichier", help="fichier concerné : seuls son chemin, sa taille et son empreinte sont notés")
    for nom in ("verifier", "sceau", "afficher"):
        sous.add_parser(nom).add_argument("--journal", required=True)
    sous.add_parser("empreinte").add_argument("--fichier", required=True)
    args = ap.parse_args()

    if args.commande == "empreinte":
        try:
            h, t = empreinte_fichier(args.fichier)
        except OSError as e:
            print(f"Erreur : {e.strerror} : {args.fichier}", file=sys.stderr)
            return 2
        print(f"SHA-256 {h}  {t} octets  {os.path.abspath(args.fichier)}")
        return 0

    entrees = lire(args.journal)
    ok, info = verifier(entrees)

    if args.commande == "verifier":
        if ok:
            print(f"Journal intègre : {len(entrees)} entrée(s). Sceau actuel : {info}")
            return 0
        print(f"JOURNAL ALTÉRÉ : {info}")
        return 1

    if args.commande == "sceau":
        if not ok:
            print(f"JOURNAL ALTÉRÉ : {info}")
            return 1
        print(f"Sceau : {info}  ({len(entrees)} entrée(s), {dt.datetime.now(dt.timezone.utc):%Y-%m-%dT%H:%M:%SZ})")
        print("Recopiez ce sceau hors de portée de l'agent pour pouvoir prouver plus tard que le journal n'a pas été réécrit.")
        return 0

    if args.commande == "afficher":
        for e in entrees:
            if "_illisible" in e:
                print(f"[ligne {e['_illisible']} illisible]")
                continue
            fichier = f"  [fichier : {e['fichier']['chemin']} sha256={e['fichier']['sha256'][:16]}…]" if e.get("fichier") else ""
            print(f"{e['n']:>4}  {e['ts_utc']}  {e['type']:<20} {e['texte']}{fichier}")
        print("Intègre." if ok else f"ALTÉRÉ : {info}")
        return 0 if ok else 1

    # ajouter
    if not ok:
        print(f"Refus d'écrire : le journal est altéré ({info}). Le signaler à l'utilisateur ; ne pas le réparer en silence.",
              file=sys.stderr)
        return 1
    entree = {
        "n": len(entrees) + 1,
        "ts_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "type": args.type,
        "texte": args.texte,
        "prev": info,
    }
    if args.fichier:
        try:
            h, t = empreinte_fichier(args.fichier)
            entree["fichier"] = {"chemin": os.path.abspath(args.fichier), "taille": t, "sha256": h}
        except OSError:
            entree["fichier"] = {"chemin": os.path.abspath(args.fichier), "taille": None, "sha256": "introuvable"}
    entree["hash"] = calculer(entree)
    dossier = os.path.dirname(os.path.abspath(args.journal))
    os.makedirs(dossier, exist_ok=True)
    with open(args.journal, "a", encoding="utf-8", newline="\n") as f:
        f.write(canon(entree) + "\n")
    print(f"Entrée {entree['n']} ajoutée ({entree['type']}). Sceau : {entree['hash']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
