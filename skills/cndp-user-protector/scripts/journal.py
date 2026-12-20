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

Ce chaînage sert l'intégrité du fichier. Il ne prouve ni que tout y a été écrit,
ni qui a écrit, ni l'heure réelle (horloge du poste).

Commandes :
  init      --journal F       (crée un journal neuf ; refuse un fichier existant)
  ajouter   --journal F --type T --texte "..." [--fichier P]
            (--texte - lit le texte sur l'entrée standard)
  verifier  --journal F [--sceau S]    (--sceau : un sceau recopié doit encore s'y trouver)
  sceau     --journal F
  afficher  --journal F
  empreinte --fichier P     (SHA-256 et taille d'un fichier, sans son contenu)

Types : AVERTISSEMENT, ENGAGEMENT, LECTURE, REFUS, INCIDENT,
DECISION_UTILISATEUR, ENVOI, NOTE.

Le texte d'une entrée ne doit contenir ni adresse électronique, ni numéro de
téléphone, de CNIE ou de compte : `ajouter` les refuse.
Codes de sortie : 0 = fait ; 1 = journal altéré ; 2 = impossible.
"""
from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import hashlib
import json
import os
import re
import sys
import time

TYPES = ["AVERTISSEMENT", "ENGAGEMENT", "LECTURE", "REFUS", "INCIDENT",
         "DECISION_UTILISATEUR", "ENVOI", "NOTE"]
ORIGINE = "0" * 64
DONNEES = re.compile(r"[\w.+-]{1,64}@[\w-]{1,63}(?:\.[\w-]{1,63}){1,10}|(?<![\w-])(?:\+|00|0)\d(?:[ .-]?\d){8,}|"
                     r"\b[A-Za-z]{1,2} ?\d{5,7}\b|\b\d{12,}\b")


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


class Refus(Exception):
    def __init__(self, message: str, code: int = 2):
        super().__init__(message)
        self.code = code


def lire(journal: str) -> list[dict]:
    if not os.path.isfile(journal):
        raise Refus(f"journal absent : {journal} (supprimé, mauvais chemin, ou à créer par « init »)")
    entrees = []
    try:
        with open(journal, encoding="utf-8") as f:
            for n, ligne in enumerate(f, 1):
                if ligne.strip():
                    try:
                        e = json.loads(ligne)
                    except json.JSONDecodeError:
                        e = None
                    entrees.append(e if valide(e) else {"_illisible": n})
    except (OSError, UnicodeDecodeError) as e:
        raise Refus(f"journal illisible ({type(e).__name__})") from e
    return entrees


def valide(e) -> bool:
    if not (isinstance(e, dict) and type(e.get("n")) is int
            and all(isinstance(e.get(k), str) for k in ("ts_utc", "type", "texte", "prev", "hash"))):
        return False
    f = e.get("fichier")
    return f is None or (isinstance(f, dict) and isinstance(f.get("chemin"), str) and isinstance(f.get("sha256"), str))


def verifier(entrees: list[dict]) -> tuple[bool, str]:
    prec = ORIGINE
    for i, e in enumerate(entrees, 1):
        if "_illisible" in e:
            return False, f"ligne {e['_illisible']} illisible ou mal formée"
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


@contextlib.contextmanager
def verrou(journal: str, attente: float = 30.0):
    """Un seul écrivain à la fois (verrou du système, relâché si le processus meurt)."""
    with open(journal + ".lock", "a+b") as f:
        fin = time.monotonic() + attente
        while True:
            try:
                if os.name == "nt":
                    import msvcrt
                    f.seek(0)
                    msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError:
                if time.monotonic() > fin:
                    raise Refus("journal occupé par un autre processus")
                time.sleep(0.02)
        try:
            yield
        finally:
            if os.name == "nt":
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)


def initialiser(journal: str) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(journal)), exist_ok=True)
    try:
        os.close(os.open(journal, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600))
    except FileExistsError:
        raise Refus(f"le journal existe déjà : {journal}")


def chemin_note(journal: str, fichier: str) -> str:
    """Relatif au dossier du journal ; hors de ce dossier, le seul nom (pas d'arborescence du poste)."""
    base = os.path.dirname(os.path.abspath(journal))
    try:
        rel = os.path.relpath(os.path.abspath(fichier), base).replace(os.sep, "/")
    except ValueError:
        rel = ".."
    return os.path.basename(fichier) if rel.startswith("..") else rel


def ajouter(journal: str, type_: str, texte: str, fichier: str | None = None, controler_donnees: bool = True) -> dict:
    if not texte.strip():
        raise Refus("texte vide")
    if controler_donnees and DONNEES.search(texte):
        raise Refus("le texte contient une adresse, un numéro ou un identifiant : le décrire sans le recopier")
    with verrou(journal):
        entrees = lire(journal)
        ok, info = verifier(entrees)
        if not ok:
            raise Refus(f"journal altéré ({info}). Le signaler à l'utilisateur ; ne pas le réparer en silence.", 1)
        entree = {
            "n": len(entrees) + 1,
            "ts_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "type": type_,
            "texte": texte,
            "prev": info,
        }
        if fichier:
            try:
                h, t = empreinte_fichier(fichier)
            except OSError:
                h, t = "introuvable", None
            entree["fichier"] = {"chemin": chemin_note(journal, fichier), "taille": t, "sha256": h}
        entree["hash"] = calculer(entree)
        with open(journal, "a", encoding="utf-8", newline="\n") as f:
            f.write(canon(entree) + "\n")
            f.flush()
            os.fsync(f.fileno())
    return entree


def executer(args) -> int:
    if args.commande == "empreinte":
        try:
            h, t = empreinte_fichier(args.fichier)
        except OSError as e:
            raise Refus(f"{e.strerror} : {args.fichier}") from e
        print(f"SHA-256 {h}  {t} octets  {os.path.basename(args.fichier)}")
        return 0
    if args.commande == "init":
        initialiser(args.journal)
        print(f"Journal créé : {args.journal}")
        return 0
    if args.commande == "ajouter":
        texte = sys.stdin.buffer.read().decode("utf-8-sig").strip() if args.texte == "-" else args.texte
        e = ajouter(args.journal, args.type, texte, args.fichier)
        print(f"Entrée {e['n']} ajoutée ({e['type']}). ts_utc : {e['ts_utc']}. Sceau : {e['hash']}")
        return 0

    entrees = lire(args.journal)
    ok, info = verifier(entrees)

    if args.commande == "verifier":
        if not ok:
            print(f"JOURNAL ALTÉRÉ : {info}")
            return 1
        if args.sceau and args.sceau.lower() not in [e["hash"] for e in entrees]:
            print("JOURNAL ALTÉRÉ : le sceau recopié ne s'y trouve plus (réécrit, tronqué ou autre fichier).")
            return 1
        print(f"Chaîne intègre : {len(entrees)} entrée(s). Sceau actuel : {info}")
        return 0

    if args.commande == "sceau":
        if not ok:
            print(f"JOURNAL ALTÉRÉ : {info}")
            return 1
        print(f"Sceau : {info}  ({len(entrees)} entrée(s), {dt.datetime.now(dt.timezone.utc):%Y-%m-%dT%H:%M:%SZ})")
        print("Recopiez ce sceau hors de portée de l'agent, puis contrôlez avec « verifier --sceau ».")
        return 0

    for e in entrees:  # afficher
        if "_illisible" in e:
            print(f"[ligne {e['_illisible']} illisible]")
            continue
        fichier = f"  [fichier : {e['fichier']['chemin']} sha256={e['fichier']['sha256'][:16]}…]" if e.get("fichier") else ""
        print(f"{e['n']:>4}  {e['ts_utc']}  {e['type']:<20} {e['texte']}{fichier}")
    print("Intègre." if ok else f"ALTÉRÉ : {info}")
    return 0 if ok else 1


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
    a.add_argument("--fichier", help="fichier concerné : seuls son nom, sa taille et son empreinte sont notés")
    for nom in ("init", "verifier", "sceau", "afficher"):
        c = sous.add_parser(nom)
        c.add_argument("--journal", required=True)
        if nom == "verifier":
            c.add_argument("--sceau")
    sous.add_parser("empreinte").add_argument("--fichier", required=True)
    try:
        return executer(ap.parse_args())
    except Refus as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return e.code
    except (OSError, UnicodeDecodeError) as e:
        print(f"Erreur : {type(e).__name__}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
