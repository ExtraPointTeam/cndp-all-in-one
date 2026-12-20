# Périmètre déclaré à la CNDP — format commun

Ce fichier est identique dans `cndp-submission` et `cndp-code-guard`. Le premier produit le périmètre à la fin d'un dossier ; le second s'en sert pour garder le code dans ce qui a été déclaré.

Deux fichiers, à la racine du dépôt de code (ou à l'endroit que l'utilisateur choisit) :

- `cndp-perimetre.json` : la version lue par les outils ;
- `PERIMETRE-DECLARE-CNDP.md` : la même chose en clair, pour les développeurs et pour l'agent de codage.

Le JSON fait foi. Le Markdown est régénéré à partir de lui, jamais modifié à part.

## 1. Règles

1. Le périmètre décrit **ce qui a été déposé**, pas ce qu'on aimerait faire. Une donnée, un destinataire ou un pays n'y entre qu'avec la référence du dépôt qui le couvre.
2. Il est mis à jour à chaque événement : dépôt, accusé, récépissé, autorisation, refus, demande de modification. Le champ `verifie_le` porte la date de la dernière mise à jour.
3. Il ne contient **aucune donnée personnelle** : pas de nom de client, pas de nom de salarié, pas d'adresse de personne. Le nom du responsable du traitement est celui de l'entreprise.
4. Une fonction du code n'est **active** que si tous les traitements, destinataires et transferts qu'elle utilise ont le statut `recepisse` ou `autorise`. Sinon elle est codée derrière une porte fermée (voir `cndp-code-guard`).

## 2. Statuts

| Statut | Sens | Ce que le code peut faire |
|---|---|---|
| `a_deposer` | décidé, pas encore envoyé | coder derrière une porte fermée |
| `depose` | envoyé, accusé reçu ou attendu | coder derrière une porte fermée |
| `complement_demande` | la CNDP a demandé un complément | coder derrière une porte fermée |
| `recepisse` | récépissé de déclaration reçu (F211, F214) | activer |
| `dispense` | aucune formalité requise par un texte, motivée dans `derogation` | activer |
| `autorise` | autorisation reçue (F112, F113, F118) | activer |
| `refuse` | refus de la CNDP | rien : retirer ou ne pas livrer |
| `retire` | traitement supprimé ou abandonné | rien : retirer le code |

Pour un transfert (F118), seul `autorise` permet d'envoyer des données au destinataire. C'est la règle retenue par `cndp-submission` (Phase 9) : aucun transfert avant la réponse de la CNDP.

## 3. Catégories de données (codes)

| Code | Contenu | Régime à retenir |
|---|---|---|
| `identite` | nom, prénom, civilité, identifiant de compte | déclaration |
| `contact_email` | adresse électronique | déclaration |
| `contact_telephone` | numéro de téléphone | déclaration |
| `adresse_postale` | adresse, ville, code postal | déclaration |
| `date_naissance` | date de naissance, âge | déclaration |
| `cnie` | numéro de la carte nationale d'identité électronique, copie de la carte | **autorisation** (loi 09-08, art. 12, 1°) |
| `passeport` | numéro ou copie de passeport, titre de séjour | déclaration, à justifier |
| `photo` | photo de la personne, avatar réel | déclaration |
| `video_surveillance` | images de caméras | déclaration (délibération-modèle) |
| `voix` | enregistrement de la voix, appels | déclaration |
| `geolocalisation` | position GPS, adresse IP géolocalisée | déclaration |
| `donnees_connexion` | adresse IP, journaux, identifiant d'appareil | déclaration |
| `cookies_traceurs` | cookies, pixels, SDK de mesure ou de publicité | déclaration (délibération cookies), avec consentement |
| `paiement` | carte, RIB, IBAN, historique de paiement | déclaration |
| `vie_professionnelle` | poste, employeur, CV, salaire | déclaration |
| `contenu_messages` | messages, tickets, pièces envoyées par la personne | déclaration |
| `sante` | santé, handicap, données médicales | **autorisation** (art. 21), sauf la déclaration de l'art. 22 : médecine préventive, diagnostic, soins ou gestion des services de santé par un praticien ou une personne tenus au secret ; ou sélection des personnes pouvant bénéficier d'un droit, d'une prestation ou d'un contrat sans en être exclues par un texte |
| `genetique` | données génétiques | **autorisation** |
| `biometrie` | empreinte, gabarit facial, reconnaissance vocale | **autorisation** : F112 selon les délibérations de la CNDP (contrôle d'accès biométrique, reconnaissance faciale) |
| `origine_ethnique` | origine raciale ou ethnique | **autorisation** (donnée sensible) |
| `opinions_politiques` | opinions politiques | **autorisation** (donnée sensible) |
| `convictions_religieuses` | convictions religieuses ou philosophiques | **autorisation** (donnée sensible) |
| `appartenance_syndicale` | appartenance syndicale | **autorisation** (donnée sensible) |
| `infractions` | infractions, condamnations, casier judiciaire | **interdit** à une entreprise privée hors des catégories de l'art. 49 (puni par l'art. 57, al. 2) |

Une catégorie absente de cette liste s'écrit en texte dans `donnees` et se signale à l'utilisateur.

## 4. Schéma du JSON

```json
{
  "version": 1,
  "responsable": "Raison sociale de l'entreprise",
  "verifie_le": "2026-12-20",
  "traitements": [
    {
      "id": "T1",
      "nom": "Gestion des comptes clients",
      "formulaire": "F211",
      "statut": "recepisse",
      "reference": "référence du récépissé (vide tant qu'il n'est pas reçu, statut a_deposer ou depose)",
      "finalites": ["Création et gestion du compte client"],
      "personnes": ["clients"],
      "categories": ["identite", "contact_email"],
      "donnees": ["nom", "prénom", "adresse électronique"],
      "destinataires": [
        {
          "nom": "Hébergeur de la base de données",
          "pays": "FR",
          "role": "sous-traitant",
          "hotes": ["*.exemple-hebergeur.net"]
        }
      ],
      "transferts": [
        { "destinataire": "Hébergeur de la base de données", "pays": "FR", "formulaire": "F118", "statut": "autorise", "reference": "référence de l'autorisation de transfert" }
      ],
      "conservation": "3 ans après la clôture du compte",
      "mesures_securite": ["chiffrement en transit", "accès par rôle"],
      "chemins": ["src/comptes"]
    }
  ],
  "hotes_ignores": ["*.exemple-entreprise.ma"]
}
```

Champs :

- `pays` : code ISO à deux lettres ; `MA` pour le Maroc (pas de F118).
- `role` : `sous-traitant`, `destinataire` ou `autre` (il ne reçoit aucune donnée du traitement : champ `justification` obligatoire et aucun `hotes` ; `cndp-submission`, Phase 4).
- `hotes` : noms d'hôte que le code contacte pour ce destinataire, avec `*.` pour les sous-domaines. C'est ce qui permet à l'outil de relier un appel réseau du code à une ligne déclarée.
- `transferts` : un par couple destinataire et pays hors du Maroc.
- `chemins` (facultatif) : dossiers ou fichiers du code qui relèvent de ce traitement ; sans lui, une donnée déclarée pour un autre traitement est signalée à vérifier.
- `derogation` : `{"fondement": "art. …", "justification": "…"}`, exigé pour une donnée sensible sous déclaration et pour le statut `dispense` ; l'outil ne vérifie pas que les conditions sont remplies.
- Une déclaration (F211, F214) ne prend pas le statut `autorise`, ni une autorisation le statut `recepisse` ; les deux statuts exigent `reference`. Aucune adresse électronique dans le périmètre.
- `hotes_ignores` : hôtes de l'entreprise elle-même ou qui ne reçoivent aucune donnée personnelle (documentation, schémas XML). L'outil ne les signale pas. C'est le seul champ qui change sans dépôt : sur l'accord exprès de l'utilisateur, noté au journal du code avec le motif.

## 5. Le Markdown

`PERIMETRE-DECLARE-CNDP.md` reprend, pour chaque traitement : nom, formulaire, statut, référence, finalités, personnes, données, destinataires et pays, transferts et leur statut, conservation. Il commence par ces lignes, que l'agent de codage doit lire :

```
Ce fichier décrit ce que l'entreprise a déclaré à la CNDP. Tout code qui collecte,
stocke, affiche, transmet ou journalise une donnée personnelle doit rester dans ce
périmètre. Une donnée, un destinataire, un pays ou une finalité absents d'ici : on
s'arrête et on le signale avant de coder. Statut autre que « recepisse » ou
« autorise » : la fonction est codée derrière une porte fermée, et son ouverture est
un acte de l'opérateur.
```
