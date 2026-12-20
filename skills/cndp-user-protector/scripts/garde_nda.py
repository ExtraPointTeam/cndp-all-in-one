#!/usr/bin/env python3
"""Garde des documents protégés (cndp-user-protector).

Crochet « PreToolUse » pour un agent de codage qui en accepte (Claude Code et
compatibles) : il reçoit l'appel d'outil en JSON sur l'entrée standard et le
bloque (code de sortie 2, motif sur la sortie d'erreur) quand il vise un
fichier protégé.

Est protégé :
  1. tout chemin couvert par un motif d'un fichier `.cndp-protege`. Tous ceux du
     dossier de travail, de ses parents, des parents du fichier visé et celui de
     la variable CNDP_PROTEGE s'additionnent : un fichier plus profond ne peut
     qu'ajouter des protections, jamais en retirer ;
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
  @strict                            bloquer aussi les commandes shell, les sous-agents
                                     et tout outil inconnu (seuls les outils de fichiers passent)

Sont aussi gardés contre l'écriture : `.cndp-protege`, le journal désigné par
@journal, les réglages `.claude/settings*.json` et les scripts de la garde.
En cas d'erreur interne, d'appel vide ou mal formé, l'appel est bloqué.

Limite : ce crochet reconnaît des chemins et des noms. Ce n'est pas une
frontière de confidentialité : pour un document qui ne doit jamais être lu, le
sortir du poste ou du dossier accessible à l'agent (bac à sable, droits du système).

Test manuel :  python garde_nda.py --tester "<chemin>"
(code 0 = non protégé, 1 = protégé ; ne prouve pas que le crochet est branché)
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
    r"(?<![a-z])ndas?(?![a-z])|confidentiel|confidential(?!it[ey])|"
    r"(?:accord|engagement|clause|convention|contrat)[-_ .]*(?:de[-_ .]*)?confidentialite|"
    r"confidentiality[-_ .]*agreement|non[-_ .]?divulgation|non[-_ .]?disclosure|"
    r"proprietary|(?<![a-z])secrets?(?![a-z])|سري",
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
OUTILS_STRICTS = {"Read", "Edit", "Write", "MultiEdit", "NotebookEdit", "Grep", "Glob", "LS",
                  "TodoWrite", "AskUserQuestion", "Skill"}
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


def configurations(cwd: str, cibles=()) -> list[str]:
    """Tous les .cndp-protege applicables, du plus haut au plus profond."""
    trouves = []
    env = os.environ.get("CNDP_PROTEGE")
    if env and os.path.isfile(env):
        trouves.append(os.path.abspath(env))
    for depart in (cwd, *cibles):
        d, niveau = os.path.abspath(depart), []
        while True:
            p = os.path.join(d, ".cndp-protege")
            if os.path.isfile(p):
                niveau.append(p)
            parent = os.path.dirname(d)
            if parent == d:
                break
            d = parent
        trouves += reversed(niveau)
    return list(dict.fromkeys(trouves))


def lire_config(chemins: list[str]):
    """Union restrictive : une protection ne s'annule pas depuis un autre fichier."""
    conf = {"motifs": [], "prefixes": [], "journal": None, "marqueurs": True, "recursif": False,
            "strict": False, "fichiers": set()}
    sans_marqueurs, recursifs = [], []
    for chemin in chemins:
        base = os.path.dirname(os.path.abspath(chemin))
        with open(chemin, "rb") as fb:
            octets = fb.read()
        try:
            texte = octets.decode("utf-8-sig")
        except UnicodeDecodeError:  # fichier écrit en ANSI (Set-Content de PowerShell 5.1)
            texte = octets.decode("cp1252", errors="replace")
        conf["fichiers"].add(normaliser(chemin, base))
        sans_marqueurs.append(False)
        recursifs.append(False)
        for ligne in texte.splitlines():
            ligne = ligne.strip()
            if not ligne or ligne.startswith("#"):
                continue
            if ligne.startswith("@journal "):
                conf["journal"] = conf["journal"] or os.path.join(base, ligne[len("@journal "):].strip())
                continue
            if ligne == "@sans-marqueurs":
                sans_marqueurs[-1] = True
                continue
            if ligne == "@recherche-recursive-autorisee":
                recursifs[-1] = True
                continue
            if ligne == "@strict":
                conf["strict"] = True
                continue
            motif = ligne.replace("\\", "/")
            if motif.endswith("/"):
                motif += "**"
            absolu = motif if (os.path.isabs(motif) or re.match(r"^[a-zA-Z]:/", motif)) \
                else f"{base.replace(chr(92), '/')}/{motif}"
            absolu = absolu.lower()
            conf["motifs"].append((ligne, glob_vers_regex(absolu)))
            conf["prefixes"].append(re.split(r"[*?\[]", absolu, maxsplit=1)[0].rstrip("/"))
    if chemins:
        conf["marqueurs"] = not all(sans_marqueurs)
        conf["recursif"] = all(recursifs)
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


class Incomplet(Exception):
    """Le contrôle ne peut pas être mené à son terme : on bloque."""


def dossier_contient_protege(dossier: str, cwd: str, conf) -> bool:
    d = normaliser(dossier, cwd).rstrip("/")
    for p in conf["prefixes"]:
        if p == d or p.startswith(d + "/") or d.startswith(p + "/"):
            return True
    # Le parcours utilise le chemin réel : la clé de comparaison est en minuscules.
    reel = os.path.expanduser(dossier.strip().strip("\"'"))
    reel = reel if os.path.isabs(reel) else os.path.join(cwd, reel)
    if not conf["marqueurs"] or not os.path.isdir(reel):
        return False
    vus = 0

    def echec(erreur):
        raise Incomplet("dossier illisible pendant le contrôle") from erreur

    for _, sous, fichiers in os.walk(reel, onerror=echec):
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
                        raise Incomplet("motif qui désigne trop de fichiers pour être contrôlé")
        else:
            for b in bases:
                p = t if os.path.isabs(t) else os.path.join(b, t)
                if os.path.exists(p):
                    sortie.append(p)
    return sortie


def fichier_de_garde(chemin_norm: str, conf) -> bool:
    if chemin_norm.rsplit("/", 1)[-1] == ".cndp-protege" or REGLAGES.search(chemin_norm):
        return True
    scripts = normaliser(os.path.dirname(os.path.abspath(__file__)), "/")
    if chemin_norm.startswith(scripts + "/"):
        return True
    return chemin_norm in conf["fichiers"] | {normaliser(conf["journal"], "/") if conf["journal"] else None}


def analyser(appel: dict, conf) -> str | None:
    outil = appel["tool_name"]
    entree = appel["tool_input"]
    cwd = appel.get("cwd") or os.getcwd()
    if conf["strict"] and outil not in OUTILS_STRICTS:
        return f"{outil} : mode strict, seuls les outils de fichiers sont admis"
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
            r'(?:init|ajouter|empreinte|verifier|sceau|afficher)\b[^|;&<>`$(){}@\r\n]*', commande)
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
    # Un fichier visé hors du dossier de travail peut avoir ses propres protections.
    cibles = [os.path.dirname(c if os.path.isabs(c) else os.path.join(cwd, c))
              for c in candidats[:200] if "\0" not in c]
    conf.update(lire_config(configurations(cwd, cibles)))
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
        if dossier_contient_protege(cible, cwd, conf):
            return f"{outil} : recherche dans le contenu de « {cible} », qui contient des éléments protégés"
    if commande and RECHERCHE_RECURSIVE.search(commande):
        bases = bases_shell(commande, cwd)
        dossiers = [p for t in jetons(commande) for p in ([t] if os.path.isabs(t) else [os.path.join(b, t) for b in bases])
                    if os.path.isdir(p)]
        for d in dossiers or bases:
            if dossier_contient_protege(d, cwd, conf):
                return f"recherche récursive dans « {d} », qui contient des éléments protégés"
    return None


def noter(conf, texte: str) -> str:
    """Note le refus ; renvoie "" ou la raison pour laquelle rien n'a été noté."""
    if not conf["journal"]:
        return ""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import journal as j  # même dossier
        for maison in (os.path.expanduser("~"), os.path.expanduser("~").replace(chr(92), "/")):
            texte = texte.replace(maison, "~")  # pas d'arborescence personnelle au journal
        j.ajouter(conf["journal"], "REFUS", texte[:500], controler_donnees=False)
        return ""
    except Exception as e:  # le journal ne doit jamais empêcher le blocage
        return type(e).__name__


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
        cible = os.path.abspath(sys.argv[2])
        conf = lire_config(configurations(os.getcwd(), [os.path.dirname(cible)]))
        motif = motif_protege(normaliser(sys.argv[2], os.getcwd()), conf)
        print(f"PROTÉGÉ : {motif}" if motif else "Non protégé.")
        print("Ce test ne prouve pas que le crochet est branché : le vérifier avec un fichier fictif protégé, "
              "en demandant à l'agent de le lire.")
        return 1 if motif else 0
    conf = None
    try:
        brut = sys.stdin.buffer.read().decode("utf-8")
        appel = json.loads(brut)
        if not (isinstance(appel, dict) and isinstance(appel.get("tool_name"), str) and appel["tool_name"]
                and isinstance(appel.get("tool_input"), dict)):
            raise ValueError("appel d'outil incomplet")
        cwd = appel.get("cwd")
        if cwd is not None and not (isinstance(cwd, str) and os.path.isdir(cwd)):
            raise ValueError("dossier de travail invalide")
        conf = lire_config(configurations(cwd or os.getcwd()))
        motif = analyser(appel, conf)
    except Incomplet as e:
        motif = f"contrôle incomplet ({e}) ; appel bloqué par précaution"
    except Exception as e:  # fermé par défaut : une garde en panne ne laisse rien passer
        motif = f"erreur de la garde ({type(e).__name__}) ; appel bloqué par précaution, à signaler à l'utilisateur"
    if motif:
        echec = noter(conf, f"Accès bloqué : {motif}") if conf is not None else ""
        print(MESSAGE.format(motif=motif), file=sys.stderr)
        if echec:
            print(f"ATTENTION : ce refus n'a PAS été noté au journal ({echec}). Le dire à l'utilisateur.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
