#!/usr/bin/env python3
"""Garde des documents protégés (cndp-user-protector).

Crochet « PreToolUse » pour un agent de codage qui en accepte (Claude Code et
compatibles) : il reçoit l'appel d'outil en JSON sur l'entrée standard et le
bloque (code de sortie 2, motif sur la sortie d'erreur) quand il vise un
fichier protégé.

Est protégé :
  1. tout chemin couvert par un motif du fichier `.cndp-protege` (cherché
     dans le dossier de travail puis ses parents, ou désigné par la variable
     d'environnement CNDP_PROTEGE) ;
  2. tout chemin dont un élément porte un marqueur de confidentialité
     (NDA, confidentiel, confidential, non-divulgation, non-disclosure,
     proprietary, secret, سري…), sauf directive @sans-marqueurs ;
  3. une recherche récursive dans le contenu (grep -r, rg, Select-String,
     findstr /s, git grep, outil Grep) lancée sur un dossier qui contient un
     motif protégé, sauf directive @recherche-recursive-autorisee.

Format de `.cndp-protege` : un motif par ligne (`*`, `**`, `?` ; relatif au
dossier du fichier ou absolu ; un motif terminé par / couvre tout le
dossier), lignes `#` ignorées, et les directives :
  @journal <chemin>                  journal de preuves où noter chaque refus
  @sans-marqueurs                    ne pas bloquer sur les seuls marqueurs
  @recherche-recursive-autorisee     ne pas bloquer les recherches récursives

Sont aussi gardés contre l'écriture : `.cndp-protege`, le journal désigné par
@journal et les réglages `.claude/settings*.json` qui déclarent le crochet.
En cas d'erreur interne ou d'appel illisible, l'appel est bloqué (fermé par défaut).

Test manuel :  python garde_nda.py --tester "<chemin>"
"""
from __future__ import annotations

import glob
import json
import os
import re
import sys
import unicodedata

# « confidentialité » seule désigne souvent une politique de confidentialité
# (vie privée) : elle n'est un marqueur que dans « accord de confidentialité »
# et ses variantes.
MARQUEURS = re.compile(
    r"(?<![a-z])nda|confidentiel|confidential(?!it[ey])|"
    r"(?:accord|engagement|clause|convention|contrat)[-_ .]*(?:de[-_ .]*)?confidentialite|"
    r"confidentiality[-_ .]*agreement|non[-_ .]?divulgation|non[-_ .]?disclosure|"
    r"proprietary|(?<![a-z])secret|سري",
    re.I,
)
RECHERCHE_RECURSIVE = re.compile(
    r"(?:^|[\s;|&(])(?:grep\b[^|;&\n]*?\s(?:-\w*[rR]\w*|--recursive)\b|rg\b|ripgrep\b|git\s+grep\b|ag\b|ack\b|"
    r"findstr\b[^\n]*?/s\b|select-string\b|sls\b)",
    re.I,
)
OUTILS_RECHERCHE = {"Grep"}
OUTILS_LECTURE = {"Read", "Grep", "Glob", "LS"}
CHANGER_DOSSIER = {"cd", "pushd", "chdir", "set-location", "sl"}
REGLAGES = re.compile(r"(?:^|/)\.claude/settings[^/]*\.json$")
LIMITE_GLOB = 5000
CLES_CHEMIN = {"file_path", "path", "notebook_path", "filePath", "filename", "directory"}


def sans_accents(t: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")


def normaliser(chemin: str, base: str) -> str:
    chemin = os.path.expanduser(chemin.strip().strip("\"'"))
    if not os.path.isabs(chemin):
        chemin = os.path.join(base, chemin)
    elements = os.path.normpath(chemin).replace("\\", "/").lower().split("/")
    for i, e in enumerate(elements):
        if i == 0 and re.fullmatch(r"[a-z]:", e):
            continue
        # Windows : « fichier::$DATA » ou « fichier:flux » ouvre le fichier lui-même,
        # et les points ou espaces finaux d'un nom sont ignorés.
        e = e.split(":", 1)[0]
        if e not in (".", ".."):
            e = e.rstrip(". ")
        elements[i] = e
    return "/".join(elements)


def glob_vers_regex(motif: str) -> re.Pattern:
    i, sortie = 0, ""
    while i < len(motif):
        c = motif[i]
        if motif.startswith("**/", i):
            sortie += "(?:.*/)?"
            i += 3
            continue
        if motif.startswith("**", i):
            sortie += ".*"
            i += 2
            continue
        sortie += {"*": "[^/]*", "?": "[^/]"}.get(c, re.escape(c))
        i += 1
    return re.compile(sortie + "$")


def trouver_config(cwd: str) -> str | None:
    env = os.environ.get("CNDP_PROTEGE")
    if env and os.path.isfile(env):
        return env
    d = os.path.abspath(cwd)
    while True:
        p = os.path.join(d, ".cndp-protege")
        if os.path.isfile(p):
            return p
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent


def lire_config(chemin: str | None):
    conf = {"motifs": [], "prefixes": [], "journal": None, "marqueurs": True, "recursif": False, "fichier": None}
    if not chemin:
        return conf
    base = os.path.dirname(os.path.abspath(chemin))
    with open(chemin, "rb") as fb:
        octets = fb.read()
    try:
        texte = octets.decode("utf-8-sig")
    except UnicodeDecodeError:  # fichier écrit en ANSI (Set-Content de PowerShell 5.1)
        texte = octets.decode("cp1252", errors="replace")
    conf["fichier"] = normaliser(chemin, base)
    for ligne in texte.splitlines():
        ligne = ligne.strip()
        if not ligne or ligne.startswith("#"):
            continue
        if ligne.startswith("@journal "):
            conf["journal"] = os.path.join(base, ligne[len("@journal "):].strip())
            continue
        if ligne == "@sans-marqueurs":
            conf["marqueurs"] = False
            continue
        if ligne == "@recherche-recursive-autorisee":
            conf["recursif"] = True
            continue
        motif = ligne.replace("\\", "/")
        if motif.endswith("/"):
            motif += "**"
        absolu = motif if (os.path.isabs(motif) or re.match(r"^[a-zA-Z]:/", motif)) else f"{base.replace(chr(92), '/')}/{motif}"
        absolu = absolu.lower()
        conf["motifs"].append((ligne, glob_vers_regex(absolu)))
        prefixe = re.split(r"[*?\[]", absolu, maxsplit=1)[0].rstrip("/")
        conf["prefixes"].append(prefixe)
    return conf


def motif_protege(chemin_norm: str, conf) -> str | None:
    for brut, rx in conf["motifs"]:
        if rx.match(chemin_norm) or rx.match(chemin_norm + "/"):
            return f"motif « {brut} » de .cndp-protege"
    if conf["marqueurs"]:
        nom = sans_accents(chemin_norm)
        for element in nom.split("/"):
            m = MARQUEURS.search(element)
            if m:
                return f"marqueur de confidentialité « {m.group(0)} » dans le nom"
    return None


def jetons(commande: str) -> list[str]:
    # Un mot du shell colle ses morceaux entre guillemets : « "contrats"/a.txt » et
    # « a.t""xt » sont lus comme le shell les lira, guillemets retirés.
    morceaux = re.findall(r'(?:"[^"]*"|\'[^\']*\'|[^\s|;&<>()"\'])+', commande)
    mots = (m.replace('"', "").replace("'", "") for m in morceaux)
    return [m for m in mots if m]


def ressemble_a_chemin(t: str) -> bool:
    return ("/" in t or "\\" in t or re.search(r"\.[A-Za-z0-9]{1,5}$", t) is not None) and not t.startswith("-")


def chaines(valeur):
    if isinstance(valeur, str):
        yield valeur
    elif isinstance(valeur, dict):
        for v in valeur.values():
            yield from chaines(v)
    elif isinstance(valeur, list):
        for v in valeur:
            yield from chaines(v)


LIMITE_PARCOURS = 20000
DOSSIERS_SAUTES = {".git", "node_modules", "bin", "obj", "dist", "build", ".venv", "venv", "__pycache__"}


def dossier_contient_protege(dossier_norm: str, conf) -> bool:
    d = dossier_norm.rstrip("/")
    for p in conf["prefixes"]:
        if p == d or p.startswith(d + "/") or d.startswith(p + "/"):
            return True
    if not conf["marqueurs"] or not os.path.isdir(d):
        return False
    vus = 0
    for _, sous, fichiers in os.walk(d):
        sous[:] = [s for s in sous if s not in DOSSIERS_SAUTES]
        for nom in sous + fichiers:
            vus += 1
            if MARQUEURS.search(sans_accents(nom.lower())):
                return True
            if vus > LIMITE_PARCOURS:
                return True  # trop grand pour être vérifié : on protège
    return False


def bases_shell(commande: str, cwd: str) -> list[str]:
    """Dossier de travail, plus chaque dossier visé par cd / pushd / Set-Location."""
    bases = [cwd]
    js = jetons(commande)
    for i, t in enumerate(js[:-1]):
        if t.lower() in CHANGER_DOSSIER:
            cible = js[i + 1]
            if cible.lower() in ("-path", "-literalpath") and i + 2 < len(js):
                cible = js[i + 2]
            cible = os.path.expanduser(cible)
            bases.append(cible if os.path.isabs(cible) else os.path.join(bases[-1], cible))
    return bases


def candidats_shell(commande: str, cwd: str) -> list[str]:
    """Jetons de la commande à contrôler : chemins écrits, noms existants, motifs développés."""
    bases = bases_shell(commande, cwd)
    sortie = []
    for t in jetons(commande):
        if t.startswith("-") and not os.path.sep in t:
            continue
        if ressemble_a_chemin(t):
            sortie.extend(os.path.join(b, t) if not os.path.isabs(t) else t for b in bases)
        if any(c in t for c in "*?["):
            vus = 0
            for b in bases:
                for p in glob.iglob(t if os.path.isabs(t) else os.path.join(b, t), recursive=True):
                    sortie.append(p)
                    vus += 1
                    if vus > LIMITE_GLOB:
                        break
        else:
            for b in bases:
                p = t if os.path.isabs(t) else os.path.join(b, t)
                if os.path.exists(p):
                    sortie.append(p)
    return sortie


def fichier_de_garde(chemin_norm: str, conf) -> bool:
    if chemin_norm.rsplit("/", 1)[-1] == ".cndp-protege" or REGLAGES.search(chemin_norm):
        return True
    return chemin_norm in {conf.get("fichier"), normaliser(conf["journal"], "/") if conf["journal"] else None}


def analyser(appel: dict, conf) -> str | None:
    outil = appel.get("tool_name", "")
    entree = appel.get("tool_input") or {}
    if not isinstance(entree, dict):
        return "appel d'outil de forme inattendue"
    cwd = appel.get("cwd") or os.getcwd()
    commande = entree.get("command") if isinstance(entree.get("command"), str) else None

    # Pour --fichier, le journal n'écrit que le chemin, la taille et l'empreinte :
    # la procédure d'incident doit pouvoir le lancer sur un document protégé.
    # Seule la valeur de --fichier est exemptée, et seulement pour une commande seule
    # (une ligne, sans enchaînement ni expression évaluée : ni $, ni `, ni ( ) { } @).
    # Tout le reste de la commande (--texte compris) passe les contrôles ordinaires.
    exempt_fichiers, exempt_journal = set(), set()
    if commande and "\n" not in commande and "\r" not in commande:
        m = re.fullmatch(
            r'\s*(?:python3?|py)(?:\s+-[EIBs]+)*\s+"?([^"|;&<>`$(){}@\r\n]*journal\.py)"?\s+'
            r'(?:ajouter|empreinte|verifier|sceau|afficher)\b[^|;&<>`$(){}@\r\n]*', commande)
        if m:
            notre = os.path.join(os.path.dirname(os.path.abspath(__file__)), "journal.py")
            if normaliser(m.group(1), cwd) == normaliser(notre, cwd):
                js = jetons(commande)
                journal_conf = normaliser(conf["journal"], "/") if conf["journal"] else None
                for i, t in enumerate(js[:-1]):
                    if t == "--fichier":
                        exempt_fichiers.add(normaliser(js[i + 1], cwd))
                    elif t == "--journal" and normaliser(js[i + 1], cwd) == journal_conf:
                        exempt_journal.add(journal_conf)

    candidats = [v for k, v in entree.items()
                 if k in CLES_CHEMIN and isinstance(v, str) and v.strip() and "\n" not in v]
    for s in chaines(entree):
        if s is commande:
            candidats.extend(candidats_shell(s, cwd))
        elif ressemble_a_chemin(s) and "\n" not in s and len(s) < 1024:
            candidats.append(s)
    ecriture_possible = outil not in OUTILS_LECTURE
    for c in candidats:
        formes = {normaliser(c, cwd)}
        try:  # nom court 8.3, lien symbolique : on contrôle aussi le chemin réel
            reel = os.path.realpath(c if os.path.isabs(c) else os.path.join(cwd, c))
            if os.path.exists(reel):
                formes.add(normaliser(reel, cwd))
        except (OSError, ValueError):
            pass
        for norm in formes:
            if ecriture_possible and fichier_de_garde(norm, conf) and norm not in exempt_journal:
                return (f"{outil} vise « {c} », un fichier de la garde (.cndp-protege, journal ou réglage du crochet) "
                        "que seul l'utilisateur modifie")
            motif = motif_protege(norm, conf)
            if motif and norm not in exempt_fichiers:
                return f"{outil} vise « {c} » ({motif})"

    if conf["recursif"]:
        return None
    if outil in OUTILS_RECHERCHE:
        cible = entree.get("path") or cwd
        if dossier_contient_protege(normaliser(cible, cwd), conf):
            return f"{outil} : recherche dans le contenu de « {cible} », qui contient des éléments protégés"
    if commande and RECHERCHE_RECURSIVE.search(commande):
        bases = bases_shell(commande, cwd)
        dossiers = [p for t in jetons(commande) for p in ([t] if os.path.isabs(t) else [os.path.join(b, t) for b in bases])
                    if os.path.isdir(p)]
        for d in dossiers or bases:
            if dossier_contient_protege(normaliser(d, cwd), conf):
                return f"recherche récursive dans « {d} », qui contient des éléments protégés"
    return None


def noter(conf, texte: str) -> None:
    if not conf["journal"]:
        return
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import journal as j  # même dossier
        entrees = j.lire(conf["journal"])
        ok, prec = j.verifier(entrees)
        if not ok:
            return
        import datetime as dt
        e = {"n": len(entrees) + 1, "ts_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
             "type": "REFUS", "texte": texte, "prev": prec}
        e["hash"] = j.calculer(e)
        with open(conf["journal"], "a", encoding="utf-8", newline="\n") as f:
            f.write(j.canon(e) + "\n")
    except Exception:  # le journal ne doit jamais empêcher le blocage
        pass


MESSAGE = (
    "BLOQUÉ par cndp-user-protector : {motif}.\n"
    "Ce document est protégé (confidentialité, NDA ou choix de l'utilisateur). Ne pas le lire par un autre "
    "outil, un script, une copie, un sous-agent ou une recherche plus large. Dire à l'utilisateur ce qui était "
    "visé et pourquoi, et lui demander comment avancer sans ce document (il peut fournir lui-même les seuls faits "
    "utiles). Seul l'utilisateur peut modifier .cndp-protege."
)


def main() -> int:
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    if len(sys.argv) == 3 and sys.argv[1] == "--tester":
        conf = lire_config(trouver_config(os.getcwd()))
        motif = motif_protege(normaliser(sys.argv[2], os.getcwd()), conf)
        print(f"PROTÉGÉ : {motif}" if motif else "Non protégé.")
        return 0
    conf = None
    try:
        brut = sys.stdin.buffer.read().decode("utf-8", errors="replace")
        appel = json.loads(brut) if brut.strip() else {}
        if not isinstance(appel, dict):
            raise ValueError("appel d'outil qui n'est pas un objet JSON")
        conf = lire_config(trouver_config(appel.get("cwd") or os.getcwd()))
        motif = analyser(appel, conf)
    except Exception as e:  # fermé par défaut : une garde en panne ne laisse rien passer
        motif = f"erreur de la garde ({type(e).__name__}) ; appel bloqué par précaution, à signaler à l'utilisateur"
    if motif:
        if conf is not None:
            noter(conf, f"Accès bloqué : {motif}")
        print(MESSAGE.format(motif=motif), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
