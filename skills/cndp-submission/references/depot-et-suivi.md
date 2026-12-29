# Dépôt et suivi

## 1. Choisir la voie (décret 2-09-165, art. 24)
Le décret admet trois voies : voie électronique avec accusé de réception, remise au secrétariat de la CNDP contre reçu, lettre recommandée avec avis de réception. Chacune fait courir les délais à partir de sa preuve.

La CNDP indique que **tout dépôt passe par l'un des quatre canaux suivants** (relevé du 24/12/2026) :

| Canal | Adresse | À savoir |
|---|---|---|
| Courriel | `notification@cndp.ma` | Envoyer aussi à `contact@cndp.ma`, `fo-cndp@cndp.ma` et `qualite-gestion-notification@cndp.ma`, par précaution : §2. |
| Plateforme CNDP FORMS | https://cndp-forms.ma/Account/Index (compte à créer) | Adresse **hors service au 24/12/2026** (connexion impossible, constatée) : ne pas compter dessus et la revérifier avant le dépôt. L'utilisateur crée son compte lui-même. |
| Bureau d'ordre digital (BOV) | https://bodigital.gov.ma/ | Plateforme nationale de dépôt de courrier aux administrations, avec accusé de réception : choisir le bureau d'ordre de la CNDP, saisir le contenu de la correspondance et les données de l'expéditeur, envoyer, conserver l'accusé. Vérifier que le bureau de la CNDP est proposé ; le dépôt est fait par l'utilisateur. |
| Dossier physique ou courrier postal | Siège de la CNDP : Avenue Al Arz, Secteur 4, M1, Hay Riad, Rabat | Remise contre reçu (bordereau en deux exemplaires, dont un tamponné en retour) ou lettre recommandée avec avis de réception. |

`contact@cndp.ma` et l'adresse du siège sont publiés sur cndp.ma ; au 24/12/2026, les trois autres adresses ne le sont pas. N'utiliser qu'une adresse publiée ou confirmée par la CNDP elle-même, et revérifier la liste au jour du dépôt (cndp.ma, ou question à la CNDP). Seule `notification@cndp.ma` est un canal de dépôt : `contact@cndp.ma`, `fo-cndp@cndp.ma` et `qualite-gestion-notification@cndp.ma` servent de filet de sécurité, non de dépôt à elles seules.

Le formulaire de contact du site de la CNDP et sa demande d'accompagnement ne sont pas des voies de dépôt (pas de pièce jointe, pas d'accusé de dépôt). Un message de contact peut seulement annoncer un dépôt ou poser une question.

## 2. Dépôt par courriel : méthode
- Destinataires : `notification@cndp.ma` **et**, par précaution, `contact@cndp.ma`, `fo-cndp@cndp.ma` et `qualite-gestion-notification@cndp.ma`, dans **un seul message** adressé aux quatre : si une boîte n'est pas relevée, une autre reçoit le dossier. Jamais des envois séparés, qui risqueraient de créer plusieurs dossiers.
- Copie : une adresse que l'utilisateur choisit (celle de l'entreprise ou la sienne), de préférence chez un autre fournisseur que l'expéditeur : sa réception confirme que le message est parti avec ses pièces. Elle ne prouve pas la réception par la CNDP, que seul l'accusé de la CNDP établit.
- Expéditeur : l'adresse de l'entreprise donnée en Phase 0, domaine authentifié (SPF, DKIM, DMARC) ; archiver les originaux envoyés. L'agent consulte cette boîte dans le webmail ouvert par l'utilisateur (jamais de mot de passe saisi par l'agent), ou se fait transmettre captures et messages.
- Un courriel trop lourd est refusé. Les pièces encodées pèsent environ 4/3 de leur taille sur disque (+ quelques Ko). Viser **moins de 10 Mo encodés par courriel**, sauf limite plus basse annoncée : découper en courriels numérotés « 1/N … N/N » envoyés à la suite, chacun avec la liste de ses pièces.
- Découpage logique : 1/N bordereau, déclarations et pouvoir du signataire ; 2/N demandes d'autorisation et de transfert ; 3/N statuts et pièces d'information ; 4/N contrats et garanties.
- Le premier courriel demande l'accusé de réception et le numéro d'enregistrement par retour ; tous rappellent l'objet commun (raison sociale, « dépôt de déclarations et de demandes d'autorisation de transfert ») et précisent qu'ils sont adressés aussi aux trois autres adresses de la CNDP : un seul dépôt.
- Après chaque envoi : vérifier « Envoyés », puis la boîte de copie et la boîte de réception pendant une dizaine de minutes (avis d'échec). Un avis d'échec pour `notification@cndp.ma` = dépôt non fait par le canal indiqué : renvoyer autrement (bureau d'ordre digital, secrétariat, recommandé), en citant le premier envoi. Un avis pour une autre adresse seulement : le noter ; le dépôt tient si `notification@cndp.ma` a reçu.
- **Sans accusé de réception de la CNDP sous deux jours ouvrés** (repère de suivi, non un délai légal) : relancer et demander la confirmation de l'enregistrement ; puis, au besoin, déposer par le bureau d'ordre digital, le secrétariat ou le recommandé en citant le premier envoi, pour éviter un double dossier. Un courriel parti sans avis d'échec ne prouve pas le dépôt.

## 3. Manifeste pour le contrôle automatique
Fichier JSON (par exemple `manifeste-depot.json` dans le dossier de travail), lu par `scripts/check_dossier.py` :

```json
{
  "limite_mo_encode": 10,
  "interdits": ["nom-d-outil-de-redaction", "BROUILLON", "à compléter"],
  "attendus": ["00-BORDEREAU.pdf"],
  "exclus": ["04-Interne/P1-Piece-identite-representant.pdf"],
  "tolerances": {
    "03-Pieces/C1-Hebergeur-Sous-traitants-2026-10-12.pdf": {
      "sha256": "<empreinte du fichier contrôlé>",
      "chaines": ["nom-d-outil-de-redaction"],
      "motif": "liste officielle des sous-traitants du prestataire"
    }
  },
  "revues_visuelles": {"03-Pieces/I3-Bandeau-2026-12-01.png": "<empreinte du fichier regardé>"},
  "courriels": [
    {"nom": "1-sur-4 Declarations", "pieces": ["00-BORDEREAU.pdf", "01-Formulaires/F211-Traitement.pdf"]},
    {"nom": "2-sur-4 Transferts", "pieces": ["01-Formulaires/F118-A-Hebergeur.pdf"]}
  ]
}
```

- `pieces`, `exclus`, `tolerances`, `revues_visuelles` : chemins relatifs au dossier de travail. Un chemin absolu, avec `..` ou qui sort du dossier par un lien est refusé.
- `attendus` : fichiers qui doivent figurer dans les envois. `reutilisations` : fichiers joints volontairement à plusieurs courriels.
- `exclus` : fichiers présents dans le dossier mais volontairement non envoyés (pièces internes).
- `interdits` : chaînes à ne trouver dans aucun fichier envoyé. Le script ne les réaffiche pas.
- `tolerances` : chaînes admises dans un fichier précis et dans cette version seulement (l'empreinte change si le fichier change). Ne jamais modifier un document de tiers pour faire passer le contrôle ; vérifier chaque occurrence avant de la tolérer.
- `revues_visuelles` : pages sans texte, images et formats que le script ne lit pas, après les avoir regardés.
- Empreinte d'un fichier : `python <dossier de cndp-user-protector>/scripts/journal.py empreinte --fichier <fichier>`, ou l'outil SHA-256 du système.
- Codes de sortie : 0 = aucune anomalie dans les contrôles exécutés ; 1 = au moins une anomalie ; 2 = contrôle impossible (manifeste vide ou invalide) ; 3 = revue requise.
- Le script ne juge ni le fond juridique ni le rendu : sans `pymupdf` ni `pypdf` (`pip install pymupdf`), il ne lit pas les PDF et demande une revue.

Dossiers parcourus pour les « non envoyés » : `01-Formulaires`, `03-Pieces` et la racine (voir `modeles.md`) ; passer `--dossiers-envoi` pour en changer.

## 4. Délais et réponses
- **Déclaration** : récépissé dans les 24 heures de l'accusé, du reçu ou de l'avis de réception, si elle est conforme (loi, art. 19 ; décret, art. 24 et 26). La CNDP peut basculer en autorisation sous 8 jours (art. 20).
- **Autorisation (F112, F113) et transfert (F118)** : deux mois, prorogeables une fois par décision motivée ; passé ce délai, autorisation réputée accordée (décret, art. 28). Pour un transfert, cet effet tacite vaut pour l'autorisation de l'art. 44, 3° (décret, art. 48, al. 2) ; pour les autres F118, les textes ne fixent pas de délai et la CNDP annonce un avis sous deux mois. La CNDP n'accorde un transfert que si le traitement de base a été déclaré ou autorisé ; le F118 se dépose pourtant avec la déclaration (demande simultanée exigée par F211 et F214) : suivre d'abord le récépissé du traitement de base. L'échéance se calcule à partir d'un dépôt dont la complétude est vérifiée, en tenant compte d'une prorogation notifiée. Le silence n'active rien automatiquement : demander par écrit à la CNDP de **constater** l'autorisation, faire valider la situation par le responsable (et, en cas de doute, par un juriste) avant toute ouverture.
- Noter au suivi : date de l'accusé, échéance de chaque délai, numéros d'enregistrement.

## 5. Demande de complément
Demander la référence et le formulaire visés ; répondre par la même voie, avec la pièce ou une preuve équivalente (les pièces internes gardées servent à cela) ; garder le nouvel accusé. Ne pas présumer l'effet sur le délai : le noter, retenir par prudence la date la plus tardive et le faire confirmer (interprétation).

**Remarques orales** (téléphone) : les noter mot pour mot au registre, avec la date, puis les traiter comme une demande de rectification. Corriger **seulement** ce qui est demandé ; préparer une nouvelle version dans un nouveau dossier, sans modifier les fichiers déjà signés ou envoyés ; contrôler chaque remarque une à une sur les nouveaux fichiers ; le courriel de réponse liste en une ligne par point ce qui a changé et les limites connues. Vérifier si la même remarque touche d'autres dossiers déjà envoyés et la signaler à l'utilisateur sans les modifier.

## 6. Refus
1. Demander la décision écrite et motivée si elle ne l'est pas.
2. Répondre point par point (recours gracieux) : pièce déjà fournie et son repère au bordereau ; texte applicable (récépissé : loi art. 19 et décret art. 26 ; transferts : loi art. 43-44 et décret art. 48 ; clauses contractuelles admises par l'art. 44, 3°, sans exigence de citer la loi 09-08).
3. Recours pour excès de pouvoir si le refus tient malgré un dossier suffisant ou repose sur une erreur de droit : délais et règles dans `cadre-juridique.md` §10 (60 jours ; recours gracieux ; tribunal administratif ; sans taxe ; sursis possible). Noter la date de notification dès réception.

## 7. Après récépissé ou autorisation
- **Avant la réponse**, écrire au registre les impacts de chaque issue, sans rien mettre en œuvre : accord ; accord avec une autre durée ou une réserve ; complément ; refus. Pour chacune : mentions, sites, modèles d'e-mails, code, prestataires. À la réponse, l'utilisateur choisit ce qui est appliqué.
- Reporter les références sur les formulaires de collecte, la notice, la politique cookies et le bandeau (art. 5 et 19), avant l'ouverture.
- Ouvrir le traitement seulement alors ; dater l'ouverture au suivi.
- Changements : nouvelle demande ou déclaration modificative sans délai (loi, art. 15 ; décret, art. 27), en visant le récépissé initial et avant d'activer le changement ; F118 : huit jours ouvrables (décret, art. 49). Nouveau prestataire étranger = nouveau F118 avant tout transfert.
- Suppression d'un traitement : la signaler sans délai.
- Conserver tout le dossier remis, les accusés et les décisions pendant toute la vie du traitement.
