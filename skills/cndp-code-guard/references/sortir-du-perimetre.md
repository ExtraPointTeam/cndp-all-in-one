# Sortir du périmètre : ce que dit le droit marocain

À lire dès qu'une demande de code ajoute une donnée, une finalité, un destinataire, un pays ou un traceur absents du périmètre déclaré. Les règles viennent de la loi n° 09-08 et du décret n° 2-09-165, tels que les relit `cndp-submission` (`references/cadre-juridique.md`). Vérifier sur cndp.ma qu'aucun texte n'a changé avant de s'appuyer sur ce fichier pour un dépôt.

## 1. Règle de base

- Un traitement se déclare ou s'autorise **avant** sa mise en œuvre (loi, art. 12). Ce qui n'est pas couvert par un récépissé ou une autorisation ne s'active pas.
- Toute modification d'un traitement déclaré se porte **sans délai** à la connaissance de la CNDP (loi, art. 15), par une nouvelle demande si elle touche les mentions du dossier (décret, art. 27).
- Un changement des mentions d'un transfert à l'étranger (F118) se déclare sous **huit jours ouvrables** (décret, art. 49).
- Coder n'est pas traiter : on peut écrire, tester et livrer le code d'une fonction pas encore couverte, **porte fermée**. C'est l'activation sur des données réelles qui constitue le traitement.

## 2. Quel dépôt pour quel changement

| Changement demandé dans le code | Dépôt à préparer (avec `cndp-submission`) |
|---|---|
| Nouvelle donnée ordinaire (téléphone, date de naissance, adresse) dans un traitement existant | demande de modification du traitement (nouvelle demande, décret art. 27), et d'abord : la donnée est-elle nécessaire (loi, art. 3) ? |
| Numéro ou copie de la CNIE | autorisation préalable (F112, loi art. 12, 1°), ou ne pas lire ni conserver le numéro |
| Santé, génétique, origine, opinions politiques, convictions religieuses, appartenance syndicale | autorisation préalable (F112, art. 12, 1° et art. 21) et consentement exprès, faute de quoi l'art. 57, al. 1 s'applique. Santé : simple déclaration par dérogation (art. 22) quand le traitement sert la médecine préventive, le diagnostic ou les soins et qu'il est fait par un praticien tenu au secret ; à défaut de ces conditions, F112 |
| Biométrie (empreinte, reconnaissance faciale) | autorisation (F112) selon les délibérations de la CNDP |
| Infractions, condamnations, casier judiciaire | interdit à une entreprise privée hors des catégories de l'art. 49 (puni par l'art. 57, al. 2) : ne pas coder |
| Nouvelle finalité (mesure d'audience, prospection, profilage) | nouveau traitement : déclaration (F211, ou F214 si une délibération-modèle est respectée en entier) ; profilage : autorisation préalable (art. 12, et délibérations D-939-2025 et D-940-2025, qui l'excluent de la déclaration simplifiée) |
| Cookies, pixels, SDK de mesure ou de publicité | traitement « Gestion des cookies pour le site web … » (délibération D-939-2025) : information avant le premier dépôt, consentement avant tout cookie non strictement nécessaire (position retenue par `cndp-submission`), six mois au plus |
| Nouveau prestataire qui reçoit ou voit des données (hébergeur, CDN, envoi de courriels, suivi d'erreurs, support, paiement) | modification du traitement (destinataire) ; s'il est à l'étranger ou y accède : un F118, et aucun transfert avant la réponse de la CNDP |
| Prestataire existant qui change de pays ou de région d'hébergement | modification du F118 sous huit jours ouvrables (décret, art. 49) |
| Durée de conservation plus longue | modification du traitement ; la durée doit rester nécessaire à la finalité (loi, art. 3) |
| Suppression d'une donnée, d'un prestataire ou d'un traitement | à porter sans délai à la CNDP (art. 15) ; c'est une bonne nouvelle, mais elle se déclare aussi |

## 3. Ne pas importer de règles étrangères

Le droit applicable est la loi 09-08 et les délibérations de la CNDP. Ne pas transposer une règle de l'Union européenne ou d'une autorité étrangère (par exemple une exemption de consentement admise en France pour certains outils de mesure d'audience, ou la notion de « base légale » du RGPD appliquée telle quelle). Si une exemption est invoquée, citer la délibération marocaine qui la prévoit ; à défaut, il n'y en a pas. Un outil auto-hébergé au Maroc évite le transfert, pas la déclaration.

## 4. Sanctions à rappeler à l'utilisateur quand il insiste

- Traitement sans déclaration ou sans autorisation : loi, art. 52 (amende de 10 000 à 100 000 DH).
- Données sensibles sans consentement exprès, données d'infractions : art. 57 (3 mois à 1 an et 50 000 à 300 000 DH).
- Transfert à l'étranger contraire aux art. 43 et 44 : art. 60 (3 mois à 1 an et 20 000 à 200 000 DH).
- Personne morale : amendes portées au double, sans préjudice des peines des dirigeants (art. 64).

Vérifier ces montants dans `cndp-submission` (`references/cadre-juridique.md` §9) avant de les citer dans un document.
