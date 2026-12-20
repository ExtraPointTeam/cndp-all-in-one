#!/usr/bin/env python3
"""Contrôle automatique d'un dossier de dépôt CNDP avant envoi.

Usage :
  python check_dossier.py --dossier <dossier de travail> --manifeste <manifeste-depot.json>
         [--dossiers-envoi 01-Formulaires 03-Pieces .] [--limite-mo 10]

Vérifie, pour chaque courriel du manifeste : fichiers présents et lisibles, PDF non chiffrés,
taille encodée (base64) sous la limite, doublons entre courriels, chaînes interdites dans les PDF ;
puis les PDF du dossier ni envoyés ni déclarés « exclus ».

Codes de sortie : 0 = zéro anomalie, contrôle complet ; 1 = au moins une anomalie ; 2 = aucune anomalie
trouvée mais contrôle partiel. Le contrôle est partiel quand ni PyMuPDF (pymupdf) ni pypdf n'est installé :
le script ne peut alors ni détecter un PDF protégé par mot de passe ni lire le texte des PDF pour y chercher
les chaînes interdites. Installer l'un des deux (pip install pymupdf) puis relancer.
"""
import argparse
import json
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ENTETES_MIME_OCTETS = 3000  # marge par pièce (en-têtes MIME, nom de fichier)


def ouvrir_pdf(chemin):
    """Retourne (ok, chiffre, texte, message) ; texte vaut None quand aucune bibliothèque PDF n'est installée."""
    try:
        import pymupdf  # type: ignore
        with pymupdf.open(chemin) as doc:
            chiffre = bool(doc.needs_pass)
            texte = "" if chiffre else "".join(p.get_text() for p in doc)
            return True, chiffre, texte, f"{doc.page_count} p."
    except ImportError:
        pass
    except Exception as e:
        return False, False, "", f"illisible ({e})"
    try:
        from pypdf import PdfReader  # type: ignore
        r = PdfReader(chemin)
        chiffre = bool(r.is_encrypted)
        texte = "" if chiffre else "".join((p.extract_text() or "") for p in r.pages)
        return True, chiffre, texte, f"{len(r.pages)} p."
    except ImportError:
        with open(chemin, "rb") as f:
            debut = f.read(5)
        ok = debut == b"%PDF-"
        return ok, False, None, "en-tête PDF seul" if ok else "en-tête PDF absent"
    except Exception as e:
        return False, False, "", f"illisible ({e})"


def trouver(dossier, nom, index):
    chemin = os.path.join(dossier, nom)
    if os.path.isfile(chemin):
        return os.path.normpath(chemin)
    base = os.path.basename(nom)
    if base != nom.replace("\\", "/").rstrip("/"):
        return None  # chemin précis donné et absent : jamais un fichier du même nom ailleurs
    candidats = index.get(base, [])
    if len(candidats) == 1:
        return candidats[0]
    return None if not candidats else ("AMBIGU", candidats)


class Controle:
    def __init__(self, dossier, manifeste, limite):
        self.dossier = dossier
        self.limite = limite
        self.interdits = [s for s in manifeste.get("interdits", []) if s]
        self.exclus = {os.path.basename(x) for x in manifeste.get("exclus", [])}
        # Chaînes admises dans un fichier précis (document officiel d'un tiers qu'on ne modifie pas).
        self.tolerances = {os.path.basename(k): set(v) for k, v in manifeste.get("tolerances", {}).items()}
        self.anomalies = []
        self.partiel = False  # vrai si un PDF n'a pas pu être ouvert faute de bibliothèque
        self.envoyes = {}
        self.index = {}
        for racine, _, fichiers in os.walk(dossier):
            for fi in fichiers:
                self.index.setdefault(fi, []).append(os.path.normpath(os.path.join(racine, fi)))

    def chaines_interdites(self, chemin, texte):
        with open(chemin, "rb") as f:
            octets = f.read()
        admises = self.tolerances.get(os.path.basename(chemin), set())
        return [s for s in self.interdits
                if s not in admises and (s.lower() in texte.lower() or s.encode("utf-8") in octets)]

    def controler_pdf(self, nom_c, p, chemin):
        ok, chiffre, texte, info = ouvrir_pdf(chemin)
        if texte is None:
            self.partiel = True
            texte = ""
        if not ok:
            self.anomalies.append(f"[{nom_c}] PDF illisible : {p} ({info})")
        if chiffre:
            self.anomalies.append(f"[{nom_c}] PDF protégé par mot de passe : {p}")
        for s in self.chaines_interdites(chemin, texte):
            self.anomalies.append(f"[{nom_c}] chaîne interdite « {s} » dans {p}")
        return info

    def controler_piece(self, nom_c, p):
        """Retourne (taille sur disque, taille encodée) ou (0, 0) si la pièce manque."""
        chemin = trouver(self.dossier, p, self.index)
        if chemin is None:
            self.anomalies.append(f"[{nom_c}] fichier introuvable : {p}")
            print(f"  MANQUANT  {p}")
            return 0, 0
        if isinstance(chemin, tuple):
            self.anomalies.append(f"[{nom_c}] nom ambigu, préciser le chemin : {p} -> {chemin[1]}")
            return 0, 0
        if chemin in self.envoyes:
            self.anomalies.append(f"[{nom_c}] doublon : {p} déjà dans « {self.envoyes[chemin]} »")
        self.envoyes[chemin] = nom_c
        taille = os.path.getsize(chemin)
        if taille == 0:
            self.anomalies.append(f"[{nom_c}] fichier vide : {p}")
        info = self.controler_pdf(nom_c, p, chemin) if chemin.lower().endswith(".pdf") else ""
        print(f"  ok  {os.path.relpath(chemin, self.dossier)}  {taille/1e6:.2f} Mo  {info}")
        encode = (taille + 2) // 3 * 4 + taille // 57 * 2 + ENTETES_MIME_OCTETS
        return taille, encode

    def controler_courriel(self, c):
        nom_c = c.get("nom", "?")
        print(f"\n== Courriel {nom_c}")
        brut = encode = 0
        for p in c.get("pieces", []):
            t, e = self.controler_piece(nom_c, p)
            brut += t
            encode += e
        print(f"  -> {brut/1e6:.2f} Mo sur disque, ~{encode/1e6:.2f} Mo encodés (limite {self.limite} Mo)")
        if encode / 1e6 > self.limite:
            self.anomalies.append(f"[{nom_c}] trop lourd : ~{encode/1e6:.2f} Mo encodés > {self.limite} Mo")
        return brut

    def controler_oublis(self, dossiers_envoi):
        for d in dossiers_envoi:
            base = os.path.join(self.dossier, d)
            if not os.path.isdir(base):
                continue
            if d == ".":
                chemins = [os.path.join(base, n) for n in os.listdir(base)]
            else:
                chemins = [os.path.join(r, f) for r, _, fs in os.walk(base) for f in fs]
            for chemin in map(os.path.normpath, chemins):
                if (chemin.lower().endswith(".pdf") and os.path.isfile(chemin)
                        and chemin not in self.envoyes and os.path.basename(chemin) not in self.exclus):
                    self.anomalies.append(f"PDF ni envoyé ni exclu : {os.path.relpath(chemin, self.dossier)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dossier", required=True)
    ap.add_argument("--manifeste", required=True)
    ap.add_argument("--dossiers-envoi", nargs="*", default=["01-Formulaires", "03-Pieces", "."])
    ap.add_argument("--limite-mo", type=float, default=None)
    a = ap.parse_args()

    with open(a.manifeste, encoding="utf-8") as f:
        m = json.load(f)
    ctl = Controle(os.path.abspath(a.dossier), m, a.limite_mo or float(m.get("limite_mo_encode", 10)))
    total = sum(ctl.controler_courriel(c) for c in m.get("courriels", []))
    print(f"\nTotal envoyé : {len(ctl.envoyes)} fichiers, {total/1e6:.2f} Mo")
    ctl.controler_oublis(a.dossiers_envoi)

    print("\n== Résultat")
    if ctl.partiel:
        print("CONTRÔLE PARTIEL : ni PyMuPDF ni pypdf n'est installé. Non vérifié : PDF protégés par mot de passe,")
        print("chaînes interdites dans le texte des PDF. Installer l'un des deux (pip install pymupdf) puis relancer,")
        print("ou ouvrir chaque PDF et y chercher ces chaînes à la main.")
    if ctl.anomalies:
        for x in ctl.anomalies:
            print(" - " + x)
        print(f"{len(ctl.anomalies)} anomalie(s). Corriger puis relancer.")
        return 1
    if ctl.partiel:
        print("Aucune anomalie sur les contrôles effectués, mais le contrôle n'est pas complet.")
        return 2
    print("Zéro anomalie.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
