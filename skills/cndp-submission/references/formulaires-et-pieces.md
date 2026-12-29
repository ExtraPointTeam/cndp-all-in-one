# Formulaires et pièces

Adresses officielles, versions, structure section par section, pièces demandées par la CNDP et façon de remplir : `catalogue-cndp.md`. Ce fichier-ci dit quel formulaire choisir, comment le remplir sans erreur, et quelles pièces réunir.

## 1. Quel formulaire

| Situation | Formulaire | Base |
|---|---|---|
| Traitement courant, aucune donnée de l'art. 12, 1° | **F211** déclaration normale | loi, art. 12, 2° et 15 |
| Traitement qui respecte en entier une délibération-modèle de la CNDP (gestion des clients, vente en ligne, cookies d'un site web, newsletters, géolocalisation, vidéosurveillance… : tableau de `catalogue-cndp.md` §2) | **F214** déclaration « conformément à une décision » | délibération visée (prise par la CNDP sur le fondement de la loi, art. 28, qu'elle cite) ; loi, art. 16 et 17 pour leurs catégories propres |
| Données sensibles, numéro de CNIE, infractions (seulement pour les organismes de l'art. 49), génétique, autre finalité, interconnexion | **F112** autorisation préalable | loi, art. 12, 1°, 21 et 49 |
| Autorisation couverte par une décision-modèle | **F113** autorisation « conformément à une décision » | idem |
| Tout transfert vers l'étranger : demande de transfert, simultanée à la déclaration (F211 et F214) ; hors de la liste de pays de la CNDP, base de l'art. 44 | **F118** en principe un par destinataire ; demande commune possible (décret, art. 50) | loi, art. 43 et 44 ; décret, art. 46 à 50 |

Cas particuliers : un traitement dont le seul objet est un registre public prévu par un texte n'est pas déclaré, mais son responsable est désigné et notifié par le **F115** (loi, art. 18 et 47). La demande d'accès à l'information relève de la loi 31-13, pas d'un dépôt. Les formulaires en ligne (accompagnement, contact, plainte) n'acceptent aucune pièce et ne sont pas des voies de dépôt (`catalogue-cndp.md` §5). Une délibération plus récente que le relevé du catalogue dit elle-même quel formulaire elle appelle : la lire.

Un traitement par finalité : ne pas mélanger dans un F211 des finalités sans lien (une liste d'attente et la paie, par exemple) ; pour les traitements en ligne, la CNDP demande une notification par finalité. Un F118 par destinataire étranger, rattaché par son nom exact au traitement de base ; un seul F118 peut couvrir un groupe d'entreprises ou plusieurs destinataires qui reçoivent les mêmes catégories de données pour les mêmes finalités (décret, art. 50), à condition que chacun y soit identifié avec son pays et sa base de transfert.

## 2. Règles de remplissage
- Même identité du responsable partout : raison sociale exacte de l'extrait du RC, adresse du siège avec code postal, n° RC et tribunal, activité (et code d'activité si demandé), représentant légal et fonction.
- Nom de chaque traitement identique dans la déclaration et dans les F118 qui s'y rattachent ; le noter dans le suivi.
- Durées : celles qui sont réellement appliquées (code de purge, réglage de l'outil, procédure écrite). Une durée publiée sur le site, une durée déclarée et une durée appliquée différentes = anomalie bloquante.
- Données : la liste exacte, champ par champ, comparée à la source (schéma, formulaire, export de l'outil). Pas d'adresse IP déclarée « non conservée » si un journal la garde.
- Sécurité : seulement ce qui existe et se prouve (chiffrement en transit, contrôle d'accès, sauvegardes, journalisation, chiffrement du poste). « Non » seulement quand l'absence est établie ; une mention obligatoire inconnue se vérifie avant signature. Ne jamais écrire « chiffré de bout en bout » sans que ce soit vrai sur tout le trajet.
- Pour un prestataire qui ne communique pas une information (immatriculation, représentant) : écrire « non communiqué (pièce X) » plutôt que d'inventer.
- Cases trop petites : texte court qui reste vrai, renvoi à une pièce ; vérifier le rendu à l'écran et à l'impression (aucun texte coupé).
- Le formulaire porte le nom du représentant légal : c'est normal et requis.
- F214 et F113 : lire la décision visée en entier et vérifier que le traitement la respecte vraiment (durées, consentement, information) avant de signer.
- Technique de remplissage, rendu et signature : `catalogue-cndp.md` §6.1.

## 2 bis. Ce que la CNDP demande de corriger en pratique (relevé de décembre 2026)

Constat d'usage, pas un texte : le vérifier au jour du dépôt. L'anticiper évite un aller-retour.

- **Dénomination** : un nom court et courant, celui de la finalité (« Prospection commerciale », « Gestion des clients », « Gestion des courriers »), et non le nom d'un écran ou d'un lancement.
- **Finalité d'un F118** : une seule, simple, par prestataire (« Hébergement et stockage », « Sécurité des sites Web », « Mesure d'audience »), répétée à l'identique dans le formulaire et ses lignes de données.
- **Identité du prestataire** : remplir commune, activité, code, numéro d'identifiant, représentant légal et contact principal, à partir de registres et de sites officiels ; laisser vide ce qu'aucune source sûre ne donne.
- **N° du traitement de base**, tant qu'il n'est pas reçu : « En cours », dans la bonne colonne du F118. « N° Récépissé » répond à une déclaration (F211, F214) ; « N° Autorisation », à une demande d'autorisation (F112, F113).
- **Adresse IP** : la déclarer si le site ou un prestataire la traite.
- **Transfert** : joindre l'engagement sur la continuité juridique des mesures de protection (modèle de la CNDP, V3-20220216), un par prestataire, paraphé, cacheté et signé. Il oblige à notifier tout changement sous huit jours ouvrables.
- **Mention d'information** : partir du modèle de la CNDP.
- **Engagements** : un document par prestataire, **jamais un engagement groupé**. Chacun nomme le prestataire avec son adresse exacte de siège, le lieu de stockage et d'hébergement des données, et l'identifiant avec son type.
- **Lieu des données** : distinguer le stockage du siège. Écrire « données stockées et hébergées à <ville, pays> » puis, seulement si c'est vrai, « elles peuvent être envoyées au siège à <ville, pays> ou passer par lui ». La même formule partout.
- **Identifiant** : type exact selon le pays ou l'État du registre, numéro, juridiction ; jamais « Enregistrement » dans « Autre » ; jamais le registre d'un pays autre que celui que la CNDP demande (`identifier-les-prestataires.md` §3).
- **Finalité du traitement de base** (F211) : la même formule que sa dénomination, sans phrase descriptive.
- **Mention d'information** : adresse du siège et lieu de stockage détaillés pour chaque destinataire ; pour chacun, « Ce transfert a fait l'objet d'une demande d'autorisation auprès de la CNDP sous le numéro : … » (ou « déclaration ou autorisation » selon le cas), avec la place du numéro ; la publier à jour à réception.

## 2 ter. Messagerie et WhatsApp : deux dossiers à part

Une entreprise qui a des adresses e-mail ou un numéro WhatsApp reçoit des données qu'elle ne choisit pas : pièces jointes, photos, audio, vidéo. Faire un dossier par finalité, **générique pour toute l'activité** : ne pas le lier à un site ni à un lancement, pour ne pas avoir à le refaire.

| Canal | Finalité | Formulaire | À joindre |
|---|---|---|---|
| Adresses e-mail et courrier papier | Gestion des courriers | F113 ou F214 (délibération D-113-2020). F113 si un courrier peut contenir un numéro de CNIE ou une donnée sensible, ce qui est le cas d'une boîte ouverte au public (interprétation) | F118 de l'hébergeur de messagerie s'il est à l'étranger, engagement, mention d'information, pouvoir de signature |
| WhatsApp de l'entreprise : messages, audio, vidéo | Gestion des clients | F112 | F118 de l'éditeur, engagement, mention d'information, pouvoir de signature |

Avant de remplir, établir : les adresses et les numéros ; l'application (WhatsApp, WhatsApp Business ou API) ; les personnes et les appareils qui y ont accès ; les sauvegardes dans un nuage ; les copies ou redirections vers une autre messagerie (chacune est un destinataire) ; la durée de conservation réelle. Tant que la messagerie n'est pas couverte, un formulaire en ligne qui envoie des e-mails n'ouvre pas.
**Ce que les personnes envoient d'elles-mêmes.** Le contenu reçu ne se choisit pas : le déclarer franchement évite un dossier faux.
- Catégories : cocher celles qui peuvent arriver (identité, copie de pièce d'identité, numéro de CNIE, coordonnées, date de naissance, données sensibles), en écrivant qu'elles **ne sont pas demandées** et que la personne les envoie librement. Personnes concernées : clients, prospects, fournisseurs et tout expéditeur.
- Infractions, condamnations et mesures de sûreté : ne pas les déclarer pour une entreprise hors des catégories de l'art. 49 ; les supprimer à la lecture. Même règle pour un numéro de carte bancaire et pour la donnée sensible d'un tiers qui n'a pas donné son accord.
- Données sensibles : consentement exprès (loi, art. 21) ; la mention dit ce que la personne accepte en les envoyant. Position I, à inscrire dans `00-RISQUES.md`.
- Durée : pour un commerçant, dix ans à compter de leur date pour les correspondances reçues et les copies des correspondances envoyées (Code de commerce, loi 15-95, art. 26, version consolidée du 19/12/2019 lue le 29/12/2026 : à relire au jour du dépôt). Une donnée sensible se garde le temps utile seulement. La CNDP peut retenir moins : appliquer alors sa durée partout.
- Mention, réponses types et site : « Merci de ne pas nous envoyer de données sensibles », ni numéro de carte, mot de passe ou donnée d'une autre personne sans son accord.
- Politique de gestion des courriers : la délibération D-113-2020 la recommande sans l'imposer ; la joindre renforce le dossier, si l'entreprise l'applique vraiment.
- WhatsApp : pas d'usage avec les clients avant l'autorisation. Déclarer l'offre réellement utilisée ; passer de l'application à l'API demande de mettre à jour le F118.

## 3. Pièces

Pièces propres à un type de traitement (vidéosurveillance, RH, biométrie, banque, assurance, recherche…) : tableau officiel dans `catalogue-cndp.md` §2. Codes proposés pour les pièces communes (les reprendre dans le bordereau, les noms de fichiers et le suivi) :

| Code | Pièce | Quand | Ce qu'elle prouve |
|---|---|---|---|
| P1 | Copie de la pièce d'identité du représentant légal | sur demande, garder en interne | identité du signataire |
| P2 | Extrait du registre du commerce récent (moins de 3 mois de préférence) | requise pour une personne immatriculée ; sinon, le document équivalent selon la forme juridique | existence, représentant |
| P3 | Statuts, ou PV de nomination du représentant | si l'extrait ne suffit pas à établir le pouvoir de signer, ou si la CNDP le demande | pouvoir de signer |
| P4 | Délégation de pouvoir (`modeles.md` §10) | si le signataire n'est pas le représentant légal | pouvoir du signataire |
| I1 | Notice « données personnelles » publiée (PDF de la page entière, URL et date visibles), plus un extrait des passages utiles avec renvoi aux pages | toujours | information (art. 5) |
| I2 | Politique cookies | si cookies | information préalable (délibération D-939-2025) |
| I3 | Captures du bandeau cookies et de ses choix, en production | si cookies | consentement et possibilité de refuser |
| I4 | Textes exacts et captures du formulaire de collecte (toutes langues, ordinateur et mobile, cases non cochées par défaut) | si collecte en ligne | information, consentement, choix d'opposition offert avant la validation (décret, art. 43-44) |
| C1… | Accord de traitement (DPA), conditions, liste des sous-traitants, preuve d'acceptation, réponses écrites, pour chaque prestataire | sous-traitance, F118 | contrat (art. 23), garanties (art. 44, 3°, hors liste) |
| — | Preuve du consentement exprès au transfert | F118 fondé sur le consentement | base de l'art. 44, premier alinéa |
| R | Récépissé du traitement de base | F118 déposé après la déclaration | traitement approuvé |
| — | Récépissé d'une autorité étrangère | seulement si le destinataire est enregistré auprès d'une autorité du pays de destination | — |

Règles :
- Chaque pièce sert au moins un formulaire ; le bordereau dit lesquels.
- Pièces remises une seule fois pour tout le dépôt, même si plusieurs formulaires les citent.
- Noms de fichiers : `CODE-Sujet-AAAA-MM-JJ.pdf`, sans espace ni accent, date de la version ou de la capture.
- Propriétés des PDF préparés par l'entreprise : auteur = l'entreprise, métadonnées inutiles retirées sur la copie d'envoi. Un document de tiers, signé ou probant (extrait, accord, capture certifiée, certificat de contenu) se joint intact : ne rien retirer qui dissimule sa provenance. Le script `check_dossier.py` cherche les chaînes qu'on lui donne.
- Captures : production réelle, sans saisie de vraies données, date et URL visibles ; refaites si le site change avant le dépôt.
- Pièces internes (P1, présentations longues, documents sous confidentialité d'un prestataire) : rangées, listées dans le suivi, remises seulement sur demande. Un document sous accord de non-divulgation n'est ni joint ni reproduit : on peut montrer qu'il existe.

## 4. Bordereau

Une page : identité du responsable, liste des formulaires (traitement, formulaire, base légale), puis tableau « pièce → formulaires qu'elle justifie », nombre total de fichiers, voie de dépôt, demande d'accusé de réception et de numéro d'enregistrement. Modèle dans `modeles.md`.
