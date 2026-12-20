#!/usr/bin/env python3
"""Garde du périmètre déclaré à la CNDP (loi marocaine n° 09-08).

Deux commandes :

  verifier  contrôle que cndp-perimetre.json respecte le format commun
            (references/perimetre-cndp.md).
  scanner   cherche dans le code les traceurs, les appels réseau et les
            catégories de données personnelles qui sortent du périmètre.

Le script ne lit que des fichiers texte, n'envoie rien sur le réseau et
n'affiche jamais le contenu d'une ligne au-delà de 120 caractères.

Codes de sortie : 0 = rien hors périmètre ; 1 = au moins un ECART (ou un
périmètre invalide) ; 2 = erreur d'utilisation.
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import subprocess
import sys

STATUTS_TRAITEMENT = {"a_deposer", "depose", "complement_demande", "recepisse",
                      "autorise", "refuse", "retire"}
STATUTS_ACTIFS = {"recepisse", "autorise"}
STATUTS_TRANSFERT_ACTIFS = {"autorise"}
ROLES = {"sous-traitant", "destinataire", "autre"}

CATEGORIES = {
    "identite", "contact_email", "contact_telephone", "adresse_postale",
    "date_naissance", "cnie", "passeport", "photo", "video_surveillance", "voix",
    "geolocalisation", "donnees_connexion", "cookies_traceurs", "paiement",
    "vie_professionnelle", "contenu_messages", "sante", "genetique", "biometrie",
    "origine_ethnique", "opinions_politiques", "convictions_religieuses",
    "appartenance_syndicale", "infractions",
}
# Catégories qui demandent une autorisation (ou sont interdites) : hors
# périmètre, c'est un ECART, jamais un simple point à vérifier.
SENSIBLES = {"cnie", "sante", "genetique", "biometrie", "origine_ethnique",
             "opinions_politiques", "convictions_religieuses",
             "appartenance_syndicale", "infractions"}

# Traceurs et services tiers courants : (nom, motif dans le code, hôtes).
TRACEURS = [
    ("Google Analytics / Tag Manager", r"gtag\(|googletagmanager|google-analytics|\bga4\b|(?-i:\bG-(?=[A-Z0-9]*\d)[A-Z0-9]{8,12}\b)",
     ["*.googletagmanager.com", "*.google-analytics.com", "*.analytics.google.com"]),
    ("Meta Pixel", r"\bfbq\(|connect\.facebook\.net|facebook\.com/tr", ["connect.facebook.net", "*.facebook.com"]),
    ("Hotjar", r"hotjar", ["*.hotjar.com", "*.hotjar.io"]),
    ("Microsoft Clarity", r"clarity\.ms|\bclarity\(", ["*.clarity.ms"]),
    ("Mixpanel", r"mixpanel", ["*.mixpanel.com"]),
    ("Segment", r"segment\.(?:com|io)|analytics\.js", ["*.segment.com", "*.segment.io"]),
    ("Amplitude", r"amplitude", ["*.amplitude.com"]),
    ("PostHog", r"posthog", ["*.posthog.com"]),
    ("Sentry", r"sentry", ["*.sentry.io"]),
    ("Datadog RUM", r"datadoghq|@datadog/browser", ["*.datadoghq.com", "*.datadoghq.eu"]),
    ("New Relic", r"newrelic|nr-data\.net", ["*.newrelic.com", "*.nr-data.net"]),
    ("FullStory", r"fullstory", ["*.fullstory.com"]),
    ("LogRocket", r"logrocket", ["*.logrocket.com", "*.lr-ingest.io"]),
    ("Smartlook", r"smartlook", ["*.smartlook.com"]),
    ("Intercom", r"intercom", ["*.intercom.io", "*.intercomcdn.com"]),
    ("Crisp", r"crisp\.chat", ["*.crisp.chat"]),
    ("Tawk.to", r"tawk\.to", ["*.tawk.to"]),
    ("TikTok Pixel", r"analytics\.tiktok\.com|\bttq\.", ["*.tiktok.com"]),
    ("LinkedIn Insight", r"snap\.licdn\.com|_linkedin_partner_id", ["*.licdn.com", "*.linkedin.com"]),
    ("Plausible", r"plausible\.io", ["plausible.io"]),
    ("Matomo", r"matomo|piwik", []),
    ("Firebase Analytics", r"firebase/analytics|getAnalytics\(|firebase-analytics", ["firebase.googleapis.com", "firebaseinstallations.googleapis.com",
                                                                                 "app-measurement.com", "*.firebaseio.com"]),
    ("OneSignal", r"onesignal", ["*.onesignal.com"]),
    ("Google reCAPTCHA", r"recaptcha", ["www.google.com", "www.gstatic.com", "www.recaptcha.net"]),
    ("Google Fonts", r"fonts\.googleapis\.com|fonts\.gstatic\.com", ["fonts.googleapis.com", "fonts.gstatic.com"]),
]

# Indices de catégories de données dans le code (noms de champs, API).
INDICES = [
    ("date_naissance", r"birth_?date|date_?(?:de_?)?naissance|date_?of_?birth|\bdob\b|birthday"),
    ("cnie", r"\bcnie\b|\bcin\b|national_?id|carte_?nationale|id_?card_?number"),
    ("passeport", r"passport|passeport|titre_?de_?sejour"),
    ("contact_telephone", r"phone|telephone|t[ée]l[ée]phone|mobile_?number|\bmsisdn\b"),
    ("adresse_postale", r"street|postal_?code|zip_?code|adresse_?postale|address_?line"),
    ("geolocalisation", r"navigator\.geolocation|getCurrentPosition|latitude|longitude|geoloc"),
    ("photo", r"avatar|selfie|profile_?photo|photo_?(?:url|profil)"),
    ("video_surveillance", r"cctv|camera_?feed|videosurveillance|vid[ée]o_?surveillance"),
    ("voix", r"MediaRecorder|getUserMedia\(\s*\{\s*audio|voice_?record|enregistrement_?vocal"),
    ("paiement", r"card_?number|\bcvv\b|\biban\b|\brib\b|stripe|paypal|cmi_?payment"),
    ("sante", r"m[ée]dical|\bdiagnosis\b|diagnostic_?m[ée]dical|\ballerg(?:y|ie|ies|ique)\b|blood_?type|groupe_?sanguin|handicap|disability|health_?(?:record|data|status|condition)|patholog|maladie"),
    ("genetique", r"genetic|g[ée]n[ée]tique|\bdna\b|\badn\b|genome"),
    ("biometrie", r"biometric|biom[ée]tri|finger_?print_?(?:scan|image|template|reader|data)|empreinte_?digitale|face_?(?:id|recognition|template)|reconnaissance_?faciale"),
    ("origine_ethnique", r"ethnic|ethni(?:e|que|city)|\bracial|raciale|origine_?(?:raciale|ethnique)"),
    ("opinions_politiques", r"political|politique_?(?:opinion|parti)|opinion_?politique"),
    ("convictions_religieuses", r"religion|religious|religieu|confession"),
    ("appartenance_syndicale", r"trade_?union|syndica[lt](?!ion)"),
    ("infractions", r"criminal_?record|casier_?judiciaire|conviction_?record|\binfractions?\b|ant[ée]c[ée]dents_?judiciaires"),
]

EXTENSIONS = {
    ".js", ".mjs", ".cjs", ".jsx", ".ts", ".tsx", ".vue", ".svelte", ".astro",
    ".html", ".htm", ".php", ".py", ".rb", ".go", ".java", ".kt", ".kts", ".cs",
    ".cshtml", ".razor", ".swift", ".dart", ".m", ".json", ".yml", ".yaml",
    ".toml", ".xml", ".config", ".sql", ".prisma", ".graphql", ".gql", ".tf",
    ".env.example", ".properties", ".gradle", ".plist", ".md", ".txt", ".ini",
}
DOSSIERS_IGNORES = {".git", "node_modules", "dist", "build", "bin", "obj", "vendor",
                    ".next", ".nuxt", "coverage", "venv", ".venv", "target",
                    "__pycache__", ".idea", ".vs", "Pods", ".gradle"}
FICHIERS_IGNORES = {"cndp-perimetre.json", "PERIMETRE-DECLARE-CNDP.md", "CNDP-JOURNAL-CODE.md",
                    "package-lock.json", "yarn.lock", "pnpm-lock.yaml"}
TAILLE_MAX = 1_000_000

HOTES_NEUTRES = ["localhost", "127.0.0.1", "0.0.0.0", "example.com", "example.org",
                 "example.net", "*.example.com", "www.w3.org", "w3.org",
                 "schemas.microsoft.com", "schemas.openxmlformats.org",
                 "json-schema.org", "purl.org", "xmlns.com", "schema.org",
                 "*.schema.org", "tools.ietf.org", "www.ietf.org"]

RE_URL = re.compile(r"https?://([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})")


def lire_perimetre(chemin: str) -> dict:
    with open(chemin, encoding="utf-8") as f:
        return json.load(f)


FORMULAIRES_DECLARATION = {"F211", "F214"}
FORMULAIRES_AUTORISATION = {"F112", "F113"}


def verifier_perimetre(p: dict, avertissements: list[str] | None = None) -> list[str]:
    erreurs: list[str] = []
    avertissements = avertissements if avertissements is not None else []
    if not isinstance(p, dict):
        return ["le périmètre n'est pas un objet JSON"]
    for champ in ("version", "responsable", "verifie_le", "traitements"):
        if champ not in p:
            erreurs.append(f"champ manquant : {champ}")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(p.get("verifie_le", ""))):
        erreurs.append("verifie_le doit être une date AAAA-MM-JJ")
    ids = set()
    for i, t in enumerate(p.get("traitements") or []):
        nom = t.get("id") or f"traitement n° {i + 1}"
        if t.get("id") in ids:
            erreurs.append(f"{nom} : identifiant en double")
        ids.add(t.get("id"))
        for champ in ("id", "nom", "formulaire", "statut", "finalites", "categories"):
            if champ not in t:
                erreurs.append(f"{nom} : champ manquant {champ}")
        if t.get("statut") not in STATUTS_TRAITEMENT:
            erreurs.append(f"{nom} : statut inconnu {t.get('statut')!r}")
        for c in t.get("categories") or []:
            if c not in CATEGORIES:
                erreurs.append(f"{nom} : catégorie inconnue {c!r}")
        formulaire, statut = t.get("formulaire"), t.get("statut")
        if statut in STATUTS_ACTIFS and not str(t.get("reference") or "").strip():
            erreurs.append(f"{nom} : statut {statut} sans la référence du récépissé ou de l'autorisation")
        if formulaire in FORMULAIRES_DECLARATION and statut == "autorise":
            erreurs.append(f"{nom} : une déclaration ({formulaire}) reçoit un récépissé, pas une autorisation")
        if formulaire in FORMULAIRES_AUTORISATION and statut == "recepisse":
            erreurs.append(f"{nom} : une demande d'autorisation ({formulaire}) n'est active qu'au statut autorise")
        if "cnie" in (t.get("categories") or []) and formulaire not in FORMULAIRES_AUTORISATION:
            erreurs.append(f"{nom} : numéro de CNIE déclaré sans autorisation (F112 ou F113 attendu)")
        for c in sorted(set(t.get("categories") or []) & (SENSIBLES - {"cnie", "infractions"})):
            if formulaire in FORMULAIRES_AUTORISATION:
                continue
            if c == "sante":
                avertissements.append(f"{nom} : santé sous {formulaire} : seulement dans le cas de l'art. 22 "
                                      "(médecine préventive, diagnostic, soins par un praticien tenu au secret)")
            else:
                erreurs.append(f"{nom} : catégorie sensible {c} hors autorisation (F112 ou F113 attendu, art. 12 et 21)")
        if "infractions" in (t.get("categories") or []):
            erreurs.append(f"{nom} : données d'infractions (loi 09-08, art. 49 et 57) : à justifier par un texte")
        noms_dest = set()
        for d in t.get("destinataires") or []:
            noms_dest.add(d.get("nom"))
            if d.get("role") not in ROLES:
                erreurs.append(f"{nom} : rôle inconnu pour {d.get('nom')!r}")
            if not re.fullmatch(r"[A-Z]{2}", str(d.get("pays", ""))):
                erreurs.append(f"{nom} : pays ISO à deux lettres attendu pour {d.get('nom')!r}")
            if d.get("pays") not in (None, "MA") and d.get("role") != "autre":
                if not any(x.get("destinataire") == d.get("nom") for x in t.get("transferts") or []):
                    erreurs.append(f"{nom} : {d.get('nom')!r} hors du Maroc sans transfert (F118) décrit")
        for x in t.get("transferts") or []:
            if x.get("destinataire") not in noms_dest:
                erreurs.append(f"{nom} : transfert vers {x.get('destinataire')!r} absent des destinataires")
            if x.get("statut") not in STATUTS_TRAITEMENT:
                erreurs.append(f"{nom} : statut de transfert inconnu {x.get('statut')!r}")
            if x.get("statut") == "recepisse":
                erreurs.append(f"{nom} : un transfert (F118) est autorisé, il ne reçoit pas de récépissé")
            if x.get("statut") in STATUTS_ACTIFS and not str(x.get("reference") or "").strip():
                erreurs.append(f"{nom} : transfert vers {x.get('destinataire')!r} autorisé sans référence")
    texte = json.dumps(p, ensure_ascii=False)
    if re.search(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", texte):
        erreurs.append("le périmètre contient une adresse électronique : aucune donnée personnelle n'y a sa place")
    return erreurs


def hote_correspond(hote: str, motifs) -> bool:
    hote = hote.lower().rstrip(".")
    for m in motifs:
        m = m.lower()
        if m.startswith("*."):
            if hote == m[2:] or hote.endswith(m[1:]):
                return True
        elif fnmatch.fnmatch(hote, m):
            return True
    return False


def couvert(hotes_traceur, hotes_declares) -> bool:
    """Vrai si un hôte déclaré couvre un hôte du traceur.

    Le sens compte : « *.facebook.com » déclaré couvre le traceur Meta, mais
    « www.facebook.com » déclaré (bouton de partage) ne couvre pas « *.facebook.com ».
    """
    for t in hotes_traceur:
        t_large = t.startswith("*.")
        base_t = t[2:] if t_large else t
        for d in hotes_declares:
            if d.startswith("*."):
                base_d = d[2:]
                if base_t == base_d or base_t.endswith("." + base_d):
                    return True
            elif not t_large and (d == t or fnmatch.fnmatch(t, d)):
                return True
    return False


def index_perimetre(p: dict):
    """Renvoie (hôtes actifs, hôtes en attente, catégories actives, catégories en attente)."""
    hotes_actifs, hotes_attente = [], []
    cat_actives, cat_attente = set(), set()
    for t in p.get("traitements") or []:
        statut = t.get("statut")
        if statut in ("refuse", "retire"):
            continue
        actif = statut in STATUTS_ACTIFS
        (cat_actives if actif else cat_attente).update(t.get("categories") or [])
        transferts = {x.get("destinataire"): x.get("statut") for x in t.get("transferts") or []}
        for d in t.get("destinataires") or []:
            ok = actif
            if d.get("pays") not in (None, "MA") and d.get("role") != "autre":
                ok = ok and transferts.get(d.get("nom")) in STATUTS_TRANSFERT_ACTIFS
            (hotes_actifs if ok else hotes_attente).extend(d.get("hotes") or [])
    return hotes_actifs, hotes_attente, cat_actives, cat_attente - cat_actives


def lister_fichiers(racine: str, indexes: bool):
    if indexes:
        haut = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=racine, capture_output=True)
        r = subprocess.run(["git", "-c", "core.quotePath=false", "diff", "--cached", "--name-only", "-z",
                            "--diff-filter=ACMR"], cwd=racine, capture_output=True)
        if haut.returncode != 0 or r.returncode != 0:
            print("Erreur : impossible de lire les fichiers indexés (git).", file=sys.stderr)
            sys.exit(2)
        depot = haut.stdout.decode("utf-8", "replace").strip()
        base = os.path.normcase(os.path.abspath(racine))
        for brut in r.stdout.split(b"\0"):
            if not brut:
                continue
            chemin = os.path.abspath(os.path.join(depot, brut.decode("utf-8", "replace")))
            if os.path.normcase(chemin).startswith(base + os.sep) or os.path.normcase(chemin) == base:
                yield chemin
        return
    for dossier, sous, fichiers in os.walk(racine):
        sous[:] = [s for s in sous if s not in DOSSIERS_IGNORES]
        for f in fichiers:
            yield os.path.join(dossier, f)


def a_scanner(chemin: str) -> bool:
    nom = os.path.basename(chemin)
    if nom in FICHIERS_IGNORES or nom.endswith(".min.js") or nom.endswith(".map"):
        return False
    if nom.startswith(".env") and nom != ".env.example":
        return False  # jamais lire un fichier de secrets
    bas = nom.lower()
    if not any(bas.endswith(e) for e in EXTENSIONS):
        return False
    try:
        return os.path.getsize(chemin) <= TAILLE_MAX
    except OSError:
        return False


TEXTE_LIBRE = (".md", ".txt")
RE_MASQUE = [(re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"), "<courriel>"),
             (re.compile(r"(?<![\w-])\+?\d[\d .-]{7,}\d(?![\w-])"), "<numéro>")]


def extrait(ligne: str) -> str:
    ligne = ligne.strip()
    for rx, jeton in RE_MASQUE:  # une ligne de jeu de test peut contenir une vraie donnée
        ligne = rx.sub(jeton, ligne)
    return ligne if len(ligne) <= 120 else ligne[:117] + "..."


def scanner(p: dict, racine: str, indexes: bool):
    hotes_actifs, hotes_attente, cat_actives, cat_attente = index_perimetre(p)
    ignores = list(p.get("hotes_ignores") or []) + HOTES_NEUTRES
    constats = []  # (niveau, fichier, ligne, objet, détail)
    hotes_vus: dict[str, tuple[str, int, int]] = {}
    cats_vues: dict[str, tuple[str, int, int, str]] = {}
    traceurs_vus: dict[str, tuple[str, int, int, str]] = {}
    re_traceurs = [(n, re.compile(m, re.I), h) for n, m, h in TRACEURS]
    re_indices = [(c, re.compile(m, re.I)) for c, m in INDICES]
    for chemin in lister_fichiers(racine, indexes):
        rel = os.path.relpath(chemin, racine).replace(os.sep, "/")
        if indexes and not os.path.isfile(chemin):
            constats.append(("A_VERIFIER", rel, 0, "fichier indexé introuvable", "non contrôlé : vérifier à la main"))
            continue
        if not os.path.isfile(chemin) or not a_scanner(chemin):
            continue
        try:
            with open(chemin, encoding="utf-8", errors="replace") as f:
                lignes = f.readlines()
        except OSError:
            constats.append(("A_VERIFIER", rel, 0, "fichier illisible", "non contrôlé : vérifier à la main"))
            continue
        texte_libre = chemin.lower().endswith(TEXTE_LIBRE)  # documentation : jamais un écart à elle seule
        for n, ligne in enumerate(lignes, 1):
            for nom, motif, hotes in re_traceurs:
                if not motif.search(ligne):
                    continue
                if hotes:
                    if couvert(hotes, hotes_actifs):
                        continue
                    niveau = "PORTE" if couvert(hotes, hotes_attente) else ("A_VERIFIER" if texte_libre else "ECART")
                else:  # outil auto-hébergé : couvert par la catégorie des traceurs
                    if "cookies_traceurs" in cat_actives:
                        continue
                    niveau = "PORTE" if "cookies_traceurs" in cat_attente else ("A_VERIFIER" if texte_libre else "ECART")
                cle = f"{niveau}:{nom}"
                if cle in traceurs_vus:
                    f0, l0, c0, e0 = traceurs_vus[cle]
                    traceurs_vus[cle] = (f0, l0, c0 + 1, e0)
                else:
                    traceurs_vus[cle] = (rel, n, 1, extrait(ligne))
            for m in RE_URL.finditer(ligne):
                hote = m.group(1).lower()
                if hote_correspond(hote, ignores) or hote_correspond(hote, hotes_actifs):
                    continue
                niveau = "PORTE" if hote_correspond(hote, hotes_attente) else "A_VERIFIER"
                cle = f"{niveau}:{hote}"
                if cle in hotes_vus:
                    f0, l0, c0 = hotes_vus[cle]
                    hotes_vus[cle] = (f0, l0, c0 + 1)
                else:
                    hotes_vus[cle] = (rel, n, 1)
            for cat, motif in re_indices:
                if cat in cat_actives:
                    continue
                if motif.search(ligne):
                    if cat in cat_attente:
                        niveau = "PORTE"
                    elif cat in SENSIBLES and not texte_libre:
                        niveau = "ECART"
                    else:
                        niveau = "A_VERIFIER"
                    cle = f"{niveau}:{cat}"
                    if cle in cats_vues:
                        f0, l0, c0, e0 = cats_vues[cle]
                        cats_vues[cle] = (f0, l0, c0 + 1, e0)
                    else:
                        cats_vues[cle] = (rel, n, 1, extrait(ligne))
    for cle, (f0, l0, c0, e0) in traceurs_vus.items():
        niveau, nom = cle.split(":", 1)
        constats.append((niveau, f0, l0, f"traceur {nom}", f"{c0} occurrence(s), première : {e0}"))
    for cle, (f0, l0, c0) in hotes_vus.items():
        niveau, hote = cle.split(":", 1)
        constats.append((niveau, f0, l0, f"hôte {hote}", f"{c0} occurrence(s), première ici"))
    for cle, (f0, l0, c0, e0) in cats_vues.items():
        niveau, cat = cle.split(":", 1)
        constats.append((niveau, f0, l0, f"catégorie {cat}", f"{c0} occurrence(s), première : {e0}"))
    ordre = {"ECART": 0, "PORTE": 1, "A_VERIFIER": 2}
    constats.sort(key=lambda c: (ordre[c[0]], c[1], c[2]))
    return constats


ACTIONS = {
    "ECART": "hors du périmètre déclaré : s'arrêter, le signaler, adapter la fonction ou préparer une modification de la déclaration (loi 09-08, art. 15)",
    "PORTE": "déclaré mais pas encore accordé : coder derrière une porte fermée, ouverture par l'opérateur après le récépissé ou l'autorisation",
    "A_VERIFIER": "à confirmer : donnée personnelle ou destinataire non déclarés ? Un hôte neutre n'entre dans hotes_ignores que sur l'accord de l'utilisateur, noté au journal",
}


def main() -> int:
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sous = ap.add_subparsers(dest="commande", required=True)
    v = sous.add_parser("verifier", help="contrôler cndp-perimetre.json")
    v.add_argument("--perimetre", required=True)
    s = sous.add_parser("scanner", help="chercher dans le code ce qui sort du périmètre")
    s.add_argument("--perimetre", required=True)
    s.add_argument("--racine", default=".")
    s.add_argument("--git-indexe", action="store_true", help="seulement les fichiers indexés (crochet pre-commit)")
    s.add_argument("--json", action="store_true", help="sortie JSON")
    a = ap.parse_args()

    try:
        p = lire_perimetre(a.perimetre)
    except FileNotFoundError:
        print(f"Erreur : périmètre introuvable : {a.perimetre}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as e:
        print(f"PÉRIMÈTRE INVALIDE : JSON illisible ({e})")
        return 1

    avertissements: list[str] = []
    erreurs = verifier_perimetre(p, avertissements)
    for x in avertissements:
        print(f"  ATTENTION : {x}")
    if a.commande == "verifier":
        if erreurs:
            print("PÉRIMÈTRE INVALIDE")
            for e in erreurs:
                print(f"  - {e}")
            return 1
        print(f"Périmètre valide : {len(p['traitements'])} traitement(s), vérifié le {p['verifie_le']}.")
        return 0

    if erreurs:
        print("PÉRIMÈTRE INVALIDE : corriger avant de scanner")
        for e in erreurs:
            print(f"  - {e}")
        return 1
    if not os.path.isdir(a.racine):
        print(f"Erreur : dossier introuvable : {a.racine}", file=sys.stderr)
        return 2
    constats = scanner(p, a.racine, a.git_indexe)
    if a.json:
        print(json.dumps([dict(zip(("niveau", "fichier", "ligne", "objet", "detail"), c)) for c in constats],
                         ensure_ascii=False, indent=2))
    else:
        compte = {k: sum(1 for c in constats if c[0] == k) for k in ACTIONS}
        print(f"Garde CNDP : {compte['ECART']} écart(s), {compte['PORTE']} porte(s) à fermer, "
              f"{compte['A_VERIFIER']} point(s) à vérifier (périmètre du {p['verifie_le']}).")
        for niveau in ACTIONS:
            lignes = [c for c in constats if c[0] == niveau]
            if not lignes:
                continue
            print(f"\n{niveau} — {ACTIONS[niveau]}")
            for _, f, n, objet, detail in lignes:
                print(f"  {f}:{n}  {objet}  |  {detail}")
    return 1 if any(c[0] == "ECART" for c in constats) else 0


if __name__ == "__main__":
    sys.exit(main())
