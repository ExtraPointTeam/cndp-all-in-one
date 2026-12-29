# Prestataires et transferts

But : pour chaque prestataire, savoir en quelques minutes s'il faut un contrat, un F118, une pièce, ou rien. Écrire chaque conclusion au registre des décisions.

## 1. Faire la liste complète
Sources : code (dépendances, variables d'environnement, appels réseau, balises de script), DNS du domaine (MX, CNAME, TXT de vérification), factures et abonnements, tableau de bord de chaque outil, en-têtes HTTP et requêtes réseau du site en production (outil de développement du navigateur), boîte de réception (expéditeurs techniques). Ne rien oublier : hébergeur des pages, base de données, stockage de fichiers, CDN et pare-feu applicatif, anti-robot, envoi de courriels, messagerie, mesure d'audience, publicité, cartes, polices et scripts externes, paiement, support client, CRM, outils internes (tableur en ligne, messagerie d'équipe) où passent des données.

## 2. Arbre de décision

```
Le prestataire reçoit-il ou peut-il voir des données personnelles du traitement ?
├─ Non, après vérification (souvent : registraire de domaine, polices auto-hébergées, banque de l'entreprise…)
│    → rien à déposer, rien à joindre. Une ligne au registre suffit.
├─ Il achemine seulement un message demandé par la personne, sans recevoir le fichier
│  (opérateur téléphonique). WhatsApp de l'entreprise : dossier à part, voir formulaires-et-pieces.md §2 ter
│    → opérateur de communication : ni sous-traitant ni F118 ; citer le moyen de contact.
└─ Oui → il traite pour le compte du responsable (sous-traitant) ou reçoit pour son propre compte (destinataire)
     ├─ Où sont les données (hébergement, sauvegardes, accès du support, sous-traitants ultérieurs) ?
     │   ├─ Maroc uniquement → contrat de sous-traitance s'il est sous-traitant (art. 23) ; citer dans la déclaration ; pas de F118.
     │   └─ Étranger → transfert indiqué dans la déclaration (art. 15, e) ET un F118 déposé avec elle
     │        (« demande simultanée » exigée par les F211 et F214 pour tout transfert vers l'étranger) :
     │        ├─ État de la liste CNDP (art. 43) → F118 sans section VI (demande de transfert du décret, art. 46).
     │        └─ État hors liste → F118 avec la base : consentement exprès (section IV) ou cas de l'art. 44
     │             coché en section VI ; pour un prestataire, en général le 3° (autorisation sur garanties
     │             contractuelles), clauses jointes.
     └─ Pièce de garanties : DPA public + liste des sous-traitants + preuve d'acceptation (capture du compte, date).
```

Pourquoi un F118 même vers un pays de la liste : la loi permet ce transfert (art. 43), mais le décret 2-09-165 prévoit une demande de transfert, à huit mentions, précisément pour les pays à protection suffisante (art. 46) ; les formulaires de déclaration demandent que tout transfert vers l'étranger fasse l'objet d'une demande simultanée, et le F214 prévient que tout dossier incomplet est rejeté. C'est une exigence du texte, pas une simple précaution. Plusieurs destinataires qui reçoivent les mêmes catégories de données pour les mêmes finalités, ou les sociétés d'un même groupe, peuvent être réunis dans une déclaration commune (décret, art. 50) ; par lisibilité, garder un F118 distinct dès que le pays, la base de transfert ou les garanties diffèrent.

Points d'attention :
- Un CDN ou pare-feu placé devant le site voit les adresses IP et le contenu des formulaires en transit : c'est un sous-traitant, souvent établi hors liste → F118 avec section VI.
- La « région » choisie (par exemple un centre de données européen) ne suffit pas : vérifier où sont le support, les sauvegardes, les sous-traitants ultérieurs et la société contractante.
- Une mesure d'audience ou une publicité qui dépose des cookies relève aussi de la délibération D-939-2025 (`cadre-juridique.md` §12) : F214 si tous ses termes sont respectés, et aucun transfert des données de cookies à l'étranger sans autorisation préalable de la CNDP ; sans cookie, restent le traitement des données de connexion que le prestataire reçoit et son transfert.
- Le pays d'établissement de la société et celui de l'hébergement peuvent différer : le F118 vise le destinataire et le pays de traitement réel.

## 3. Faut-il demander un écrit au prestataire ?

Par défaut **non**, quand l'accord de traitement public, accepté en ligne, tient lieu de contrat (art. 23) et apporte les garanties présentées au titre de l'art. 44, 3° : vérifier d'abord sa version en vigueur, le produit, le compte, la preuve d'acceptation, les sous-traitants ultérieurs et les transferts. Les grands prestataires ne signent pas de document sur mesure pour une offre standard ; le leur demander retarde le dossier sans le renforcer.

Demander un écrit **seulement** si :
- aucun accord de traitement n'existe, ou il est très ancien, ou il ne couvre pas ce que la loi exige (n'agir que sur instruction, sécurité : art. 23 et 25 ; secret : art. 26) ni ce qu'on attend en pratique (sous-traitance ultérieure, restitution ou effacement en fin de contrat) ;
- l'identité de la société contractante, ses pays de traitement, ses durées de conservation ou ses sous-traitants sont incertains et nécessaires au F118 ;
- le prestataire est petit et peut signer une clause de sous-traitance bâtie sur l'exemple publié dans les mentions types de la CNDP.

Méthode, canal, questions fermées, relances, réponses de robots, modèles et transformation de l'échange en pièce : `ecrire-aux-prestataires.md`. Écrire dès la Phase 4. Le dépôt n'attend pas une réponse de confirmation, qui se transmet en complément ; la signature d'un volet attend quand un élément essentiel (entité, pays, garanties) manque.

**Avant de remplir**, établir la fiche d'identité de chaque prestataire : siège exact, lieu de stockage, type et numéro d'identifiant au registre du pays du siège, sources datées (`identifier-les-prestataires.md`).

## 4. Remplir le F118 d'un grand prestataire
- Destinataire : entité contractante exacte (celle de l'accord de traitement), adresse, pays ; contact protection des données tel que publié ; représentant légal « non communiqué » si le prestataire ne le donne pas.
- Données et personnes : ce qui transite réellement (par exemple adresse IP, agent utilisateur, contenu du formulaire en transit) ; nombre estimé.
- Durées : celles du prestataire (documentation, accord, réponse écrite) ; sinon « selon l'accord de traitement, pièce X ».
- Section VI (pays hors liste seulement) : cocher le cas 3 (protection garantie par des clauses contractuelles ou règles internes, autorisation sollicitée) et lister les clauses jointes.
- Section VII : mesures de transfert réelles (TLS, version, chiffrement au repos s'il est documenté).
- Date du premier transfert : la date d'ouverture prévue, après autorisation (aucun transfert avant).
