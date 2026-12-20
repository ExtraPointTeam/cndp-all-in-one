#!/usr/bin/env python3
"""Garde du périmètre déclaré à la CNDP (loi marocaine n° 09-08).

Deux commandes :

  verifier  contrôle que cndp-perimetre.json respecte le format commun
            (references/perimetre-cndp.md).
  scanner   cherche dans le code les traceurs, les appels réseau et les
            catégories de données personnelles qui sortent du périmètre.

Le script ne lit que des fichiers texte situés sous la racine, n'envoie rien sur
le réseau et n'affiche jamais le contenu d'une ligne (sauf --montrer-extraits,
pour une lecture par l'utilisateur sur son poste). C'est un détecteur d'indices :
un résultat propre ne prouve pas la conformité.

Codes de sortie : 0 = aucun écart ; 1 = au moins un ECART (ou un périmètre
invalide) ; 2 = contrôle impossible ; 3 = avec --strict, aucun écart mais des
portes ou des points à vérifier restent ouverts.
"""
from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
import json
import os
import re
import subprocess
import sys

STATUTS_TRAITEMENT = {"a_deposer", "depose", "complement_demande", "recepisse",
                      "autorise", "dispense", "refuse", "retire"}
STATUTS_ACTIFS = {"recepisse", "autorise", "dispense"}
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
# Données sensibles au sens de la loi 09-08, art. 1, 3°.
DONNEES_SENSIBLES = {"sante", "genetique", "origine_ethnique", "opinions_politiques",
                     "convictions_religieuses", "appartenance_syndicale"}
# Autres régimes d'autorisation : CNIE (art. 12, 1°, e), infractions (art. 12, 1°, d et 49),
# biométrie (délibérations de la CNDP). Hors périmètre, chacune est un ECART.
SENSIBLES = DONNEES_SENSIBLES | {"cnie", "biometrie", "infractions"}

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
    ("HubSpot", r"hs-scripts\.com|hubspot", ["*.hs-scripts.com", "*.hsforms.com", "*.hubspot.com", "*.hs-analytics.net"]),
    ("Cloudflare Web Analytics", r"cloudflareinsights", ["*.cloudflareinsights.com"]),
    ("Google Maps", r"maps\.googleapis\.com|google\.com/maps", ["maps.googleapis.com", "maps.gstatic.com", "www.google.com"]),
    ("YouTube (intégration)", r"youtube(?:-nocookie)?\.com/(?:embed|iframe_api)", ["www.youtube.com", "www.youtube-nocookie.com", "*.ytimg.com"]),
    ("X (Twitter) Pixel", r"static\.ads-twitter\.com|\btwq\(", ["*.ads-twitter.com", "*.twitter.com", "*.x.com"]),
    ("Pinterest Tag", r"pintrk\(|s\.pinimg\.com/ct", ["*.pinimg.com", "*.pinterest.com"]),
    ("Snap Pixel", r"sc-static\.net|\bsnaptr\(", ["*.sc-static.net", "*.snapchat.com"]),
    ("Zendesk", r"zdassets\.com|zendesk", ["*.zdassets.com", "*.zendesk.com"]),
    ("Mailchimp", r"mailchimp|chimpstatic", ["*.mailchimp.com", "*.chimpstatic.com", "*.list-manage.com"]),
    ("Brevo (Sendinblue)", r"sendinblue|sibautomation|brevo", ["*.sendinblue.com", "*.brevo.com", "*.sibautomation.com"]),
    ("Vercel Analytics", r"@vercel/analytics|_vercel/insights", ["vitals.vercel-insights.com"]),
]

# Indices de catégories de données dans le code (noms de champs, API).
INDICES = [
    ("date_naissance", r"birth_?date|date_?(?:de_?)?naissance|date_?of_?birth|\bdob\b|birthday"),
    ("cnie", r"\bcnie\b|\bcin\b|national_?id|carte_?nationale|id_?card_?number"),
    ("passeport", r"passport|passeport|titre_?de_?sejour"),
    ("contact_email", r"\be_?mail\b|e_?mail_?address|courriel|adresse_?[ée]lectronique"),
    ("identite", r"first_?name|last_?name|full_?name|\bsurname\b|pr[ée]nom|nom_?(?:complet|de_?famille)"),
    ("donnees_connexion", r"ip_?address|adresse_?ip\b|remote_?addr|x-forwarded-for|user_?agent"),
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
    ("convictions_religieuses", r"religion|religious|religieu|confession|philosoph(?:ical|ique)_?(?:belief|conviction)"),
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

RE_URL = re.compile(r"(?:https?|wss?)://((?:\d{1,3}\.){3}\d{1,3}|[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})")


class Invalide(Exception):
    pass


def lire_json(octets: bytes):
    try:
        return json.loads(octets.decode("utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        raise Invalide(f"JSON ou encodage illisible ({e})") from e


def lire_perimetre(chemin: str, indexes: bool = False) -> dict:
    """Périmètre du disque, ou avec --git-indexe la version indexée quand il est suivi."""
    if indexes:
        dossier = os.path.dirname(os.path.abspath(chemin))
        r = subprocess.run(["git", "show", ":./" + os.path.basename(chemin)], cwd=dossier, capture_output=True)
        if r.returncode == 0:
            return lire_json(r.stdout)
    with open(chemin, "rb") as f:
        return lire_json(f.read())


FORMULAIRES_DECLARATION = {"F211", "F214"}
FORMULAIRES_AUTORISATION = {"F112", "F113"}


def texte_non_vide(v) -> bool:
    return isinstance(v, str) and bool(v.strip())


def liste_de_textes(v, vide_permis=False) -> bool:
    return isinstance(v, list) and (vide_permis or bool(v)) and all(texte_non_vide(x) for x in v)


def date_valide(v) -> bool:
    if not (isinstance(v, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", v)):
        return False
    try:
        return dt.date.fromisoformat(v) <= dt.date.today() + dt.timedelta(days=1)
    except ValueError:
        return False


def cite_article(base: str, numero: str) -> bool:
    """Vrai si le fondement écrit cite l'article « numero » (et non, par exemple, 120 pour 12)."""
    return re.search(rf"(?<!\d){numero}(?!\d)", base) is not None


def fondement(t: dict) -> str:
    """Fondement écrit d'une dérogation ou d'une dispense, ou chaîne vide."""
    d = t.get("derogation")
    if isinstance(d, dict) and texte_non_vide(d.get("fondement")) and texte_non_vide(d.get("justification")):
        return d["fondement"].lower()
    return ""


def verifier_categories(nom: str, t: dict, erreurs: list, avertissements: list) -> None:
    categories = set(t["categories"])
    for c in sorted(categories - CATEGORIES):
        erreurs.append(f"{nom} : catégorie inconnue {c!r}")
    if t.get("formulaire") in FORMULAIRES_AUTORISATION or t.get("statut") in ("refuse", "retire"):
        return
    base = fondement(t)
    for c in sorted(categories & SENSIBLES):
        if c == "cnie":
            erreurs.append(f"{nom} : numéro de CNIE sans autorisation (F112 ou F113 attendu, art. 12, 1°, e)")
        elif c == "infractions":
            if not cite_article(base, "49"):
                erreurs.append(f"{nom} : infractions : réservées aux organismes de l'art. 49 ; "
                               "à justifier par « derogation » (fondement et justification)")
        elif c == "sante" and cite_article(base, "22"):
            avertissements.append(f"{nom} : santé sous déclaration (art. 22) : conditions non vérifiables par l'outil")
        elif c in DONNEES_SENSIBLES - {"sante", "genetique"} and cite_article(base, "12"):
            avertissements.append(f"{nom} : {c} : dispense d'association (art. 12, 1°, a) non vérifiable par l'outil")
        else:
            erreurs.append(f"{nom} : {c} hors autorisation (F112 ou F113 attendu, art. 12 et 21), "
                           "ou « derogation » écrite (art. 22 pour la santé)")


def verifier_perimetre(p: dict, avertissements: list[str] | None = None) -> list[str]:
    erreurs: list[str] = []
    avertissements = avertissements if avertissements is not None else []
    if not isinstance(p, dict):
        return ["le périmètre n'est pas un objet JSON"]
    for champ in ("version", "responsable", "verifie_le", "traitements"):
        if champ not in p:
            erreurs.append(f"champ manquant : {champ}")
    if p.get("version") != 1:
        erreurs.append("version : 1 attendu")
    if not texte_non_vide(p.get("responsable")):
        erreurs.append("responsable : texte non vide attendu")
    if not date_valide(p.get("verifie_le")):
        erreurs.append("verifie_le doit être une date AAAA-MM-JJ réelle et non future")
    if not liste_de_textes(p.get("hotes_ignores", []), vide_permis=True):
        erreurs.append("hotes_ignores : liste de textes attendue")
    else:
        for h in p.get("hotes_ignores", []):
            if "*" in h:
                avertissements.append(f"hotes_ignores : {h} exempte tous les sous-domaines ; préférer des hôtes précis")
    traitements = p.get("traitements")
    if not isinstance(traitements, list):
        return erreurs + ["traitements : liste attendue"]
    if not traitements:
        avertissements.append("aucun traitement au périmètre : toute donnée personnelle en sort")
    ids = set()
    for i, t in enumerate(traitements, 1):
        if not isinstance(t, dict):
            erreurs.append(f"traitement n° {i} : objet attendu")
            continue
        nom = t["id"] if texte_non_vide(t.get("id")) else f"traitement n° {i}"
        for champ in ("id", "nom"):
            if not texte_non_vide(t.get(champ)):
                erreurs.append(f"{nom} : champ manquant ou vide {champ}")
        if nom in ids:
            erreurs.append(f"{nom} : identifiant en double")
        ids.add(nom)
        for champ in ("finalites", "categories"):
            if not liste_de_textes(t.get(champ)):
                erreurs.append(f"{nom} : {champ} : liste non vide de textes attendue")
                t = {**t, champ: []}
        if not liste_de_textes(t.get("chemins", []), vide_permis=True):
            erreurs.append(f"{nom} : chemins : liste de textes attendue")
        formulaire, statut = t.get("formulaire"), t.get("statut")
        if not isinstance(statut, str) or statut not in STATUTS_TRAITEMENT:
            erreurs.append(f"{nom} : statut inconnu {statut!r}")
            continue
        if statut == "dispense":
            if not fondement(t):
                erreurs.append(f"{nom} : dispense sans « derogation » (fondement et justification)")
        elif formulaire not in FORMULAIRES_DECLARATION | FORMULAIRES_AUTORISATION:
            erreurs.append(f"{nom} : formulaire inconnu {formulaire!r} (F211, F214, F112 ou F113)")
        if statut in ("recepisse", "autorise") and not texte_non_vide(t.get("reference")):
            erreurs.append(f"{nom} : statut {statut} sans la référence du récépissé ou de l'autorisation")
        if formulaire in FORMULAIRES_DECLARATION and statut == "autorise":
            erreurs.append(f"{nom} : une déclaration ({formulaire}) reçoit un récépissé, pas une autorisation")
        if formulaire in FORMULAIRES_AUTORISATION and statut == "recepisse":
            erreurs.append(f"{nom} : une demande d'autorisation ({formulaire}) n'est active qu'au statut autorise")
        verifier_categories(nom, t, erreurs, avertissements)
        destinataires, transferts = t.get("destinataires", []), t.get("transferts", [])
        for champ, v in (("destinataires", destinataires), ("transferts", transferts)):
            if not (isinstance(v, list) and all(isinstance(x, dict) for x in v)):
                erreurs.append(f"{nom} : {champ} : liste d'objets attendue")
        destinataires = [d for d in destinataires if isinstance(d, dict)] if isinstance(destinataires, list) else []
        transferts = [x for x in transferts if isinstance(x, dict)] if isinstance(transferts, list) else []
        couples = set()
        for d in destinataires:
            qui, pays, role = d.get("nom"), d.get("pays"), d.get("role")
            if not texte_non_vide(qui):
                erreurs.append(f"{nom} : destinataire sans nom")
                continue
            if role not in ROLES:
                erreurs.append(f"{nom} : rôle inconnu pour {qui!r}")
            if not (isinstance(pays, str) and re.fullmatch(r"[A-Z]{2}", pays)):
                erreurs.append(f"{nom} : pays ISO à deux lettres attendu pour {qui!r}")
                continue
            couples.add((qui, pays))
            if not liste_de_textes(d.get("hotes", []), vide_permis=True):
                erreurs.append(f"{nom} : hotes de {qui!r} : liste de textes attendue")
            if role == "autre":
                if d.get("hotes"):
                    erreurs.append(f"{nom} : {qui!r} a des hôtes appelés par le code, il reçoit donc des données : "
                                   "le déclarer sous-traitant ou destinataire")
                if not texte_non_vide(d.get("justification")):
                    erreurs.append(f"{nom} : {qui!r} (rôle autre) sans « justification » qu'il ne reçoit aucune donnée")
            elif pays != "MA" and not any(x.get("destinataire") == qui and x.get("pays") == pays for x in transferts):
                erreurs.append(f"{nom} : {qui!r} ({pays}) hors du Maroc sans transfert (F118) pour ce pays")
        for x in transferts:
            qui, pays, etat = x.get("destinataire"), x.get("pays"), x.get("statut")
            if (qui, pays) not in couples:
                erreurs.append(f"{nom} : transfert vers {qui!r} ({pays!r}) absent des destinataires")
            if x.get("formulaire") != "F118":
                erreurs.append(f"{nom} : transfert vers {qui!r} : formulaire F118 attendu")
            if not isinstance(etat, str) or etat not in STATUTS_TRAITEMENT - {"dispense"}:
                erreurs.append(f"{nom} : statut de transfert inconnu {etat!r}")
            if etat == "recepisse":
                erreurs.append(f"{nom} : un transfert (F118) est autorisé, il ne reçoit pas de récépissé")
            if etat == "autorise" and not texte_non_vide(x.get("reference")):
                erreurs.append(f"{nom} : transfert vers {qui!r} autorisé sans référence")
    texte = json.dumps(p, ensure_ascii=False)
    if re.search(r"[\w.+-]{1,64}@[\w-]{1,63}(?:\.[\w-]{1,63}){1,10}", texte):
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


def hotes_non_couverts(hotes_traceur, hotes_declares) -> list:
    """Hôtes connus du traceur qu'aucun hôte déclaré ne couvre."""
    return [t for t in hotes_traceur if not couvert([t], hotes_declares)]


def motif_chemin(rel: str, motifs) -> bool:
    return any(fnmatch.fnmatch(rel, m) or rel.startswith(m.rstrip("/") + "/") for m in motifs)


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
        transferts = {(x.get("destinataire"), x.get("pays")): x.get("statut") for x in t.get("transferts") or []}
        for d in t.get("destinataires") or []:
            ok = actif
            if d.get("pays") != "MA" and d.get("role") != "autre":
                ok = ok and transferts.get((d.get("nom"), d.get("pays"))) in STATUTS_TRANSFERT_ACTIFS
            (hotes_actifs if ok else hotes_attente).extend(d.get("hotes") or [])
    return hotes_actifs, hotes_attente, cat_actives, cat_attente - cat_actives


def git(racine: str, *args: str) -> bytes:
    r = subprocess.run(["git", "-c", "core.quotePath=false", *args], cwd=racine, capture_output=True)
    if r.returncode != 0:
        raise Invalide("impossible de lire les fichiers indexés (git)")
    return r.stdout


def lister_fichiers(racine: str, indexes: bool):
    """Donne (chemin relatif, lecture, raison d'exclusion) sans jamais suivre un lien hors de la racine."""
    if indexes:
        champs = git(racine, "diff", "--cached", "--raw", "--no-abbrev", "-z", "--no-renames",
                     "--diff-filter=ACMT", "--relative").split(b"\0")
        for entete, nom in zip(champs[0::2], champs[1::2]):
            _, mode, _, blob, _ = entete.decode("ascii").split()
            rel = nom.decode("utf-8", "replace")
            if mode in ("120000", "160000"):
                yield rel, None, "lien symbolique ou sous-module"
                continue
            # Contenu indexé (ce qui sera commité), pas le fichier du disque.
            yield rel, lambda blob=blob: git(racine, "cat-file", "blob", blob), ""
        return
    reelle = os.path.realpath(racine)
    for dossier, sous, fichiers in os.walk(racine):
        sous[:] = [s for s in sous if s not in DOSSIERS_IGNORES]
        for s in list(sous):
            chemin = os.path.join(dossier, s)
            if os.path.normcase(os.path.realpath(chemin)) != os.path.normcase(os.path.join(os.path.realpath(dossier), s)):
                sous.remove(s)
                yield os.path.relpath(chemin, racine).replace(os.sep, "/"), None, "lien de dossier"
        for f in fichiers:
            chemin = os.path.join(dossier, f)
            rel = os.path.relpath(chemin, racine).replace(os.sep, "/")
            dedans = os.path.normcase(os.path.realpath(chemin)).startswith(os.path.normcase(reelle) + os.sep)
            if os.path.islink(chemin) or not dedans:
                yield rel, None, "lien symbolique"
                continue

            def lire(chemin=chemin):
                with open(chemin, "rb") as f:
                    return f.read(TAILLE_MAX + 1)

            yield rel, lire, ""


def motifs_proteges(racine: str) -> list[str]:
    """Motifs de .cndp-protege de la racine : ces fichiers ne sont jamais ouverts."""
    try:
        with open(os.path.join(racine, ".cndp-protege"), encoding="utf-8-sig", errors="replace") as f:
            lignes = [x.strip().replace("\\", "/") for x in f]
    except OSError:
        return []
    return [x + "*" if x.endswith("/") else x for x in lignes if x and not x.startswith(("#", "@"))]


def raison_ignoree(rel: str, proteges) -> str:
    nom = rel.rsplit("/", 1)[-1]
    if nom in FICHIERS_IGNORES or nom.endswith((".min.js", ".map")):
        return "fichier généré ou du périmètre"
    if nom.startswith(".env") and nom != ".env.example":
        return "fichier de secrets"  # jamais lu
    if motif_chemin(rel, proteges):
        return "protégé par .cndp-protege"
    if not any(nom.lower().endswith(e) for e in EXTENSIONS):
        return "format non analysé"
    return ""


TEXTE_LIBRE = (".md", ".txt")
RE_MASQUE = [(re.compile(r"[\w.+-]{1,64}@[\w-]{1,63}(?:\.[\w-]{1,63}){1,10}"), "<courriel>"),
             (re.compile(r"(?<![\w-])\+?\d[\d .-]{7,}\d(?![\w-])"), "<numéro>")]


def extrait(ligne: str) -> str:
    ligne = ligne.strip()
    for rx, jeton in RE_MASQUE:  # une ligne de jeu de test peut contenir une vraie donnée
        ligne = rx.sub(jeton, ligne)
    return ligne if len(ligne) <= 120 else ligne[:117] + "..."


def scanner(p: dict, racine: str, indexes: bool, montrer: bool = False):
    """Renvoie (constats, couverture)."""
    ignores = list(p.get("hotes_ignores") or []) + HOTES_NEUTRES
    traitements = p.get("traitements") or []
    global_ = index_perimetre(p)
    # Permissions propres à chaque traitement actif : hors « chemins », leur réunion est ambiguë.
    par_traitement = [index_perimetre({"traitements": [t]}) for t in traitements
                      if t.get("statut") in STATUTS_ACTIFS]
    communes = set.intersection(*(x[2] for x in par_traitement)) if par_traitement else set()

    def rattacher(objet, rel, n):
        noter("A_VERIFIER", f"{objet} : déclaré pour certains traitements seulement "
              "(rattacher le fichier par « chemins »)", rel, n, "")
    vus: dict[tuple, list] = {}  # (niveau, objet) -> [fichier, ligne, nombre, extrait]
    couverture = {"lus": 0, "ignores": {}}
    constats = []
    proteges = motifs_proteges(racine)
    re_traceurs = [(n, re.compile(m, re.I), h) for n, m, h in TRACEURS]
    re_indices = [(c, re.compile(m, re.I)) for c, m in INDICES]

    def ignorer(rel, raison, signaler):
        couverture["ignores"][raison] = couverture["ignores"].get(raison, 0) + 1
        if signaler:
            constats.append(("A_VERIFIER", rel, 0, "fichier non analysé", f"{raison} : vérifier à la main"))

    def noter(niveau, objet, rel, n, ligne):
        v = vus.get((niveau, objet))
        if v:
            v[2] += 1
        else:
            vus[(niveau, objet)] = [rel, n, 1, extrait(ligne) if montrer else ""]

    for rel, lire, raison in lister_fichiers(racine, indexes):
        if raison:
            ignorer(rel, raison, True)
            continue
        raison = raison_ignoree(rel, proteges)
        if raison:
            ignorer(rel, raison, raison == "protégé par .cndp-protege")
            continue
        try:
            octets = lire()
        except OSError:
            ignorer(rel, "fichier illisible", True)
            continue
        if len(octets) > TAILLE_MAX:
            ignorer(rel, "fichier de plus de 1 Mo", True)
            continue
        couverture["lus"] += 1
        # Un traitement qui cite des « chemins » borne ce qui est permis dans ces fichiers.
        propres = [t for t in traitements if motif_chemin(rel, t.get("chemins") or [])]
        hotes_actifs, hotes_attente, cat_actives, cat_attente = \
            index_perimetre({"traitements": propres}) if propres else global_
        texte_libre = rel.lower().endswith(TEXTE_LIBRE)  # documentation : jamais un écart à elle seule
        ambigu = not propres and not texte_libre and len(par_traitement) > 1
        for n, ligne in enumerate(octets.decode("utf-8", "replace").splitlines(), 1):
            for nom, motif, hotes in re_traceurs:
                if not motif.search(ligne):
                    continue
                if hotes:
                    if couvert(hotes, hotes_actifs):
                        manquants = hotes_non_couverts(hotes, hotes_actifs)
                        if manquants:
                            noter("A_VERIFIER", f"traceur {nom} : hôtes non déclarés {', '.join(manquants)}",
                                  rel, n, "")
                        continue
                    niveau = "PORTE" if couvert(hotes, hotes_attente) else ("A_VERIFIER" if texte_libre else "ECART")
                elif "cookies_traceurs" in cat_actives:
                    niveau = "A_VERIFIER"  # outil auto-hébergé : sa destination réelle reste à vérifier
                else:
                    niveau = "PORTE" if "cookies_traceurs" in cat_attente else ("A_VERIFIER" if texte_libre else "ECART")
                noter(niveau, f"traceur {nom}", rel, n, ligne)
            for m in RE_URL.finditer(ligne):
                hote = m.group(1).lower()
                if hote_correspond(hote, ignores):
                    continue
                if hote_correspond(hote, hotes_actifs):
                    if ambigu and not all(hote_correspond(hote, x[0]) for x in par_traitement):
                        rattacher(f"hôte {hote}", rel, n)
                    continue
                noter("PORTE" if hote_correspond(hote, hotes_attente) else "A_VERIFIER", f"hôte {hote}", rel, n, "")
            for cat, motif in re_indices:
                if not motif.search(ligne):
                    continue
                if cat in cat_actives:
                    if ambigu and cat not in communes:
                        rattacher(f"catégorie {cat}", rel, n)
                    continue
                if cat in cat_attente:
                    niveau = "PORTE"
                elif cat in SENSIBLES and not texte_libre:
                    niveau = "ECART"
                else:
                    niveau = "A_VERIFIER"
                noter(niveau, f"catégorie {cat}", rel, n, ligne)
    for (niveau, objet), (f, n, nombre, ex) in vus.items():
        detail = f"{nombre} occurrence(s), première ici" + (f" : {ex}" if ex else "")
        constats.append((niveau, f, n, objet, detail))
    ordre = {"ECART": 0, "PORTE": 1, "A_VERIFIER": 2}
    constats.sort(key=lambda c: (ordre[c[0]], c[1], c[2]))
    return constats, couverture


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
    s.add_argument("--strict", action="store_true", help="code 3 tant qu'il reste une porte ou un point à vérifier")
    s.add_argument("--montrer-extraits", action="store_true",
                   help="affiche la ligne trouvée ; pour l'utilisateur sur son poste, jamais dans le contexte d'un agent")
    a = ap.parse_args()

    try:
        indexes = a.commande == "scanner" and a.git_indexe
        p = lire_perimetre(a.perimetre, indexes)
        avertissements: list[str] = []
        erreurs = verifier_perimetre(p, avertissements)
        for x in avertissements:
            print(f"  ATTENTION : {x}", file=sys.stderr)
        if erreurs:
            print("PÉRIMÈTRE INVALIDE" + ("" if a.commande == "verifier" else " : corriger avant de scanner"))
            for e in erreurs:
                print(f"  - {e}")
            return 1
        if a.commande == "verifier":
            print(f"Périmètre bien formé : {len(p['traitements'])} traitement(s), vérifié le {p['verifie_le']}. "
                  "Les références de récépissé ne sont pas vérifiables par l'outil.")
            return 0
        if not os.path.isdir(a.racine):
            print(f"Erreur : dossier introuvable : {a.racine}", file=sys.stderr)
            return 2
        constats, couverture = scanner(p, a.racine, a.git_indexe, a.montrer_extraits)
    except FileNotFoundError:
        print(f"Erreur : périmètre introuvable : {a.perimetre}", file=sys.stderr)
        return 2
    except (Invalide, OSError) as e:
        print(f"PÉRIMÈTRE INVALIDE ou contrôle impossible : {e}")
        return 1 if "JSON" in str(e) else 2

    compte = {k: sum(1 for c in constats if c[0] == k) for k in ACTIONS}
    ignores = ", ".join(f"{r} : {n}" for r, n in sorted(couverture["ignores"].items())) or "aucun"
    code = 1 if compte["ECART"] else 3 if a.strict and constats else 0
    if a.json:
        print(json.dumps({"code": code, "avertissements": avertissements, "couverture": couverture,
                          "constats": [dict(zip(("niveau", "fichier", "ligne", "objet", "detail"), c))
                                       for c in constats]}, ensure_ascii=False, indent=2))
        return code
    print(f"Garde CNDP : {compte['ECART']} écart(s), {compte['PORTE']} porte(s) à fermer, "
          f"{compte['A_VERIFIER']} point(s) à vérifier (périmètre du {p['verifie_le']}).")
    print(f"Couverture : {couverture['lus']} fichier(s) analysé(s) ; non analysés : {ignores}.")
    for niveau in ACTIONS:
        lignes = [c for c in constats if c[0] == niveau]
        if not lignes:
            continue
        print(f"\n{niveau} — {ACTIONS[niveau]}")
        for _, f, n, objet, detail in lignes:
            print(f"  {f}:{n}  {objet}  |  {detail}")
    return code


if __name__ == "__main__":
    sys.exit(main())
