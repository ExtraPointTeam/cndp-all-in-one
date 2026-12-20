#!/usr/bin/env python3
"""Contrôle automatique d'un dossier de dépôt CNDP avant envoi.

Usage :
  python check_dossier.py --dossier <dossier de travail> --manifeste <manifeste-depot.json>
         [--dossiers-envoi 01-Formulaires 03-Pieces .] [--limite-mo 10]

Vérifie, pour chaque courriel du manifeste : pièces présentes, à l'intérieur du dossier et lisibles,
PDF non chiffrés, pages sans texte, taille encodée estimée sous la limite, doublons (chemin et contenu),
chaînes interdites ; puis les fichiers du dossier ni envoyés ni déclarés « exclus ».
Il ne juge ni le fond juridique ni le rendu visuel. Il n'affiche jamais une chaîne interdite : seulement
son numéro dans la liste du manifeste.

Format du manifeste : references/depot-et-suivi.md §3.

Codes de sortie : 0 = aucune anomalie dans les contrôles exécutés ; 1 = au moins une anomalie ;
2 = contrôle impossible (dossier, manifeste ou argument invalide) ; 3 = aucune anomalie mais revue requise
(bibliothèque PDF absente, page sans texte non revue, format que le script ne sait pas lire).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
import zipfile
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ENTETES_MIME_OCTETS = 3000  # marge par pièce (en-têtes MIME, nom de fichier)
CORPS_COURRIEL_OCTETS = 20000  # marge par courriel (en-têtes, corps, signature)
TAILLE_MAX_PIECE = 50_000_000
PAGES_MAX = 2000
OFFICE = {".docx", ".xlsx", ".pptx"}


class Invalide(Exception):
    """Contrôle impossible : dossier ou manifeste inutilisable."""


def ouvrir_pdf(chemin):
    """Retourne (ok, chiffre, textes par page, message) ; textes vaut None sans bibliothèque PDF."""
    try:
        import pymupdf  # type: ignore
        with pymupdf.open(chemin) as doc:
            chiffre = bool(doc.needs_pass)
            if doc.page_count > PAGES_MAX:
                return False, chiffre, [], f"plus de {PAGES_MAX} pages"
            textes = [] if chiffre else [p.get_text() for p in doc]
            return True, chiffre, textes, f"{doc.page_count} p."
    except ImportError:
        pass
    except Exception as e:
        return False, False, [], f"illisible ({type(e).__name__})"
    try:
        from pypdf import PdfReader  # type: ignore
        r = PdfReader(str(chemin))
        chiffre = bool(r.is_encrypted)
        if not chiffre and len(r.pages) > PAGES_MAX:
            return False, chiffre, [], f"plus de {PAGES_MAX} pages"
        textes = [] if chiffre else [p.extract_text() or "" for p in r.pages]
        return True, chiffre, textes, f"{len(textes)} p."
    except ImportError:
        with open(chemin, "rb") as f:
            ok = f.read(5) == b"%PDF-"
        return ok, False, None, "en-tête PDF seul" if ok else "en-tête PDF absent"
    except Exception as e:
        return False, False, [], f"illisible ({type(e).__name__})"


def confiner(racine: Path, rel: str) -> Path | None:
    """Fichier régulier sous la racine, ou None s'il manque. ValueError s'il sort du dossier."""
    p = Path(rel.replace("\\", "/"))
    if p.is_absolute() or p.drive or p.root or ".." in p.parts:
        raise ValueError("chemin absolu ou remontant interdit")
    cible = (racine / p).resolve()
    if not cible.is_relative_to(racine):
        raise ValueError("sort du dossier de travail (lien)")
    return cible if cible.is_file() else None


def empreinte(chemin: Path) -> str:
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def cle(rel: str) -> str:
    return Path(rel.replace("\\", "/")).as_posix()


def liste_de_textes(m: dict, champ: str) -> list[str]:
    v = m.get(champ, [])
    if not isinstance(v, list) or not all(isinstance(x, str) and x for x in v):
        raise Invalide(f"« {champ} » doit être une liste de textes non vides")
    return v


def lire_manifeste(chemin: str) -> dict:
    def refuser(constante):
        raise Invalide(f"valeur numérique non admise : {constante}")

    try:
        with open(chemin, encoding="utf-8-sig") as f:
            m = json.load(f, parse_constant=refuser)
    except OSError as e:
        raise Invalide(f"manifeste illisible : {e.strerror}") from e
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        raise Invalide(f"manifeste : JSON ou encodage invalide ({type(e).__name__})") from e
    if not isinstance(m, dict):
        raise Invalide("le manifeste doit être un objet JSON")
    courriels = m.get("courriels")
    if not isinstance(courriels, list) or not courriels:
        raise Invalide("aucun courriel dans le manifeste : rien à contrôler")
    for i, c in enumerate(courriels, 1):
        if not isinstance(c, dict):
            raise Invalide(f"courriel n° {i} : objet attendu")
        if not isinstance(c.setdefault("nom", f"n° {i}"), str) or not c["nom"]:
            raise Invalide(f"courriel n° {i} : « nom » doit être un texte")
        pieces = c.get("pieces")
        if not isinstance(pieces, list) or not pieces or not all(isinstance(p, str) and p for p in pieces):
            raise Invalide(f"courriel n° {i} : « pieces » doit être une liste non vide de chemins")
    for champ in ("interdits", "exclus", "attendus", "reutilisations"):
        liste_de_textes(m, champ)
    for champ in ("tolerances", "revues_visuelles"):
        if not isinstance(m.get(champ, {}), dict):
            raise Invalide(f"« {champ} » doit être un objet")
    for rel, t in m.get("tolerances", {}).items():
        if not (isinstance(t, dict) and isinstance(t.get("sha256"), str) and isinstance(t.get("motif"), str)
                and t["motif"].strip() and isinstance(t.get("chaines"), list)
                and all(isinstance(x, str) for x in t["chaines"])):
            raise Invalide(f"tolérance de « {rel} » : « sha256 », « chaines » et « motif » sont obligatoires")
    limite = m.get("limite_mo_encode", 10)
    if isinstance(limite, bool) or not isinstance(limite, (int, float)):
        raise Invalide("« limite_mo_encode » doit être un nombre")
    return m


class Controle:
    def __init__(self, dossier: Path, m: dict, limite: float):
        self.dossier, self.m, self.limite = dossier, m, limite
        self.interdits = m.get("interdits", [])
        self.exclus = {cle(x) for x in m.get("exclus", [])}
        self.reutilisations = {cle(x) for x in m.get("reutilisations", [])}
        self.tolerances = {cle(k): v for k, v in m.get("tolerances", {}).items()}
        self.revues = {cle(k): v for k, v in m.get("revues_visuelles", {}).items()}
        self.anomalies: list[str] = []
        self.revues_requises: list[str] = []
        self.envoyes: dict[Path, str] = {}
        self.empreintes: dict[str, str] = {}
        self.index: dict[str, list[str]] = {}
        for f in dossier.rglob("*"):
            if f.is_file() and f.resolve().is_relative_to(dossier):
                self.index.setdefault(f.name, []).append(f.relative_to(dossier).as_posix())

    def trouver(self, nom_c: str, rel: str) -> Path | None:
        try:
            chemin = confiner(self.dossier, rel)
            if chemin is None and Path(rel).name == rel:  # nom seul : admis s'il est unique
                candidats = self.index.get(rel, [])
                if len(candidats) > 1:
                    self.anomalies.append(f"[{nom_c}] nom ambigu, préciser le chemin : {rel} -> {candidats}")
                    return None
                chemin = confiner(self.dossier, candidats[0]) if candidats else None
        except (ValueError, OSError) as e:
            self.anomalies.append(f"[{nom_c}] pièce refusée : {rel} ({e})")
            print(f"  REFUSÉ    {rel}")
            return None
        if chemin is None:
            self.anomalies.append(f"[{nom_c}] fichier introuvable : {rel}")
            print(f"  MANQUANT  {rel}")
        return chemin

    def chaines(self, nom_c: str, rel: str, sha: str, contenus: list[bytes], texte: str) -> None:
        t = self.tolerances.get(rel)
        admises = set()
        if t:
            if t["sha256"].lower() == sha:
                admises = set(t["chaines"])
            else:
                self.anomalies.append(f"[{nom_c}] tolérance périmée (le fichier a changé) : {rel}")
        bas = texte.lower()
        for n, s in enumerate(self.interdits, 1):
            if s in admises:
                continue
            if s.lower() in bas or any(s.encode("utf-8") in c for c in contenus):
                self.anomalies.append(f"[{nom_c}] chaîne interdite n° {n} de la liste « interdits » dans {rel}")

    def controler_contenu(self, nom_c: str, rel: str, chemin: Path, sha: str) -> str:
        ext = chemin.suffix.lower()
        data = chemin.read_bytes()
        info, texte, contenus = "", "", [data]
        if ext == ".pdf":
            ok, chiffre, textes, info = ouvrir_pdf(chemin)
            if textes is None:
                self.revues_requises.append(f"bibliothèque PDF absente, contenu non contrôlé : {rel}")
                textes = []
            elif ok and not chiffre:
                vides = [i for i, t in enumerate(textes, 1) if not t.strip()]
                if not textes:
                    self.anomalies.append(f"[{nom_c}] PDF sans page : {rel}")
                elif vides and self.revues.get(rel, "").lower() != sha:
                    self.revues_requises.append(f"page(s) sans texte {vides[:10]} à regarder : {rel} (sha256 {sha})")
            if not ok:
                self.anomalies.append(f"[{nom_c}] PDF illisible : {rel} ({info})")
            if chiffre:
                self.anomalies.append(f"[{nom_c}] PDF protégé par mot de passe : {rel}")
            texte = "".join(textes)
        elif ext in OFFICE:
            try:
                with zipfile.ZipFile(chemin) as z:
                    if sum(i.file_size for i in z.infolist()) > 10 * TAILLE_MAX_PIECE or z.testzip():
                        raise zipfile.BadZipFile
                    contenus += [z.read(n) for n in z.namelist() if n.endswith(".xml")]
                texte = re.sub(r"<[^>]+>", "", b"".join(contenus[1:]).decode("utf-8", "replace"))
            except (zipfile.BadZipFile, RuntimeError, OSError):
                self.anomalies.append(f"[{nom_c}] document Office illisible : {rel}")
        elif ext in (".jpg", ".jpeg", ".png"):
            complet = (data.startswith(b"\xff\xd8") and b"\xff\xd9" in data) if ext != ".png" else \
                (data.startswith(b"\x89PNG\r\n\x1a\n") and b"IEND" in data[-12:])
            if not complet:
                self.anomalies.append(f"[{nom_c}] image invalide ou tronquée : {rel}")
            elif self.revues.get(rel, "").lower() != sha:
                self.revues_requises.append(f"image à regarder : {rel} (sha256 {sha})")
        else:
            self.revues_requises.append(f"format {ext or 'sans extension'} que le script ne sait pas contrôler : {rel}")
        self.chaines(nom_c, rel, sha, contenus, texte)
        return info

    def controler_piece(self, nom_c: str, demande: str) -> tuple[int, int]:
        chemin = self.trouver(nom_c, demande)
        if chemin is None:
            return 0, 0
        rel = chemin.relative_to(self.dossier).as_posix()
        if chemin in self.envoyes and rel not in self.reutilisations:
            self.anomalies.append(f"[{nom_c}] doublon : {rel} déjà dans « {self.envoyes[chemin]} »")
        self.envoyes.setdefault(chemin, nom_c)
        taille = chemin.stat().st_size
        if taille > TAILLE_MAX_PIECE:
            self.anomalies.append(f"[{nom_c}] pièce de plus de {TAILLE_MAX_PIECE // 1_000_000} Mo, non lue : {rel}")
            return taille, taille * 4 // 3
        info = ""
        if taille == 0:
            self.anomalies.append(f"[{nom_c}] fichier vide : {rel}")
        else:
            sha = empreinte(chemin)
            autre = self.empreintes.setdefault(sha, rel)
            if autre != rel and rel not in self.reutilisations:
                self.anomalies.append(f"[{nom_c}] même contenu envoyé deux fois : {autre} et {rel}")
            info = self.controler_contenu(nom_c, rel, chemin, sha)
        print(f"  lu  {rel}  {taille/1e6:.2f} Mo  {info}")
        base64 = (taille + 2) // 3 * 4
        return taille, base64 + base64 // 76 * 2 + ENTETES_MIME_OCTETS

    def controler_courriel(self, c: dict) -> int:
        print(f"\n== Courriel {c['nom']}")
        brut, encode = 0, CORPS_COURRIEL_OCTETS
        for p in c["pieces"]:
            t, e = self.controler_piece(c["nom"], p)
            brut += t
            encode += e
        print(f"  -> {brut/1e6:.2f} Mo sur disque, ~{encode/1e6:.2f} Mo encodés (estimation, limite {self.limite} Mo)")
        if encode / 1e6 > self.limite:
            self.anomalies.append(f"[{c['nom']}] trop lourd : ~{encode/1e6:.2f} Mo encodés > {self.limite} Mo")
        return brut

    def controler_attendus(self) -> None:
        envoyes = {p.relative_to(self.dossier).as_posix() for p in self.envoyes}
        for rel in self.m.get("attendus", []):
            if cle(rel) not in envoyes:
                self.anomalies.append(f"pièce attendue absente de tous les courriels : {rel}")

    def controler_oublis(self, dossiers_envoi: list[str]) -> None:
        for d in dossiers_envoi:
            base = (self.dossier / d).resolve()
            if not base.is_relative_to(self.dossier):
                raise Invalide(f"dossier d'envoi hors du dossier de travail : {d}")
            if not base.is_dir():
                continue
            # À la racine vivent les notes de travail : seuls les PDF y sont des pièces.
            racine = base == self.dossier
            for f in (base.iterdir() if racine else base.rglob("*")):
                if not f.is_file() or (racine and f.suffix.lower() != ".pdf") or f.name.startswith((".", "~$")):
                    continue
                rel = f.relative_to(self.dossier).as_posix()
                if f.resolve() not in self.envoyes and rel not in self.exclus:
                    self.anomalies.append(f"fichier ni envoyé ni exclu : {rel}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dossier", required=True)
    ap.add_argument("--manifeste", required=True)
    ap.add_argument("--dossiers-envoi", nargs="*", default=["01-Formulaires", "03-Pieces", "."])
    ap.add_argument("--limite-mo", type=float, default=None)
    a = ap.parse_args()

    try:
        dossier = Path(a.dossier).resolve()
        if not dossier.is_dir():
            raise Invalide(f"dossier de travail introuvable : {a.dossier}")
        m = lire_manifeste(a.manifeste)
        limite = a.limite_mo if a.limite_mo is not None else float(m.get("limite_mo_encode", 10))
        if not math.isfinite(limite) or limite <= 0:
            raise Invalide("la limite de taille doit être un nombre positif")
        ctl = Controle(dossier, m, limite)
        total = sum(ctl.controler_courriel(c) for c in m["courriels"])
        print(f"\nTotal envoyé : {len(ctl.envoyes)} fichiers, {total/1e6:.2f} Mo")
        ctl.controler_attendus()
        ctl.controler_oublis(a.dossiers_envoi)
    except (Invalide, OSError) as e:
        print(f"CONTRÔLE IMPOSSIBLE : {e}")
        return 2

    print("\n== Résultat")
    for x in dict.fromkeys(ctl.revues_requises):  # une seule fois par fichier, même joint à plusieurs courriels
        print(" ? REVUE : " + x)
    for x in ctl.anomalies:
        print(" - " + x)
    if ctl.anomalies:
        print(f"{len(ctl.anomalies)} anomalie(s). Corriger puis relancer.")
        return 1
    if ctl.revues_requises:
        print(f"CONTRÔLE PARTIEL : aucune anomalie, mais {len(ctl.revues_requises)} point(s) à revoir. Pas « prêt ».")
        return 3
    print("Aucune anomalie dans les contrôles exécutés. Non contrôlés par ce script : fond juridique, "
          "exactitude des faits, rendu visuel des pages.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
