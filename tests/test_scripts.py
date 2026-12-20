"""Tests des scripts des skills (données fictives, répertoires temporaires).

Lancement : python -m unittest discover -s tests
PyMuPDF et Pillow sont utilisés s'ils sont installés ; sinon les tests concernés sont ignorés.
"""
import json
import os
import pathlib
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile
import zlib

RACINE = pathlib.Path(__file__).resolve().parents[1]
ENV = {**os.environ, "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1"}
ENV.pop("CNDP_PROTEGE", None)

try:
    import pymupdf
except ImportError:
    pymupdf = None
try:
    from PIL import Image
except ImportError:
    Image = None


def script(nom):
    return next(RACINE.glob(f"skills/*/scripts/{nom}.py"))


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d = pathlib.Path(t.name).resolve()

    def run_script(self, nom, *args, entree=None, cwd=None):
        return subprocess.run([sys.executable, str(script(nom)), *map(str, args)], input=entree, env=ENV,
                              capture_output=True, text=True, encoding="utf-8", cwd=cwd or self.d)

    def ecrire(self, nom, contenu):
        p = self.d / nom
        p.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(contenu, bytes):
            p.write_bytes(contenu)
        else:
            p.write_text(contenu if isinstance(contenu, str) else json.dumps(contenu), encoding="utf-8")
        return p


class Dossier(Base):
    def controle(self, manifeste, dossier="d"):
        m = self.ecrire("m.json", manifeste)
        return self.run_script("check_dossier", "--dossier", self.d / dossier, "--manifeste", m)

    def test_manifeste_vide_ou_dossier_absent(self):
        (self.d / "d").mkdir()
        self.assertEqual(self.controle({}).returncode, 2)
        self.assertEqual(self.controle({"courriels": []}).returncode, 2)
        self.assertEqual(self.controle({"courriels": [{"pieces": ["a"]}]}, "absent").returncode, 2)
        self.assertEqual(self.controle('{"courriels":[{"pieces":["a"]}],"limite_mo_encode":NaN}').returncode, 2)

    def test_chemins_hors_dossier_refuses(self):
        (self.d / "d").mkdir()
        externe = self.ecrire("external.txt", "x")
        for rel in ("../external.txt", str(externe), "..\\external.txt"):
            r = self.controle({"courriels": [{"pieces": [rel]}]})
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("refusée", r.stdout)

    @unittest.skipIf(pymupdf is None, "PyMuPDF absent")
    def test_page_sans_texte_chaine_interdite_et_doublon_de_contenu(self):
        (self.d / "d").mkdir()
        doc = pymupdf.open()
        doc.new_page()
        doc.save(self.d / "d" / "vide.pdf")
        doc.close()
        self.assertEqual(self.controle({"courriels": [{"pieces": ["vide.pdf"]}]}).returncode, 3)
        doc = pymupdf.open()
        doc.new_page().insert_text((50, 50), "SECRET-FICTIF")
        doc.save(self.d / "d" / "a.pdf")
        doc.close()
        self.ecrire("d/b.pdf", (self.d / "d" / "a.pdf").read_bytes())
        (self.d / "d" / "vide.pdf").unlink()
        r = self.controle({"courriels": [{"pieces": ["a.pdf", "b.pdf"]}], "interdits": ["SECRET-FICTIF"]})
        self.assertEqual(r.returncode, 1)
        self.assertIn("même contenu", r.stdout)
        self.assertIn("chaîne interdite n° 1", r.stdout)
        self.assertNotIn("SECRET-FICTIF", r.stdout)

    def test_piece_reutilisee_dans_plusieurs_courriels_sans_doublon(self):
        (self.d / "d").mkdir()
        self.ecrire("d/a.txt", "contenu")
        r = self.controle({"courriels": [{"pieces": ["a.txt"]}, {"pieces": ["a.txt"]}], "reutilisations": ["a.txt"]})
        self.assertNotIn("doublon", r.stdout, r.stdout)
        r = self.controle({"courriels": [{"pieces": ["a.txt"]}, {"pieces": ["a.txt"]}]})
        self.assertIn("doublon", r.stdout)


class Code(Base):
    def perimetre(self, traitements=(), **champs):
        base = {"version": 1, "responsable": "Test", "verifie_le": "2026-12-01", "traitements": list(traitements)}
        return self.ecrire("per.json", {**base, **champs})

    def depot(self, contenu, nom="app.py"):
        repo = self.d / "repo"
        repo.mkdir(exist_ok=True)
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        (repo / nom).write_text(contenu, encoding="utf-8")
        return repo

    def scanner(self, perimetre, repo, *args):
        return self.run_script("garde_code", "scanner", "--perimetre", perimetre, "--racine", repo, *args)

    def traitement(self, **champs):
        return {"id": "T1", "nom": "x", "formulaire": "F211", "statut": "recepisse", "reference": "R-fictif",
                "finalites": ["f"], "categories": ["identite"], **champs}

    def test_perimetres_invalides_sans_traceback(self):
        cas = [self.perimetre(verifie_le="2026-99-99"), self.perimetre([42]),
               self.perimetre([self.traitement(formulaire="F999", finalites=[], categories=[])]),
               self.ecrire("casse.json", "{")]
        for p in cas:
            r = self.run_script("garde_code", "verifier", "--perimetre", p)
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertNotIn("Traceback", r.stderr)

    def test_le_contenu_indexe_est_lu(self):
        repo = self.depot("cin = 1\n")
        subprocess.run(["git", "-C", str(repo), "add", "app.py"], check=True)
        (repo / "app.py").write_text("value = 1\n", encoding="utf-8")
        r = self.scanner(self.perimetre(), repo, "--git-indexe")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("catégorie cnie", r.stdout)

    def test_strict_courriel_et_aucune_fuite(self):
        repo = self.depot('email = "SECRET-FICTIF"\n')
        p = self.perimetre()
        self.assertEqual(self.scanner(p, repo).returncode, 0)
        r = self.scanner(p, repo, "--strict")
        self.assertEqual(r.returncode, 3)
        self.assertIn("contact_email", r.stdout)
        self.assertNotIn("SECRET-FICTIF", r.stdout)
        sortie = self.scanner(p, repo, "--json").stdout
        self.assertEqual(json.loads(sortie)["couverture"]["lus"], 1)

    def test_transfert_exige_pays_et_destinataire(self):
        destinataires = [{"nom": "Heberge", "pays": "FR", "role": "sous-traitant", "hotes": ["api.example.fr"]},
                         {"nom": "Heberge", "pays": "US", "role": "sous-traitant", "hotes": ["api.example.us"]}]
        transferts = [{"destinataire": "Heberge", "pays": "FR", "formulaire": "F118", "statut": "autorise",
                       "reference": "T-fictif"}]
        p = self.perimetre([self.traitement(destinataires=destinataires, transferts=transferts)])
        r = self.run_script("garde_code", "verifier", "--perimetre", p)
        self.assertEqual(r.returncode, 1)
        self.assertIn("(US) hors du Maroc sans transfert", r.stdout)

    def test_sensible_sous_declaration_refusee_sauf_derogation(self):
        p = self.perimetre([self.traitement(categories=["sante"])])
        self.assertEqual(self.run_script("garde_code", "verifier", "--perimetre", p).returncode, 1)
        derogation = {"fondement": "art. 22 loi 09-08", "justification": "cabinet médical (fictif)"}
        p = self.perimetre([self.traitement(categories=["sante"], derogation=derogation)])
        self.assertEqual(self.run_script("garde_code", "verifier", "--perimetre", p).returncode, 0)

    def test_derogation_cite_le_numero_exact_de_l_article(self):
        for fondement in ("art. 120 loi 09-08", "art. 220"):
            derogation = {"fondement": fondement, "justification": "x (fictif)"}
            p = self.perimetre([self.traitement(categories=["sante"], derogation=derogation)])
            r = self.run_script("garde_code", "verifier", "--perimetre", p)
            self.assertNotIn("art. 22) : conditions", r.stdout)
        derogation = {"fondement": "art. 249", "justification": "x (fictif)"}
        p = self.perimetre([self.traitement(categories=["infractions"], derogation=derogation)])
        self.assertEqual(self.run_script("garde_code", "verifier", "--perimetre", p).returncode, 1)

    def test_traceurs_ajoutes_signales(self):
        repo = self.depot('<script src="https://static.cloudflareinsights.com/beacon.min.js"></script>\n'
                          '<script src="//js.hs-scripts.com/1.js"></script>\n', "index.html")
        r = self.scanner(self.perimetre(), repo)
        self.assertIn("cloudflare", r.stdout.lower(), r.stdout)
        self.assertIn("hubspot", r.stdout.lower(), r.stdout)

    def test_fichier_protege_non_lu_et_signale(self):
        repo = self.depot("cin = 1\n", "prive.py")
        (repo / ".cndp-protege").write_text("prive.py\n", encoding="utf-8")
        r = self.scanner(self.perimetre(), repo, "--strict")
        self.assertNotIn("catégorie cnie", r.stdout)
        self.assertIn("protégé par .cndp-protege", r.stdout)


    def test_reunion_entre_traitements_et_hotes_partiels(self):
        repo = self.depot('email = 1\nsrc = "https://www.google-analytics.com/x"; gtag()\n')
        ga = {"nom": "Mesure", "pays": "MA", "role": "sous-traitant", "hotes": ["*.google-analytics.com"]}
        p = self.perimetre([self.traitement(categories=["contact_email", "cookies_traceurs"], destinataires=[ga]),
                            self.traitement(id="T2")])
        r = self.scanner(p, repo)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("catégorie contact_email : déclaré pour certains", r.stdout)
        self.assertIn("hôtes non déclarés", r.stdout)


class Garde(Base):
    def appel(self, donnees, cwd=None):
        entree = donnees if isinstance(donnees, str) else json.dumps(donnees)
        return self.run_script("garde_nda", entree=entree, cwd=cwd)

    def lire(self, chemin, cwd=None):
        cwd = cwd or self.d
        return self.appel({"cwd": str(cwd), "tool_name": "Read", "tool_input": {"file_path": chemin}}, cwd)

    def test_appel_vide_ou_mal_forme_bloque(self):
        for donnees in ("", "{}", "[]", "42", {"tool_name": "Read"}, {"tool_name": "Read", "tool_input": "x"},
                        {"tool_name": "Read", "tool_input": {}, "cwd": str(self.d / "absent")}):
            self.assertEqual(self.appel(donnees).returncode, 2, donnees)

    def test_marqueurs_sans_faux_positif_secretariat(self):
        for nom in ("Courrier-secretariat-CNDP.pdf", "secretaire.txt", "agenda.txt"):
            self.ecrire(nom, "x")
            self.assertEqual(self.lire(nom).returncode, 0, nom)
        for nom in ("secrets.json", "NDA-client.pdf"):
            self.ecrire(nom, "x")
            self.assertEqual(self.lire(nom).returncode, 2, nom)

    def test_un_fichier_imbrique_ne_masque_pas_le_parent(self):
        self.ecrire(".cndp-protege", "private.txt\n")
        self.ecrire("private.txt", "x")
        self.ecrire("nested/.cndp-protege", "other.txt\n")
        self.assertEqual(self.lire("private.txt").returncode, 2)
        self.assertEqual(self.lire("../private.txt", self.d / "nested").returncode, 2)
        self.assertEqual(self.lire("libre.txt").returncode, 0)

    def test_scripts_de_la_garde_proteges_et_mode_strict(self):
        self.ecrire(".cndp-protege", "private.txt\n")
        r = self.appel({"cwd": str(self.d), "tool_name": "Write",
                        "tool_input": {"file_path": str(script("garde_nda")), "content": "x"}})
        self.assertEqual(r.returncode, 2)
        commande = {"cwd": str(self.d), "tool_name": "Bash", "tool_input": {"command": "echo ok"}}
        self.assertEqual(self.appel(commande).returncode, 0)
        self.ecrire(".cndp-protege", "@strict\nprivate.txt\n")
        self.assertEqual(self.appel(commande).returncode, 2)

    def test_tester_rend_un_code(self):
        self.ecrire(".cndp-protege", "private.txt\n")
        self.assertEqual(self.run_script("garde_nda", "--tester", "private.txt").returncode, 1)
        self.assertEqual(self.run_script("garde_nda", "--tester", "autre.txt").returncode, 0)


class Journal(Base):
    def test_absent_illisible_et_donnees_refusees(self):
        j = self.d / "j.jsonl"
        self.assertEqual(self.run_script("journal", "verifier", "--journal", j).returncode, 2)
        self.ecrire("j.jsonl", "42\n")
        self.assertEqual(self.run_script("journal", "verifier", "--journal", j).returncode, 1)
        j.unlink()
        ajout = ("ajouter", "--journal", j, "--type", "NOTE", "--texte")
        self.assertEqual(self.run_script("journal", *ajout, "note").returncode, 2)
        self.assertEqual(self.run_script("journal", "init", "--journal", j).returncode, 0)
        self.assertEqual(self.run_script("journal", "init", "--journal", j).returncode, 2)
        self.assertEqual(self.run_script("journal", *ajout, "écrire à a.b@example.org").returncode, 2)
        r = self.run_script("journal", *ajout, "note fictive")
        self.assertIn("ts_utc", r.stdout)

    def test_ecritures_concurrentes_et_sceau(self):
        j = self.d / "j.jsonl"
        self.run_script("journal", "init", "--journal", j)
        commande = [sys.executable, str(script("journal")), "ajouter", "--journal", str(j), "--type", "NOTE",
                    "--texte", "fictif"]
        lances = [subprocess.Popen(commande, env=ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                  for _ in range(8)]
        self.assertEqual([p.wait(timeout=60) for p in lances], [0] * 8)
        r = self.run_script("journal", "verifier", "--journal", j)
        self.assertIn("8 entrée(s)", r.stdout)
        sceau = r.stdout.split()[-1]
        j.write_text("".join(j.read_text(encoding="utf-8").splitlines(True)[:4]), encoding="utf-8")
        self.assertEqual(self.run_script("journal", "verifier", "--journal", j, "--sceau", sceau).returncode, 1)


class Masquer(Base):
    def test_variantes_cnie_et_pas_d_ecrasement(self):
        e = self.ecrire("e.txt", "AB12345 ab123456 AB 12345\n")
        s = self.d / "s.txt"
        self.assertEqual(self.run_script("masquer", "--entree", e, "--sortie", s).returncode, 0)
        self.assertNotIn("12345", s.read_text(encoding="utf-8"))
        self.assertEqual(self.run_script("masquer", "--entree", e, "--sortie", s).returncode, 2)

    def test_csv_formules_et_lignes_irregulieres(self):
        e = self.ecrire("e.csv", "nom;note\nClient;=HYPERLINK(1)\n")
        s = self.d / "s.csv"
        r = self.run_script("masquer", "--entree", e, "--sortie", s, "--colonnes", "nom")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("'=HYPERLINK", s.read_text(encoding="utf-8"))
        e = self.ecrire("f.csv", "nom;note\nClient\n")
        r = self.run_script("masquer", "--entree", e, "--sortie", self.d / "t.csv", "--colonnes", "nom")
        self.assertEqual(r.returncode, 2)
        self.assertFalse((self.d / "t.csv").exists())


def bloc_png(genre, donnees):
    return struct.pack(">I", len(donnees)) + genre + donnees + struct.pack(">I", zlib.crc32(genre + donnees))


class Metadonnees(Base):
    def nettoyer(self, entree, sortie, *args):
        return self.run_script("nettoyer_metadonnees", "nettoyer", "--entree", entree, "--sortie", sortie, *args)

    def test_png_tronque_refuse(self):
        image = self.ecrire("v.png", b"\x89PNG\r\n\x1a\n")
        self.assertEqual(self.run_script("nettoyer_metadonnees", "inspecter", image).returncode, 1)

    def test_provenance_signature_et_sortie_existante_refusees(self):
        png = (b"\x89PNG\r\n\x1a\n" + bloc_png(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 0, 0, 0, 0))
               + bloc_png(b"caBX", b"c2pa") + bloc_png(b"IDAT", zlib.compress(b"\x00\x00")) + bloc_png(b"IEND", b""))
        image = self.ecrire("p.png", png)
        self.assertEqual(self.nettoyer(image, self.d / "q.png").returncode, 1)
        self.assertFalse((self.d / "q.png").exists())
        doc = self.d / "s.docx"
        with zipfile.ZipFile(doc, "w") as z:
            z.writestr("word/document.xml", "<w:document/>")
            z.writestr("_xmlsignatures/sig1.xml", "<Signature/>")
        self.assertEqual(self.nettoyer(doc, self.d / "t.docx").returncode, 1)
        self.assertFalse((self.d / "t.docx").exists())
        deja = self.ecrire("deja.docx", b"contenu existant")
        self.assertEqual(self.nettoyer(doc, deja).returncode, 2)
        self.assertEqual(deja.read_bytes(), b"contenu existant")

    def test_modification_suivie_de_mise_en_forme_bloque(self):
        doc = self.d / "r.docx"
        with zipfile.ZipFile(doc, "w") as z:
            z.writestr("word/document.xml", '<w:document><w:rPrChange w:id="1"/></w:document>')
        self.assertEqual(self.nettoyer(doc, self.d / "t.docx").returncode, 1)

    @unittest.skipIf(Image is None, "Pillow absent")
    def test_orientation_conservee_et_auteur_retire(self):
        image = Image.new("RGB", (2, 3))
        exif = image.getexif()
        exif[274] = 6
        exif[315] = "Personne Fictive"
        image.save(self.d / "p.jpg", exif=exif)
        r = self.nettoyer(self.d / "p.jpg", self.d / "c.jpg")
        self.assertEqual(r.returncode, 0, r.stdout)
        with Image.open(self.d / "c.jpg") as sortie:
            copie = sortie.getexif()
        self.assertEqual((copie.get(274), copie.get(315)), (6, None))


class Texte(Base):
    def verifier(self, texte, reference=None, *args):
        a = self.ecrire("a.txt", texte)
        if reference is not None:
            args = ("--reference", self.ecrire("ref.txt", reference), *args)
        return self.run_script("verifier_texte", a, *args)

    def test_nombres_et_unites(self):
        self.assertEqual(self.verifier("Montant 1050 MAD.", "Montant 10,50 MAD.").returncode, 1)
        self.assertEqual(self.verifier("Conservées 3 ans.", "Conservées 3 mois.").returncode, 1)
        self.assertEqual(self.verifier("Montant 10 500 MAD.", "Montant 10 500 MAD.").returncode, 0)

    def test_negation_autoriser_exact_vide_et_valeurs_masquees(self):
        self.assertEqual(self.verifier("Le partage est autorisé.", "Le partage n'est pas autorisé.").returncode, 3)
        self.assertEqual(self.verifier("Claude est le prestataire.", None, "--autoriser", "l").returncode, 1)
        self.assertEqual(self.verifier("").returncode, 2)
        r = self.verifier("Écrire à a.b@example.org", "Écrire au service.")
        self.assertNotIn("example.org", r.stdout)


class Contribution(Base):
    def depot(self):
        repo = self.d / "contrib"
        (repo / "outils").mkdir(parents=True)
        source = pathlib.Path(__file__).resolve().parent.parent / "outils" / "verifier-contribution.py"
        (repo / "outils" / "verifier-contribution.py").write_bytes(source.read_bytes())
        (repo / "base.txt").write_text("rien\n", encoding="utf-8")
        git = ["git", "-c", "user.name=T", "-c", "user.email=1+t@users.noreply.github.com", "-C", str(repo)]
        subprocess.run(["git", "init", "-q", "-b", "main", str(repo)], check=True)
        subprocess.run([*git, "add", "-A"], check=True)
        subprocess.run([*git, "commit", "-q", "-m", "base"], check=True)
        subprocess.run([*git, "checkout", "-q", "-b", "contribution"], check=True)
        return repo, git

    def controle(self, repo, git, contenu):
        (repo / "ajout.md").write_text(contenu, encoding="utf-8")
        subprocess.run([*git, "add", "-A"], check=True)
        subprocess.run([*git, "commit", "-q", "-m", "contribution"], check=True)
        return subprocess.run([sys.executable, "-E", "-B", str(repo / "outils" / "verifier-contribution.py"),
                               "--base", "main"], capture_output=True, text=True, encoding="utf-8", env=ENV)

    def test_donnees_personnelles_et_secrets_refuses_sans_affichage(self):
        repo, git = self.depot()
        jeton = "ghp_" + "a" * 30
        adresse = "prenom.nom" + "@" + "fournisseur-prive.invalid"
        telephone = "+212 " + "600 " + "000 000"
        chemin = "C:" + "\\Users\\" + "quelquun\\x"
        contenu = ("contact : " + adresse + "\ntel : " + telephone + "\n"
                   "chemin : " + chemin + "\njeton : " + jeton + "\n")
        r = self.controle(repo, git, contenu)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        for categorie in ("adresse électronique", "numéro de téléphone", "chemin d'un poste", "secret ou clé"):
            self.assertIn(categorie, r.stdout)
        self.assertNotIn("fournisseur-prive", r.stdout)
        self.assertNotIn(jeton, r.stdout)

    def test_contribution_propre_et_mention_d_auteur_a_relire(self):
        repo, git = self.depot()
        r = self.controle(repo, git, "contact : https://www.extrapoint.ma et a@example.com\n")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        repo2, git2 = self.depot_suivant()
        r = self.controle(repo2, git2, "Auteur : Quelqu'un\n")
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)

    def depot_suivant(self):
        self.d = pathlib.Path(tempfile.mkdtemp(dir=self.d))
        return self.depot()


if __name__ == "__main__":
    unittest.main()
