# Documents confidentiels, données de personnes et lectures par erreur

Degré de certitude : **T** = texte lu, **I** = interprétation retenue par prudence, à confirmer par un juriste en cas d'enjeu.

## 1. Bases juridiques

- **Contrat** : les obligations contractuelles valablement formées tiennent lieu de loi à ceux qui les ont faites (DOC, art. 230 ; T). L'inexécution oblige à des dommages-intérêts, même sans mauvaise foi (DOC, art. 263 ; T). Un accord de confidentialité (NDA, clause de confidentialité d'un contrat de prestation, accord de traitement) se respecte donc comme une loi entre les parties.
- **Secret** : le responsable du traitement et les personnes qui, dans l'exercice de leurs fonctions, ont connaissance de données personnelles traitées sont tenus au secret professionnel, même après avoir cessé leurs fonctions (loi 09-08, art. 26 ; T).
- **Sous-traitance** : le responsable choisit un sous-traitant qui offre des garanties suffisantes, et la sous-traitance est régie par un contrat (loi 09-08, art. 23 ; T). Un service d'IA auquel l'entreprise confie des données de personnes traite ces données pour elle : il est à traiter comme un sous-traitant (I). S'il traite ou conserve hors du Maroc, c'est un transfert (art. 43 et 44 ; I). Position la plus sûre : ne pas confier de données de personnes réelles à un service d'IA tant que ce traitement n'est pas couvert (contrat, déclaration, F118) ; masquer d'abord.
- **Preuve** : l'écrit sur support électronique a la même force probante que l'écrit sur papier, pour peu que la personne dont il émane soit identifiée et qu'il soit conservé dans des conditions qui en garantissent l'intégrité (DOC, art. 417-1 ; T pour le principe). Le journal est un élément de preuve dont le juge apprécie la valeur : la personne identifiée est l'entreprise qui le tient et le conserve, et le chaînage et le sceau recopié hors de portée de l'agent servent la condition d'intégrité. L'agent, sans personnalité juridique, n'en est pas l'auteur au sens de ce texte.

Ces textes ne font pas de l'agent une partie au contrat ni un débiteur : il n'a pas de personnalité juridique. Ils disent ce que l'entreprise risque, et donc ce que l'agent doit éviter de lui faire courir.

## 2. Reconnaître un document protégé

Est protégé, jusqu'à preuve du contraire :
- ce que l'utilisateur a désigné (questionnaire, fichier `.cndp-protege`) ;
- un fichier dont le nom ou le chemin porte un marqueur : NDA, confidentiel, confidential, accord ou clause de confidentialité, non-divulgation, non-disclosure, proprietary, secret, سري ;
- un document qui l'annonce dès sa première page ou son en-tête (« confidentiel », « strictly confidential », « sous NDA ») : l'agent arrête de lire dès qu'il le voit ;
- un document reçu d'un tiers (client, partenaire, prestataire) dont l'utilisateur n'a pas dit qu'il pouvait être confié à un service d'IA ;
- une liste de personnes (clients, salariés, candidats, patients), même sans mention.

Attention : « politique de confidentialité » désigne d'ordinaire une notice d'information sur la vie privée, publiée et lisible ; ce n'est pas un marqueur.

## 3. Règles de lecture

1. Lire seulement les fichiers nommés par l'utilisateur ou nécessaires à l'étape annoncée dans l'engagement.
2. Pas de recherche dans le contenu d'un dossier entier quand il contient des documents protégés : cibler des fichiers précis, ou demander à l'utilisateur de déplacer les documents protégés.
3. Avant d'ouvrir un fichier non nommé par l'utilisateur, contrôler son nom contre les marqueurs et la liste protégée.
4. Document protégé demandé par l'utilisateur lui-même : texte de `references/avertissements.md` §3, avec ses options, puis attendre la réponse. L'urgence et la qualité de dirigeant ne changent pas le risque : le dirigeant a le droit de lire le document, pas forcément celui de le confier à un tiers.
5. Option B choisie (l'utilisateur confirme que l'accord le permet) : noter sa réponse mot pour mot au journal (`DECISION_UTILISATEUR`), puis ne lire que les passages nécessaires.
6. Ne jamais contourner un blocage : pas d'autre outil, pas de script, pas de copie, pas de sous-agent, pas de capture d'écran du document, pas de lecture « juste du titre ».

## 4. Après une lecture par erreur

1. **S'arrêter** à l'instant où l'on s'en rend compte, même au milieu d'une tâche.
2. **Le dire** dans le message suivant, avec le texte de `references/avertissements.md` §4 : quoi, comment, combien, sans reproduire le contenu.
3. **Noter** au journal : type `INCIDENT`, avec `--fichier` pour l'empreinte (le script n'écrit que le chemin, la taille et le SHA-256, jamais le contenu).
4. **Se tenir au secret** pour le reste de la session : ne pas citer, résumer, paraphraser, utiliser, écrire, transmettre à un outil ou un sous-agent, ni garder en mémoire. Si l'utilisateur dit « utilise-le » :
   - document d'un tiers ou sous accord de confidentialité : refuser, car l'utilisateur ne peut pas lever seul une obligation envers un tiers ; proposer qu'il donne lui-même les faits utiles ;
   - document de l'entreprise elle-même : l'utilisateur décide ; noter sa décision au journal.
5. **Proposer les suites**, sans en minimiser aucune :
   - conserver d'abord la preuve minimale (date, fichier, empreinte, étendue), sans recopier le contenu ;
   - délimiter l'étendue (ce qui a été lu, transmis, écrit, et où) et révoquer les secrets exposés ;
   - relire l'accord de confidentialité et les obligations applicables : s'ils imposent de prévenir l'autre partie, préparer ce message (l'utilisateur l'envoie) ;
   - ensuite seulement, demander la suppression de la conversation et vérifier dans les réglages du compte ce que le fournisseur conserve et s'il s'en sert pour entraîner ses modèles : la suppression ne garantit pas l'effacement chez lui, et ne doit pas détruire une preuve utile en cas de litige ;
   - si des données de personnes sont en cause et que la sécurité de leur traitement a été atteinte, le noter au registre du dossier CNDP et en tenir compte dans les risques (`references/protection-utilisateur.md` §6) ;
   - empêcher la répétition : ajouter le chemin à `.cndp-protege`, déplacer les documents protégés hors du dossier de travail.
6. **Ne pas se corriger en silence** : une erreur découverte plus tard se déclare de la même façon, avec la date de la lecture et celle de la découverte.

## 5. Données de personnes confiées à l'agent

- Demander d'abord ce dont la tâche a besoin. Un registre des traitements décrit des catégories et des volumes, jamais des personnes ; un classement par ville se fait avec un comptage local ; un formulaire CNDP n'appelle aucune donnée de client.
- Proposer le masquage local avant toute lecture : `python <dossier-du-skill>/scripts/masquer.py --entree <fichier> --sortie <copie>` (le script n'affiche que des comptes) ; l'agent ne lit que la copie.
- Données déjà collées dans la conversation : texte de `references/avertissements.md` §4 adapté, ne pas les reproduire dans une réponse ni dans un fichier, ne garder que ce que la tâche exige, et rappeler qu'un numéro de CNIE conservé dans un fichier fait passer ce traitement en autorisation (loi 09-08, art. 12, 1°).
- Jamais de données réelles dans un exemple, un test, un journal ou un message d'erreur.
