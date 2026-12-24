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
| Santé, génétique, origine, opinions politiques, convictions religieuses, appartenance syndicale | autorisation préalable (F112, art. 12, 1° et art. 21), accordée au vu du consentement exprès, de l'obligation légale ou statutaire du responsable, ou dans les autres cas de l'art. 21 (intérêts vitaux, données manifestement rendues publiques, droit en justice) ; le consentement seul ne suffit jamais à activer, et l'art. 57 punit le traitement irrégulier. Santé : simple déclaration (art. 22) quand la seule finalité est la médecine préventive, le diagnostic, les soins ou la gestion des services de santé par un praticien ou une personne tenus au secret, ou la sélection des bénéficiaires d'un droit, d'une prestation ou d'un contrat non exclus par un texte |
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

Liste officielle de la CNDP (loi 09-08, art. 51 à 65), relue le 24/12/2026. Les peines d'emprisonnement s'appliquent avec l'amende ou l'une des deux seulement. Elles s'ajoutent à la responsabilité civile envers les personnes qui ont subi un dommage. Le texte de chaque article est dans `cndp-submission` (`references/cadre-juridique.md` §9), s'il est installé.

| Ce que le code ou la demande ferait | Article | Peine |
|---|---|---|
| Traiter sans déclaration ni autorisation, ou continuer malgré le retrait du récépissé ou de l'autorisation | 52 | amende de 10 000 à 100 000 DH |
| Refuser ou ignorer un droit d'accès, de rectification ou d'opposition | 53 | 20 000 à 200 000 DH par infraction |
| Collecter de façon déloyale ou illicite, ou utiliser les données à d'autres fins que celles déclarées | 54 | 3 mois à 1 an et 20 000 à 200 000 DH |
| Conserver au-delà de la durée déclarée, ou traiter à d'autres fins des données ainsi conservées | 55 | 3 mois à 1 an et 20 000 à 200 000 DH |
| Traiter sans le consentement de la personne | 56 | 3 mois à 1 an et 20 000 à 200 000 DH |
| Traiter des données sensibles sans consentement exprès, ou des données d'infractions, de condamnations ou de mesures de sûreté | 57 | 3 mois à 1 an et 50 000 à 300 000 DH |
| Ne pas mettre en œuvre les mesures de sécurité des art. 23 et 24 | 58 | 3 mois à 1 an et 20 000 à 200 000 DH |
| Poursuivre un traitement malgré une opposition légitime, ou prospecter malgré l'opposition (art. 9) ou par voie électronique sans le consentement exigé (art. 10) | 59 | 3 mois à 1 an et 20 000 à 200 000 DH |
| Transférer à l'étranger en violation des art. 43 et 44 | 60 | 3 mois à 1 an et 20 000 à 200 000 DH |
| Causer ou faciliter, même par négligence, un usage abusif des données ou leur remise à des tiers non habilités (responsable, sous-traitant, toute personne chargée du traitement du fait de ses fonctions) | 61 | 3 mois à 1 an et 20 000 à 200 000 DH ; saisie du matériel et effacement des données possibles |
| Entraver un contrôle de la CNDP, refuser ses contrôleurs ou de lui transmettre les documents demandés | 62 | 3 à 6 mois et 10 000 à 50 000 DH |
| Refuser d'appliquer une décision de la CNDP | 63 | 3 mois à 1 an et 10 000 à 100 000 DH |
| Faire commettre l'infraction par une personne morale (l'entreprise) | 64 | amendes doublées, sans préjudice des peines des dirigeants auteurs ; confiscation partielle des biens, confiscation de l'art. 89 du code pénal ou fermeture de l'établissement |
| Récidive : infraction de même nature dans l'année qui suit une condamnation devenue irrévocable | 65 | peines doublées |
