# Modèles : dossier de travail, registre, suivi, courriels

Le dossier de travail est privé : hors du dépôt de code et des dossiers synchronisés ou partagés, accès limité aux personnes chargées du dossier, durée de conservation décidée ; en cas de litige ou de contrôle, ne rien effacer.

Adapter les noms à la langue de l'utilisateur. Remplacer chaque `<…>`. Ne laisser aucune balise `<…>` dans un document envoyé.

## 1. Arborescence du dossier de travail

```
<dossier de travail>/
├── 00-REGISTRE-DECISIONS.md      mémoire du dossier : chaque décision, datée, motivée
├── 00-SUIVI.md                   état, ce qui manque, prochaines actions, délais
├── 00-JOURNAL.md                 chaque action : date, outil, ce qui a été fait, preuve
├── 00-VALIDATION-FAITS.md        faits déclarés validés par le signataire avant signature
├── 00-RISQUES.md                 risques restants, mesure prise, décision de l'utilisateur
├── 00-BORDEREAU.pdf              (au moment du dépôt)
├── manifeste-depot.json          liste des courriels et pièces, pour le contrôle
├── 01-Formulaires/               formulaires à envoyer : version finale, puis seulement sa version signée (suffixe -signe), la non signée passant dans 04-Interne/
├── 02-Courriels/                 un fichier texte par courriel (prestataires, CNDP)
├── 03-Pieces/                    pièces à remettre, nommées CODE-Sujet-AAAA-MM-JJ.pdf
├── 04-Interne/                   pièces gardées (identité, confidentiel), captures sources, formulaires modifiables
└── 05-Textes/                    loi, décret, délibérations
    ├── 00-SOURCES.md             registre : texte, article, adresse exacte, dates de publication, d'effet et de contrôle, statut, SHA-256
    └── Formulaires-vierges/      formulaires officiels téléchargés (modes A et B), jamais remplis ici
```

Expliquer à l'utilisateur à quoi sert chaque élément la première fois.

## 2. Registre des décisions (00-REGISTRE-DECISIONS.md)

```markdown
# Registre des décisions — dossier CNDP de <raison sociale>

Règle : une décision nouvelle s'ajoute, datée. Une décision close ne se réécrit pas : on ajoute « remplacée le <date> par D-<n> ».
Statuts : DU (décidée par l'utilisateur), DA (décidée par l'agent sur un point de droit ou mineur, motivée), V (vérification faite).
Certitude : T (texte explicite), P (pratique publiée par la CNDP, date du relevé), I (interprétation défendable : raison écrite ; si elle touche le régime, une donnée sensible ou un transfert, elle va aussi dans 00-RISQUES.md).

| N° | Date | Statut | Certitude | Décision | Raison et textes | Remplacée par |
|---|---|---|---|---|---|---|
| D-0 | <AAAA-MM-JJ> | DU | — | Qualité de l'utilisateur : <A/B/C> ; engagements de la Phase 0 acceptés | <message ou mandat, pièce> | |
| D-1 | <AAAA-MM-JJ> | DA | T | Traitement « <nom> » : déclaration F211 | Aucune donnée de l'art. 12, 1° ; art. 12, 2° et 15 | |
| D-2 | <AAAA-MM-JJ> | DA | T + P | <prestataire> : sous-traitant hors liste, F118 sur garanties | Hébergement <pays> ; art. 43-44, 3° ; demande simultanée (F211) ; DPA public | |
| D-3 | <AAAA-MM-JJ> | DA | I | <registraire> : aucun document | Ne reçoit aucune donnée du traitement | |
| V-1 | <AAAA-MM-JJ> | V | — | Textes et formulaires vérifiés (mode <A/B/C>) | cndp.ma, sgg.gov.ma ; fichiers, adresses, versions : <…> | |
```

## 3. Suivi (00-SUIVI.md)

```markdown
# Suivi — dossier CNDP de <raison sociale>
État au <date et heure>. <Une phrase : prêt / non prêt et pourquoi.>

## Traitements et formulaires
| # | Traitement (nom exact) | Formulaire | Pièces | État |

## Pièces
| Code | Fichier | Source et date | Remise / interne |

## Prestataires
| Prestataire | Rôle | Pays | Base | Pièce | Écrit demandé (date, canal, n° de ticket) | Questions ouvertes → ce qui est déclaré à la place |

## Reste à faire
1. <action> — <qui> — <pour quand>

## Dépôt et délais
Voie : <…> ; accusé reçu le <…> ; récépissés : <…> ; échéance art. 28 : <…>
```

## 4. Journal (00-JOURNAL.md)

```markdown
| N° | Date, heure (fuseau) | Outil ou lieu | Action | Résultat vérifié et preuve |
```

Un numéro par action, jamais réutilisé. Écrire ce qui a été vérifié, pas ce qui était prévu.

## 5. Bordereau (contenu)

```
BORDEREAU DE DÉPÔT — <raison sociale>, RC <n°> (<tribunal>), <adresse>
Représentant légal : <nom>, <fonction>
Dépôt du <date>, par <voie> ; <N> fichiers.

Formulaires
1. F211 — « <nom du traitement> » — loi 09-08, art. 12 et 15
2. F118-A — transfert vers <destinataire> (<pays>) — art. 43 et 44, dépôt simultané avec 1
…

Pièces (remises une fois pour l'ensemble)
| Code | Pièce | Justifie |
| P2 | Extrait du RC du <date> | 1 à N |
…

Merci de nous adresser l'accusé de réception et le numéro d'enregistrement par la même voie.
```

## 6. Courriel de dépôt (un fichier par courriel dans 02-Courriels/)

```
À ENVOYER PAR <qui>, après signature des formulaires. Non envoyé.
Destinataires : notification@cndp.ma ; contact@cndp.ma ; fo-cndp@cndp.ma ; qualite-gestion-notification@cndp.ma (un seul message adressé aux quatre ; adresses à revérifier le jour de l'envoi : `depot-et-suivi.md` §1)
Expéditeur : <adresse de l'entreprise>
Copie : <adresse de contrôle de l'envoi, choisie par l'utilisateur>
Pièces jointes (<n> fichiers, <taille> Mo, ~<taille encodée> Mo encodés) :
  - <fichier> (<taille>)
Après l'envoi : vérifier « Envoyés », puis la boîte de copie et la boîte de réception pendant dix minutes.

Objet : Dépôt (<i>/<N>) — déclarations et demandes d'autorisation de transfert — <raison sociale> (RC <n°>)

Madame, Monsieur,

Conformément à l'article 24 du décret n° 2-09-165, <raison sociale> dépose par voie électronique <les déclarations et demandes listées au bordereau ci-joint>. Ce dossier est transmis en <N> courriels envoyés à la suite ; celui-ci est le <i>/<N> et contient : <liste courte>. Ce message est adressé aussi à contact@cndp.ma, fo-cndp@cndp.ma et qualite-gestion-notification@cndp.ma, par précaution : il s'agit d'un seul et même dépôt.

<Dans le 1/N seulement :> Nous vous remercions de bien vouloir nous adresser l'accusé de réception du dépôt et son numéro d'enregistrement par retour de courriel.

Nous restons à votre disposition pour toute pièce complémentaire.

<Nom>, <fonction>
<Raison sociale> — <adresse> — <téléphone>
```

## 7. Messages aux prestataires

Modèles (premier message, relance, dernier message à choix, prestataire marocain) et méthode : `ecrire-aux-prestataires.md` §7. Seulement si `prestataires-et-transferts.md` §3 justifie un écrit.

## 8. Validation des faits (00-VALIDATION-FAITS.md)

```markdown
# Validation des faits déclarés — dossier CNDP de <raison sociale>
À relire par le signataire avant toute signature. Il atteste sur chaque formulaire que les informations sont « complètes et exactes » : chaque ligne ci-dessous est ce qu'il atteste.
Répondre pour chaque ligne : OK, ou la correction. Un doute = ne pas signer, le dire.

| # | Formulaire, section | Fait déclaré | Preuve | Certitude | Validation |
|---|---|---|---|---|---|
| 1 | F211, I | Responsable : <raison sociale>, RC <n°>, <adresse> | P2 | T | |
| 2 | F211, V | Données : <liste exacte> | schéma <fichier>, capture I4 | T | |
| 3 | F211, V | Durée de conservation : <durée> | code de purge <fichier> | T | |
| 4 | F118-A, II | Destinataire : <entité>, <pays> | C1 | T | |
| 5 | F211, IX | Mesures de sécurité : <liste> ; le reste déclaré « Non » | <preuves> | T | |

Validé par <nom, fonction>, le <date>, par <message / signature de cette fiche>.
```

## 9. Risques restants (00-RISQUES.md)

```markdown
# Risques restants — dossier CNDP de <raison sociale>
| # | Risque | Texte et sanction | Probabilité | Mesure prise | Ce qui reste | Décision de l'utilisateur |
|---|---|---|---|---|---|---|
| R-1 | Formulaire modifié depuis le relevé (mode C) | dossier incomplet, rejet (mention du F214) | faible | dossier « NON PRÊT » | vérification en ligne | à lever avant signature |
| R-2 | Réponse du prestataire <X> manquante | art. 44, 3° : garanties appréciées par la CNDP | moyenne | DPA public joint, pays confirmés et possibles désignés | demande de complément possible | |
| R-3 | Position I : <sujet> | <articles> | <…> | <raison écrite au registre D-n> | <…> | <option prudente retenue / question posée à la CNDP / risque accepté> |
```

Une non-conformité bloquante (fait faux, traitement interdit ou non couvert, mention obligatoire inconnue) ne figure pas ici comme un risque à accepter : elle se corrige avant signature.

## 10. Délégation de pouvoir de signature (si le signataire n'est pas le représentant légal)

```
DÉLÉGATION DE POUVOIR

Je soussigné(e) <nom>, <fonction> de <raison sociale>, <forme>, au capital de <montant>, RC <n°> (<tribunal>), dont le siège est à <adresse>, agissant en qualité de représentant légal,

donne délégation à <nom>, <fonction> au sein de la société,

pour signer au nom de la société les déclarations, demandes d'autorisation et demandes de transfert déposées auprès de la Commission nationale de contrôle de la protection des données à caractère personnel au titre de la loi n° 09-08, ainsi que les pièces et courriers qui s'y rattachent, et pour en assurer le suivi.

Cette délégation vaut <jusqu'au <date> / jusqu'à révocation écrite>.

Fait à <ville>, le <date>.
Signature et cachet du représentant légal          Signature du délégataire, « bon pour acceptation »
```

Vérifier dans les statuts que le représentant légal peut déléguer ce pouvoir ; à défaut, il signe lui-même.
