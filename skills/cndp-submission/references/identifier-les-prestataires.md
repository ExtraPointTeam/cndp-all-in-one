# Identifier chaque prestataire étranger : réunir les informations exactes dès le départ

But : avant de remplir un F118, un engagement ou une mention d'information, avoir pour chaque prestataire des informations **exactes, prouvées et datées**. La CNDP les contrôle : une identité approximative, un identifiant d'un autre pays ou un libellé vague entraîne une demande de rectification. Relevé d'usage (décembre 2026), à revérifier au jour du dépôt.

## 1. Fiche à remplir pour chaque prestataire

| Champ | Ce qu'il faut |
|---|---|
| Entité contractante | raison sociale exacte, celle de l'accord de traitement accepté (et non le nom commercial) |
| Siège | adresse complète : rue, numéro, ville, code postal, État ou province, pays |
| Stockage et hébergement | ville ou région et pays où les données sont réellement gardées, sauvegardes comprises |
| Siège et données | les données sont-elles envoyées au siège, ou passent-elles par lui ? (à écrire seulement si c'est le cas) |
| Identifiant | **type** (nom que lui donne le registre), **numéro**, registre, juridiction |
| Statut de l'entité | active, radiée, suspendue (tel que l'affiche le registre) |
| Dirigeant ou représentant, contact protection des données, contact principal | tels que publiés ; vide si aucune source sûre |
| Activité et code | activité publiée ou code officiel |
| Sources | adresse, date de consultation et capture, pour chaque champ |

Un champ sans source reste vide ou est signalé comme incertain : jamais de déduction présentée comme un fait.

## 2. Ordre de recherche

1. **Documents du prestataire** : accord de traitement, conditions, politique de confidentialité, mentions légales, pages « contact » et « about », liste des sous-traitants, page sur les régions de stockage, tableau de bord du compte (région choisie).
2. **Registres officiels du pays du siège**, puis les bases publiques qui renvoient à eux :
   - registre national des sociétés (registre de l'État ou de la province dans un pays fédéral) ;
   - base LEI mondiale (GLEIF) : raison sociale, adresse, autorité d'enregistrement et numéro ;
   - autorité boursière ou fiscale quand la société y publie ses documents (numéro d'employeur, activité, représentants) ;
   - registre d'une autorité de protection des données, pour le délégué.
3. **Recoupements** : annuaires commerciaux, fiches d'entreprise, résumés de moteurs de recherche. Ils donnent des pistes, jamais la preuve.
4. **Écrit au prestataire** pour les seuls trous (`ecrire-aux-prestataires.md`). Demander d'emblée, dans le même message : entité contractante, adresse du siège, type et numéro d'identifiant avec registre et juridiction dans le pays du siège, lieux de stockage et d'accès.

Une piste apportée par l'utilisateur (capture, lien) se vérifie avant d'être écartée.

## 3. Règles sur l'identifiant

- Le pays du registre est celui du siège déclaré. Ne pas remplacer par le registre d'une société mère ou d'une filiale d'un autre pays sans le dire ; si la CNDP demande le registre d'un pays précis, chercher celui-là.
- Écrire le **type exact** tel que le registre le nomme (par exemple « File Number » dans un État, « Entity Number » dans un autre, « UEN » à Singapour, « EIN » pour le numéro fiscal fédéral américain). Deux États d'un même pays n'emploient pas le même libellé.
- Dans la case « Autre » d'un formulaire : le nom du registre ou de l'identifiant, **jamais** « Enregistrement » ni un libellé générique.
- La juridiction est celle qui a délivré le numéro (État, province, pays) ; un identifiant fiscal national n'a pas de juridiction d'État.
- Contrôler le statut et l'homonymie : une société au nom proche, radiée, à une autre adresse, sans lien établi, se rejette, avec la raison au registre des décisions.
- **Société liée** (société mère, filiale, ancienne entité) : n'utiliser son numéro que si le lien est prouvé (publication du prestataire **et** adresse ou dirigeant concordant dans un dépôt au registre). Nommer alors la société titulaire à côté du numéro, partout, et dire son statut s'il n'est pas actif. C'est une solution de repli : la signaler au signataire comme risque.
- Aucun numéro trouvé : l'écrire (« non communiqué, pièce X ») plutôt que d'inventer.

## 4. Si le prestataire refuse ou se tait

1. Garder le fil complet (date, numéro de ticket), sans les jetons d'accès des liens de pièces jointes, et capturer les pages publiques et les fiches de registre consultées, datées.
2. Proposer à l'utilisateur un **message de notification** (modèle `ecrire-aux-prestataires.md` §7.5) : ce qui a été demandé et répondu, ce qui a été vérifié et où, ce qui sera déclaré à la CNDP, deux réponses possibles (confirmer ou corriger), une échéance. Rien de faux ; le silence n'est jamais présenté comme une confirmation.
3. L'utilisateur l'envoie, ou autorise expressément cet envoi.
4. Dire à l'utilisateur la limite : ce message prouve la diligence, il ne transfère pas la responsabilité de la déclaration. Avant la signature, attendre l'échéance si un autre numéro changerait les documents.
