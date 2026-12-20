#!/usr/bin/env python3
"""Inspecte et retire les métadonnées des fichiers joints à un dossier.

Commandes :
  inspecter <fichier> [<fichier>...]
      Affiche les métadonnées trouvées : auteur, société, logiciel, temps
      total d'édition, révision, dates de création et de modification, XMP,
      EXIF, commentaires, modifications suivies, manifeste de provenance.
  nettoyer --entree <fichier> --sortie <copie> [--auteur "Raison sociale"]
      Inspecte l'original, puis écrit une copie neuve sans ces métadonnées et la
      contrôle. Rien n'est écrit si l'original porte un point bloquant, et un
      fichier existant n'est jamais écrasé.

Formats : .docx .xlsx .pptx (et variantes à macros), .pdf, .jpg/.jpeg, .png.

Ce que le script ne fait jamais :
  - inventer ou antidater une date, un temps d'édition, un auteur ou un
    logiciel : il retire, il ne fabrique pas. --auteur ne fait qu'inscrire
    la raison sociale de l'entreprise comme auteur et dernier modificateur ;
  - modifier les dates du fichier sur le disque ;
  - modifier un fichier signé ou portant un manifeste de provenance (C2PA) :
    il refuse, car toute réécriture casserait la signature ou le lien ;
  - retirer les données personnalisées (customXml), parfois liées à des champs :
    il les signale.

Les dates internes des archives Office sont mises à la valeur neutre
1980-01-01 00:00 : le format ZIP n'admet pas de date vide, et cette valeur
est son zéro (celui des outils de construction reproductible). Ce n'est pas
une date présentée comme vraie, et elle ne remplace pas les dates de création
et de modification du document, qui sont retirées.

L'inspection affiche le nom des champs trouvés, jamais leur valeur : un nom
d'auteur est une donnée de personne.

Codes de sortie : 0 = rien à signaler ; 1 = point bloquant (commentaires,
modifications suivies, signature, provenance, PDF protégé…) ; 2 = impossible ;
3 = copie écrite, mais des éléments restent à revoir à la main.
"""
from __future__ import annotations

import argparse
import os
import re
import struct
import sys
import tempfile
import zipfile
import zlib

OOXML = {".docx", ".docm", ".dotx", ".xlsx", ".xlsm", ".pptx", ".pptm"}
DATE_NEUTRE = (1980, 1, 1, 0, 0, 0)
CORE_VIDE = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
             '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
             'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
             'xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
             '{contenu}</cp:coreProperties>')
RE_COMMENTAIRES = re.compile(r"(?:^|/)(?:comments\d*|commentsExtended|commentsIds|commentsExtensible|threadedComments\w*)\.xml$|"
                             r"^ppt/comments/|^xl/threadedComments/")
RE_PERSONNES = re.compile(r"(?:^|/)(?:people|commentAuthors|authors)\.xml$|^xl/persons/")
RE_MEDIA = re.compile(r"^(?:word|xl|ppt)/media/[^/]+\.(?:jpe?g|png)$", re.I)
RE_ATTR_PERSONNE = re.compile(r'(\b[\w:]*(?:author|userId|name|initials|displayName|providerId))="[^"]*"')
APP_A_RETIRER = ["TotalTime", "Application", "AppVersion", "Company", "Manager", "Template",
                 "HyperlinkBase", "DocSecurity"]


TAILLE_MAX = 100_000_000
ZIP_MAX = 500_000_000
ENTREES_MAX = 5000
PAGES_MAX = 2000
RE_REVISIONS = re.compile(r"<(?:\w+:)?(?:ins|del|moveFrom|moveTo|cellIns|cellDel|cellMerge|numberingChange|"
                          r"(?:r|p|tbl|tblPrEx|tr|tc|sect|tblGrid)\w*Change)\b")
C2PA = "manifeste de provenance C2PA"


def lire_octets(chemin: str) -> bytes:
    if os.path.getsize(chemin) > TAILLE_MAX:
        raise ValueError(f"fichier de plus de {TAILLE_MAX // 1_000_000} Mo")
    with open(chemin, "rb") as f:
        return f.read()


def verifier_archive(z: zipfile.ZipFile) -> None:
    infos = z.infolist()
    if len(infos) > ENTREES_MAX or sum(i.file_size for i in infos) > ZIP_MAX:
        raise ValueError("archive trop volumineuse une fois décompressée")
    if any(i.file_size > 10_000_000 and i.file_size > 200 * max(i.compress_size, 1) for i in infos):
        raise ValueError("taux de compression anormal")


def echapper(t: str) -> str:
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def balises(xml: str) -> dict[str, str]:
    return {m.group(1): re.sub(r"<[^>]+>", "", m.group(2)).strip()
            for m in re.finditer(r"<(?:\w+:)?(\w+)\b[^>]*>([^<]*(?:<(?!/)[^<]*)*)</(?:\w+:)?\1>", xml)}


# --- Office -----------------------------------------------------------------

def inspecter_ooxml(chemin: str):
    trouve, bloquants = [], []
    if os.path.getsize(chemin) > TAILLE_MAX:
        raise ValueError("fichier trop volumineux")
    with zipfile.ZipFile(chemin) as z:
        verifier_archive(z)
        noms = set(z.namelist())
        if any(n.startswith("_xmlsignatures/") for n in noms):
            bloquants.append("document signé : toute réécriture invaliderait la signature")
        for partie in ("docProps/core.xml", "docProps/app.xml"):
            if partie in noms:
                for k, v in balises(z.read(partie).decode("utf-8", "replace")).items():
                    if v and k not in ("Properties", "coreProperties", "Pages", "Words", "Characters", "Lines",
                                       "Paragraphs", "Slides", "Notes", "CharactersWithSpaces", "ScaleCrop",
                                       "LinksUpToDate", "SharedDoc", "HyperlinksChanged", "TitlesOfParts",
                                       "HeadingPairs", "vector", "lpstr", "i4", "variant"):
                        trouve.append(f"{partie} : {k} présent ({len(v)} caractères)")
        if "docProps/custom.xml" in noms:
            trouve.append("docProps/custom.xml : propriétés personnalisées")
        dates = sorted({i.date_time for i in z.infolist()})
        if dates and dates != [DATE_NEUTRE]:
            trouve.append("dates internes de l'archive présentes")
        rsid = suivies = False
        for nom in sorted(noms):
            if RE_COMMENTAIRES.search(nom):
                bloquants.append(f"commentaires : {nom}")
            elif RE_PERSONNES.search(nom):
                xml = z.read(nom).decode("utf-8", "replace")
                if re.search(r'(?:author|userId|name|initials|displayName|providerId)="[^"]+"', xml):
                    trouve.append(f"noms d'auteurs de commentaires ou de révisions : {nom}")
            elif nom.startswith("customXml/"):
                trouve.append(f"données personnalisées (SharePoint, formulaires), conservées : {nom}")
            elif RE_MEDIA.search(nom):
                try:
                    for x in inspecter_image_octets(z.read(nom), nom):
                        if x.startswith(C2PA):
                            bloquants.append(f"image intégrée {nom} : {x}")
                        else:
                            trouve.append(f"image intégrée {nom} : {x}")
                except ValueError:
                    trouve.append(f"image intégrée {nom} : illisible, à vérifier à la main")
            elif nom.startswith("word/") and nom.endswith(".xml"):
                xml = z.read(nom).decode("utf-8", "replace")
                suivies = suivies or RE_REVISIONS.search(xml) is not None
                rsid = rsid or re.search(r"\w{1,64}:rsid\w{0,64}=[\"']", xml) is not None
        if suivies:
            bloquants.append("modifications suivies non acceptées (corps, en-têtes, pieds de page ou notes)")
        if rsid:
            trouve.append("identifiants de sessions d'édition (rsid)")
        if "xl/workbook.xml" in noms and b"absPath" in z.read("xl/workbook.xml"):
            trouve.append("xl/workbook.xml : chemin du dossier d'origine (absPath)")
        if "word/_rels/settings.xml.rels" in noms and b"attachedTemplate" in z.read("word/_rels/settings.xml.rels"):
            trouve.append("modèle attaché (chemin du fichier modèle)")
        if "xl/revisions/revisionHeaders.xml" in noms:
            bloquants.append("historique de révisions partagé (Excel)")
    return trouve, bloquants


def nettoyer_ooxml(entree: str, sortie: str, auteur: str | None) -> None:
    with zipfile.ZipFile(entree) as zin, zipfile.ZipFile(sortie, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            nom = info.filename
            donnees = zin.read(nom)
            if nom == "docProps/custom.xml":
                continue
            if RE_PERSONNES.search(nom):
                donnees = RE_ATTR_PERSONNE.sub(r'\1=""', donnees.decode("utf-8", "replace")).encode("utf-8")
            elif RE_MEDIA.search(nom):
                try:
                    donnees = nettoyer_image_octets(donnees, nom)
                except ValueError:
                    pass  # image illisible : laissée telle quelle, l'inspection de la copie la signale
            elif nom.endswith(".rels"):
                xml = donnees.decode("utf-8", "replace")
                xml = re.sub(r'<Relationship[^>]{0,4000}/attachedTemplate"[^>]{0,4000}/>', "", xml)
                donnees = xml.encode("utf-8")
            if nom == "docProps/core.xml":  # noqa: SIM114
                titre = re.search(r"<dc:title>(.*?)</dc:title>", donnees.decode("utf-8", "replace"), re.S)
                contenu = f"<dc:title>{titre.group(1)}</dc:title>" if titre else ""
                if auteur:
                    contenu += f"<dc:creator>{echapper(auteur)}</dc:creator><cp:lastModifiedBy>{echapper(auteur)}</cp:lastModifiedBy>"
                donnees = CORE_VIDE.format(contenu=contenu).encode("utf-8")
            elif nom == "docProps/app.xml":
                xml = donnees.decode("utf-8", "replace")
                for b in APP_A_RETIRER:
                    xml = re.sub(rf"<{b}>.*?</{b}>|<{b}\s*/>", "", xml, flags=re.S)
                if auteur:
                    xml = xml.replace("</Properties>", f"<Company>{echapper(auteur)}</Company></Properties>")
                donnees = xml.encode("utf-8")
            if nom == "_rels/.rels":
                xml = donnees.decode("utf-8", "replace")
                xml = re.sub(r'<Relationship[^>]{0,4000}Target="/?docProps/custom\.xml"[^>]{0,4000}/>', "", xml)
                donnees = xml.encode("utf-8")
            elif nom == "[Content_Types].xml":
                xml = donnees.decode("utf-8", "replace")
                xml = re.sub(r'<Override[^>]{0,4000}PartName="/docProps/custom\.xml"[^>]{0,4000}/>', "", xml)
                donnees = xml.encode("utf-8")
            elif nom == "xl/workbook.xml":
                xml = donnees.decode("utf-8", "replace")
                xml = re.sub(r"<mc:AlternateContent\b(?:(?!</mc:AlternateContent>).)*?absPath(?:(?!</mc:AlternateContent>).)*</mc:AlternateContent>",
                             "", xml, flags=re.S)
                xml = re.sub(r"<x15ac:absPath\b[^>]*/>", "", xml)
                donnees = xml.encode("utf-8")
            elif nom.startswith("word/") and nom.endswith(".xml"):
                xml = donnees.decode("utf-8", "replace")
                xml = re.sub(r"<w:attachedTemplate\b[^>]*/>", "", xml)
                xml = re.sub(r"""\s{1,50}\w{1,64}:rsid\w{0,64}=(["'])[0-9A-Fa-f]{1,64}\1""", "", xml)
                xml = re.sub(r"<w:rsids>.*?</w:rsids>", "", xml, flags=re.S)
                donnees = xml.encode("utf-8")
            nouvelle = zipfile.ZipInfo(nom, DATE_NEUTRE)
            nouvelle.compress_type = zipfile.ZIP_STORED if nom == "mimetype" else zipfile.ZIP_DEFLATED
            nouvelle.external_attr = info.external_attr
            zout.writestr(nouvelle, donnees)


# --- PDF --------------------------------------------------------------------

def ouvrir_pdf():
    try:
        import pymupdf as fitz  # noqa: F401
        return "pymupdf", fitz
    except ImportError:
        try:
            import fitz  # type: ignore
            return "pymupdf", fitz
        except ImportError:
            pass
    try:
        import pypdf
        return "pypdf", pypdf
    except ImportError:
        return None, None


def inspecter_pdf(chemin: str):
    trouve, bloquants = [], []
    data = lire_octets(chemin)
    if not data.startswith(b"%PDF-"):
        raise ValueError("en-tête PDF absent")
    genre, lib = ouvrir_pdf()
    signe = b"/ByteRange" in data
    if genre == "pymupdf":
        with lib.open(chemin) as doc:
            if doc.needs_pass:
                return [], ["PDF protégé par mot de passe : la CNDP doit pouvoir l'ouvrir"]
            if doc.page_count > PAGES_MAX:
                raise ValueError("PDF de trop de pages")
            for k, v in (doc.metadata or {}).items():
                if v and k not in ("format", "encryption"):
                    trouve.append(f"Info : {k} présent ({len(str(v))} caractères)")
            if doc.get_xml_metadata():
                trouve.append("bloc XMP")
            signe = signe or doc.get_sigflags() > 0
            types = [a.type[1] for page in doc for a in (page.annots() or [])]
            annotations = sum(1 for t in types if t not in ("Link", "Widget"))
            champs = sum(1 for page in doc for _ in (page.widgets() or []))
            joints = doc.embfile_count()
            actifs = any(re.search(r"/(?:JavaScript|JS|Launch)\b", doc.xref_object(x, compressed=True))
                         for x in range(1, doc.xref_length()))
            couches = bool(doc.get_ocgs())
    elif genre == "pypdf":
        r = lib.PdfReader(chemin)
        if r.is_encrypted:
            return [], ["PDF protégé par mot de passe : la CNDP doit pouvoir l'ouvrir"]
        if len(r.pages) > PAGES_MAX:
            raise ValueError("PDF de trop de pages")
        for k, v in (r.metadata or {}).items():
            if v:
                trouve.append(f"Info : {k} présent ({len(str(v))} caractères)")
        racine = r.trailer["/Root"]
        if "/Metadata" in racine:
            trouve.append("bloc XMP")
        types = [a.get_object().get("/Subtype") for page in r.pages for a in (page.get("/Annots") or [])]
        annotations = sum(1 for t in types if t not in ("/Link", "/Widget"))
        champs = types.count("/Widget")
        joints = len(r.attachments)
        actifs = bool(re.search(rb"/(?:JavaScript|JS|Launch)\b", data))
        couches = "/OCProperties" in racine
    else:
        return [], ["aucune bibliothèque PDF (installer pymupdf ou pypdf) : contrôle impossible"]
    if signe:
        bloquants.append("PDF signé ou certifié : toute réécriture invaliderait la signature")
    if b"c2pa" in data.lower():
        bloquants.append(C2PA + " : réécriture refusée")
    if annotations:
        bloquants.append(f"{annotations} annotation(s) ou commentaire(s)")
    if joints:
        bloquants.append(f"{joints} fichier(s) joint(s) dans le PDF")
    if actifs:
        bloquants.append("contenu actif (script ou lancement de programme)")
    if champs:
        trouve.append(f"formulaire à champs ({champs}) : relire les valeurs, champs masqués compris")
    if couches:
        trouve.append("calques (contenu pouvant être masqué)")
    trouve.extend(traces_brutes_pdf(chemin))
    return trouve, bloquants


TRACES_PDF = re.compile(rb"%[ \t]*Written by[^\r\n]*|/Producer\s*\([^)]*\)|/Creator\s*\([^)]*\)|"
                        rb"/CreationDate\s*\([^)]*\)|/ModDate\s*\([^)]*\)|<x:xmpmeta|<\?xpacket")


def traces_brutes_pdf(chemin: str) -> list[str]:
    """Cherche dans les octets non compressés ce que les bibliothèques ne montrent pas."""
    with open(chemin, "rb") as f:
        data = f.read()
    vues = []
    for m in TRACES_PDF.finditer(data):
        brut = m.group(0).decode("latin-1", "replace")
        if re.fullmatch(r"/(?:Producer|Creator|CreationDate|ModDate)\s*\(\s*\)", brut):
            continue  # champ vide
        cle = re.match(r"%[ \t]*Written by|/\w+|<x:xmpmeta|<\?xpacket", brut)
        t = cle.group(0) if cle else brut[:12]  # le nom du champ, jamais sa valeur
        if t not in vues:
            vues.append(t)
    return [f"trace dans le fichier : {t}" for t in vues]


def nettoyer_pdf(entree: str, sortie: str, auteur: str | None) -> None:
    genre, lib = ouvrir_pdf()
    meta = {"author": auteur or "", "creator": "", "producer": "", "title": "", "subject": "",
            "keywords": "", "creationDate": "", "modDate": "", "trapped": ""}
    if genre == "pymupdf":
        with lib.open(entree) as doc:
            meta["title"] = (doc.metadata or {}).get("title") or ""
            doc.set_metadata(meta)
            doc.del_xml_metadata()
            catalogue = doc.pdf_catalog()
            if doc.xref_get_key(catalogue, "Info")[0] != "null":
                doc.xref_set_key(catalogue, "Info", "null")
            # réécriture complète : les anciennes révisions et leurs métadonnées disparaissent
            doc.save(sortie, garbage=4, deflate=True, clean=True, incremental=False)
        effacer_commentaire_entete(sortie)
    elif genre == "pypdf":
        r = lib.PdfReader(entree)
        w = lib.PdfWriter(clone_from=r)
        for cle in ("/Metadata", "/Info"):
            if cle in w._root_object:
                del w._root_object[cle]
        if hasattr(w, "compress_identical_objects"):  # retire les objets orphelins (XMP, anciennes Info)
            import inspect
            params = inspect.signature(w.compress_identical_objects).parameters
            if "remove_unreferenced" in params:  # pypdf 7 et suivants
                w.compress_identical_objects(remove_duplicates=False, remove_unreferenced=True)
            else:
                w.compress_identical_objects(remove_identicals=False, remove_orphans=True)
        titre = (r.metadata or {}).get("/Title")
        info = {"/Producer": ""}
        if titre:
            info["/Title"] = titre
        if auteur:
            info["/Author"] = auteur
        w._info = None
        w.add_metadata(info)
        with open(sortie, "wb") as f:
            w.write(f)
    else:
        raise RuntimeError("aucune bibliothèque PDF : installer pymupdf ou pypdf")


def effacer_commentaire_entete(chemin: str) -> None:
    """Remplace par des espaces la ligne de commentaire « Written by … » de l'en-tête.

    Même longueur : les positions de la table des objets restent justes.
    """
    with open(chemin, "rb") as f:
        data = bytearray(f.read())
    debut = data[:1024]
    m = re.search(rb"%[ \t]*Written by[^\r\n]*", debut)
    if m:
        data[m.start() + 1:m.end()] = b" " * (m.end() - m.start() - 1)
        with open(chemin, "wb") as f:
            f.write(bytes(data))


# --- Images -----------------------------------------------------------------

def fin_image_jpeg(data: bytes, i: int) -> int:
    """Position juste après la fin (EOI) de l'image principale, en partant de son premier SOS."""
    n = len(data)
    while i + 1 < n:
        if data[i] != 0xFF:
            raise ValueError("JPEG invalide")
        m = data[i + 1]
        if m == 0xFF:  # octet de bourrage
            i += 1
            continue
        if m == 0xD9:
            return i + 2
        if 0xD0 <= m <= 0xD7 or m == 0x01:
            i += 2
            continue
        i += 2 + longueur_jpeg(data, i)
        if m == 0xDA:  # données compressées : jusqu'au prochain vrai marqueur
            while i + 1 < n and not (data[i] == 0xFF and data[i + 1] not in (0x00, 0xFF) and not 0xD0 <= data[i + 1] <= 0xD7):
                i += 1
    raise ValueError("JPEG tronqué : fin d'image absente")


def longueur_jpeg(data: bytes, i: int) -> int:
    if i + 4 > len(data):
        raise ValueError("JPEG tronqué")
    longueur = struct.unpack(">H", data[i + 2:i + 4])[0]
    if longueur < 2 or i + 2 + longueur > len(data):
        raise ValueError("JPEG tronqué")
    return longueur


def segments_jpeg(data: bytes):
    """Segments d'en-tête, puis l'image (0xDA, jusqu'à EOI), puis ce qui suit EOI (None)."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("JPEG invalide")
    i, cadre = 2, False
    while i + 1 < len(data):
        if data[i] != 0xFF:
            raise ValueError("JPEG invalide")
        marqueur = data[i + 1]
        if marqueur == 0xDA:
            if not cadre:
                raise ValueError("JPEG sans en-tête d'image")
            fin = fin_image_jpeg(data, i)
            yield marqueur, data[i:fin]
            if fin < len(data) and data[fin:].strip(b"\x00"):
                yield None, data[fin:]
            return
        longueur = longueur_jpeg(data, i)
        cadre = cadre or (0xC0 <= marqueur <= 0xCF and marqueur not in (0xC4, 0xC8, 0xCC))
        yield marqueur, data[i:i + 2 + longueur]
        i += 2 + longueur
    raise ValueError("JPEG sans image")


def orientation_exif(tiff: bytes) -> int:
    """Valeur du champ Orientation (1 = droite) d'un bloc EXIF, ou 1 s'il est absent."""
    try:
        o = {b"II": "<", b"MM": ">"}[tiff[:2]]
        debut = struct.unpack(o + "I", tiff[4:8])[0]
        for k in range(struct.unpack(o + "H", tiff[debut:debut + 2])[0]):
            e = tiff[debut + 2 + 12 * k:debut + 14 + 12 * k]
            if struct.unpack(o + "H", e[:2])[0] == 0x0112:
                v = struct.unpack(o + "H", e[8:10])[0]
                return v if 1 <= v <= 8 else 1
    except (KeyError, struct.error):
        pass
    return 1


def exif_orientation_seule(v: int) -> bytes:
    """Bloc EXIF réduit à l'orientation, pour que la photo ne pivote pas."""
    return b"MM\x00*\x00\x00\x00\x08\x00\x01\x01\x12\x00\x03\x00\x00\x00\x01" + struct.pack(">H", v) + b"\x00" * 6


def inspecter_jpeg_octets(data: bytes) -> list[str]:
    trouve = []
    for m, seg in segments_jpeg(data):
        if m is None:
            trouve.append(f"{len(seg)} octets après la fin de l'image (images secondaires, carte de profondeur "
                          "ou bloc du fabricant, avec souvent leur propre EXIF)")
        elif m == 0xE2 and seg[4:8] == b"MPF\x00":
            trouve.append("index d'images secondaires (MPF)")
        elif m == 0xE1:
            if seg[4:10] != b"Exif\x00\x00":
                trouve.append("XMP (APP1)")
            elif seg[10:] != exif_orientation_seule(orientation_exif(seg[10:])):
                trouve.append("EXIF")
        elif m == 0xED:
            trouve.append("IPTC (APP13)")
        elif m == 0xFE:
            trouve.append("commentaire JPEG")
        elif m == 0xEB and b"jumb" in seg[:64]:
            trouve.append(C2PA)
        elif 0xE3 <= m <= 0xEF and m not in (0xEE,):
            trouve.append(f"segment APP{m - 0xE0}")
    return trouve


def separer(trouve: list[str]):
    return [t for t in trouve if not t.startswith(C2PA)], \
        [t + " : réécriture refusée" for t in trouve if t.startswith(C2PA)]


def inspecter_jpeg(chemin: str):
    return separer(inspecter_jpeg_octets(lire_octets(chemin)))


def nettoyer_jpeg_octets(data: bytes) -> bytes:
    garder = bytearray(b"\xff\xd8")
    segments = list(segments_jpeg(data))
    for m, seg in segments:
        if m == 0xE1 and seg[4:10] == b"Exif\x00\x00" and orientation_exif(seg[10:]) != 1:
            bloc = b"Exif\x00\x00" + exif_orientation_seule(orientation_exif(seg[10:]))
            garder += b"\xff\xe1" + struct.pack(">H", len(bloc) + 2) + bloc
            break
    for m, seg in segments:
        if m is None:
            continue  # ce qui suit la fin de l'image principale
        if m in (0xE1, 0xED, 0xFE) or (0xE3 <= m <= 0xEF and m not in (0xEB, 0xEE)):
            continue  # EXIF, XMP, IPTC, commentaires, APP divers ; APP0, APP2 (ICC), APP11 (C2PA), APP14 gardés
        if m == 0xE2 and seg[4:8] == b"MPF\x00":
            continue  # index des images secondaires retirées
        garder += seg
    return bytes(garder)


def nettoyer_jpeg(entree: str, sortie: str) -> None:
    with open(sortie, "wb") as f:
        f.write(nettoyer_jpeg_octets(lire_octets(entree)))


PNG_SIG = b"\x89PNG\r\n\x1a\n"
PNG_A_RETIRER = {b"tEXt", b"zTXt", b"iTXt", b"eXIf", b"tIME"}


def morceaux_png(data: bytes):
    """Blocs d'un PNG complet : IHDR en tête, CRC justes, IDAT présent, IEND à la fin."""
    if data[:8] != PNG_SIG:
        raise ValueError("PNG invalide")
    i, vus = 8, []
    while i < len(data):
        if i + 12 > len(data):
            raise ValueError("PNG tronqué")
        longueur = struct.unpack(">I", data[i:i + 4])[0]
        genre = data[i + 4:i + 8]
        morceau = data[i:i + 12 + longueur]
        if len(morceau) != 12 + longueur or zlib.crc32(morceau[4:-4]) != struct.unpack(">I", morceau[-4:])[0]:
            raise ValueError("PNG tronqué ou somme de contrôle fausse")
        if not vus and genre != b"IHDR":
            raise ValueError("PNG sans en-tête IHDR")
        vus.append(genre)
        yield genre, morceau
        i += 12 + longueur
        if genre == b"IEND":
            break
    if b"IDAT" not in vus or vus[-1:] != [b"IEND"]:
        raise ValueError("PNG incomplet")
    if data[i:].strip(b"\x00"):
        raise ValueError("données après la fin du PNG")


def inspecter_png_octets(data: bytes) -> list[str]:
    trouve = []
    for genre, morceau in morceaux_png(data):
        if genre == b"eXIf" and morceau[8:-4] == exif_orientation_seule(orientation_exif(morceau[8:-4])):
            continue
        if genre in PNG_A_RETIRER:
            trouve.append(f"bloc {genre.decode()}")
        elif genre == b"caBX":
            trouve.append(C2PA)
    return trouve


def inspecter_png(chemin: str):
    return separer(inspecter_png_octets(lire_octets(chemin)))


def nettoyer_png_octets(data: bytes) -> bytes:
    garder = bytearray(PNG_SIG)
    for genre, morceau in morceaux_png(data):
        if genre == b"eXIf" and orientation_exif(morceau[8:-4]) != 1:
            bloc = genre + exif_orientation_seule(orientation_exif(morceau[8:-4]))
            morceau = struct.pack(">I", len(bloc) - 4) + bloc + struct.pack(">I", zlib.crc32(bloc))
            garder += morceau
        elif genre not in PNG_A_RETIRER:
            garder += morceau
    return bytes(garder)


def nettoyer_png(entree: str, sortie: str) -> None:
    with open(sortie, "wb") as f:
        f.write(nettoyer_png_octets(lire_octets(entree)))


def inspecter_image_octets(data: bytes, nom: str) -> list[str]:
    return inspecter_png_octets(data) if nom.lower().endswith(".png") else inspecter_jpeg_octets(data)


def nettoyer_image_octets(data: bytes, nom: str) -> bytes:
    return nettoyer_png_octets(data) if nom.lower().endswith(".png") else nettoyer_jpeg_octets(data)


# --- Aiguillage -------------------------------------------------------------

def extension(chemin: str) -> str:
    return os.path.splitext(chemin)[1].lower()


def inspecter(chemin: str):
    ext = extension(chemin)
    if ext in OOXML:
        return inspecter_ooxml(chemin)
    if ext == ".pdf":
        return inspecter_pdf(chemin)
    if ext in (".jpg", ".jpeg"):
        return inspecter_jpeg(chemin)
    if ext == ".png":
        return inspecter_png(chemin)
    return [], [f"format {ext or 'sans extension'} non pris en charge : vérifier ses propriétés à la main"]


def controler(chemin: str):
    """(trouvé, bloquants), ou None si le fichier est illisible ou invalide."""
    try:
        return inspecter(chemin)
    except Exception as e:  # le détail d'une erreur peut reprendre le contenu : type seul
        motif = str(e) if type(e) is ValueError else type(e).__name__
        print(f"{chemin} : illisible ou invalide ({motif})")
        return None


def imprimer(chemin: str, trouve, bloquants) -> None:
    print(chemin)
    if not trouve and not bloquants:
        print("  aucune métadonnée signalée")
    for t in trouve:
        print(f"  - {t}")
    for b in bloquants:
        print(f"  ! BLOQUANT : {b}")


def afficher(chemin: str) -> int:
    resultat = controler(chemin)
    if resultat is None:
        return 1
    imprimer(chemin, *resultat)
    return 1 if resultat[1] else 0


def residus(trouve: list[str], ext: str, auteur: str | None) -> list[str]:
    """Ce qui reste dans la copie et que le nettoyage n'annonce pas vouloir garder."""
    admis = [r"Info : title ", r"Info : /Title ", r"docProps/core\.xml : title ", r"formulaire à champs",
             r"noms d'auteurs de commentaires", r"données personnalisées \("]
    if auteur:
        admis += [r"Info : (?:author|/Author) ", r"docProps/core\.xml : (?:creator|lastModifiedBy) ",
                  r"docProps/app\.xml : Company "]
    if ext == ".pdf":
        admis.append(r"Info : /Producer present \(0")
    return [t for t in trouve if not any(re.match(a, t) for a in admis)]


def publier(temporaire: str, sortie: str) -> None:
    """Met la copie en place sans jamais écraser un fichier."""
    if os.name == "nt":
        os.rename(temporaire, sortie)
    else:
        os.link(temporaire, sortie)
        os.remove(temporaire)


def meme_fichier(a: str, b: str) -> bool:
    if os.path.exists(b):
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
    sous = ap.add_subparsers(dest="commande", required=True)
    i = sous.add_parser("inspecter")
    i.add_argument("fichiers", nargs="+")
    n = sous.add_parser("nettoyer")
    n.add_argument("--entree", required=True)
    n.add_argument("--sortie", required=True)
    n.add_argument("--auteur", help="raison sociale à inscrire comme auteur (jamais un nom de personne inventé)")
    a = ap.parse_args()

    if a.commande == "inspecter":
        return max(afficher(f) for f in a.fichiers)

    if not os.path.isfile(a.entree):
        print(f"Erreur : fichier introuvable : {a.entree}", file=sys.stderr)
        return 2
    if meme_fichier(a.entree, a.sortie) or os.path.lexists(a.sortie):
        print("Erreur : la sortie doit être un fichier neuf, jamais l'original ni un fichier existant.", file=sys.stderr)
        return 2
    ext = extension(a.entree)
    if extension(a.sortie) != ext:
        print(f"Erreur : la copie doit garder l'extension {ext}.", file=sys.stderr)
        return 2
    fonctions = {".pdf": lambda e, s: nettoyer_pdf(e, s, a.auteur), ".jpg": nettoyer_jpeg, ".jpeg": nettoyer_jpeg,
                 ".png": nettoyer_png}
    fonction = (lambda e, s: nettoyer_ooxml(e, s, a.auteur)) if ext in OOXML else fonctions.get(ext)
    if fonction is None:
        print(f"Erreur : format {ext} non pris en charge.", file=sys.stderr)
        return 2
    avant = controler(a.entree)
    if avant is None:
        return 2
    if avant[1]:
        imprimer(a.entree, *avant)
        print("Aucune copie écrite : résoudre d'abord ces points à la source.")
        return 1
    temporaire = None
    try:
        fd, temporaire = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(a.sortie)), suffix=ext)
        os.close(fd)
        fonction(a.entree, temporaire)  # l'original n'est jamais ouvert en écriture
        apres = inspecter(temporaire)
        if apres[1]:
            imprimer(a.sortie, *apres)
            print("Aucune copie écrite : la copie produite porte un point bloquant.")
            return 1
        publier(temporaire, a.sortie)
    except Exception as e:  # toute erreur : rien n'est écrit à la place de la sortie
        print(f"Erreur : nettoyage impossible ({type(e).__name__}).", file=sys.stderr)
        return 2
    finally:
        if temporaire and os.path.exists(temporaire):
            os.remove(temporaire)
    print("Copie écrite. Contrôle de la copie (comparer aussi son rendu à l'original) :")
    imprimer(a.sortie, *apres)
    restes = residus(apres[0], ext, a.auteur)
    if restes:
        print(f"PARTIEL : {len(restes)} élément(s) restant(s) à revoir avant tout envoi.")
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
