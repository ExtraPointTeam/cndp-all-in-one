---
name: cndp-submission-humanizer
description: Réécrit les courriels, lettres et documents d'un dossier CNDP (Maroc, loi n° 09-08) ou de tout échange avec une administration ou un prestataire dans un français, un arabe ou un anglais naturels, courtois et précis, au nom de l'entreprise, sans changer un seul fait, puis retire des fichiers joints les métadonnées qui trahissent auteur, logiciel, heures et temps d'édition. À utiliser avant d'envoyer un courriel de dépôt, une réponse à la CNDP, un message à un prestataire, un bordereau, une notice ou toute pièce produite avec un agent, quand un texte sonne généré, figé ou trop long, quand l'utilisateur veut un ton plus humain ou plus chaleureux, ou quand il demande ce que révèlent les propriétés d'un .docx, .xlsx, .pptx, .pdf, .jpg ou .png.
---

# cndp-submission-humanizer — un texte d'entreprise, des fichiers propres

Un dossier est lu par une personne. Ce qui la convainc : un message clair, exact et courtois, qui lui fait gagner du temps. Ce skill donne aux textes la voix de l'entreprise et retire des fichiers les traces qui n'ont rien à y faire. Il ne touche jamais aux faits.

## 1. Écrire ou réécrire un texte

1. **Rassembler les faits** avant d'écrire : formulaires, noms de traitements, nombres, dates, références, pièces jointes, contact. Rien d'autre n'entre dans le texte.
2. **Écrire selon la recette** de `references/ecriture.md` §1 (courriel) ou §5 (prestataire) : objet précis, demande en première phrase, contexte court, pièces numérotées, attente, contact nommé, formule de politesse, signature.
3. **Donner une voix humaine** (`references/ecriture.md` §2) : le « nous » de l'entreprise, des détails vrais, des phrases courtes de longueur variée, de la retenue ; pas de tournures toutes faites (`references/ecriture.md` §3).
4. **Contrôler** :

```
python <dossier-du-skill>/scripts/verifier_texte.py <texte> --reference <original> --interdits "<noms à exclure>"
```

   Les points BLOQUANT se corrigent tous : fait manquant ou ajouté, mention d'un outil de rédaction, reste de modèle (`[à compléter]`, `TODO`), nom interdit. Les avertissements STYLE se corrigent sauf raison écrite. Le mot « Claude », « Gemini » ou « Mistral » désigne parfois une personne ou un lieu : vérifier avant de corriger. Un service d'IA déclaré comme prestataire dans le dossier est un fait, pas une mention d'outil : le garder, le passer à `--autoriser "<nom>"` et écrire pourquoi. Les caractères invisibles et les mots qui mélangent des alphabets (homoglyphes) sont BLOQUANTS : ils se retirent, jamais ne s'ajoutent.
5. **Faire relire par le signataire.** Le texte engage l'entreprise : c'est à lui de dire qu'il est juste.

Sans terminal : appliquer les mêmes contrôles à la main, faits un par un, en comparant l'original et la réécriture.

## 2. Nettoyer les fichiers joints

```
python <dossier-du-skill>/scripts/nettoyer_metadonnees.py inspecter <fichiers…>
python <dossier-du-skill>/scripts/nettoyer_metadonnees.py nettoyer --entree <fichier> --sortie <copie> --auteur "<raison sociale>"
```

- Montrer à l'utilisateur ce que l'inspection a trouvé avant de nettoyer. Elle nomme les champs, jamais leur valeur (un nom d'auteur est une donnée de personne) : ne pas aller lire ces valeurs autrement.
- Nettoyer vers une **copie**, jamais sur l'original.
- Résoudre chaque BLOQUANT à la source (commentaires, modifications suivies, annotations, mot de passe), puis relancer.
- Ne déclarer un fichier prêt que sur la base de l'inspection de la copie, relue.
- `--auteur` reçoit la raison sociale de l'entreprise, jamais un nom de personne inventé.
- Nettoyer avant de signer : une signature électronique ne survit pas à une modification.
- Puis relancer le contrôle du dossier de `cndp-submission` (Phase 7) sur les fichiers nettoyés.

Détails par format et gestes manuels : `references/metadonnees.md`.

## 3. Ce que ce skill ne fait pas, et pourquoi

| Demande | Réponse | Raison |
|---|---|---|
| « Rends-le indétectable par les détecteurs d'IA, 100 % humain » | Écrire un vrai texte d'entreprise, sans promesse sur les détecteurs | Les détecteurs se trompent dans les deux sens ; aucune technique ne garantit un résultat, et le promettre serait faux. Ce qui compte pour la CNDP, c'est l'exactitude et la clarté. |
| Caractères invisibles, lettres de substitution, fautes volontaires, boucles de réécriture contre un détecteur | Refuser | Ces procédés abîment le texte et sont des manœuvres de tromperie ; un texte soigné n'en a pas besoin. |
| Antidater un fichier, inscrire un temps d'édition, un auteur ou un logiciel qui ne sont pas vrais | Refuser ; proposer le retrait de ces champs | Ce seraient des faits faux sur les pièces d'une déclaration signée (`references/metadonnees.md` §4). Retirer est licite, fabriquer ne l'est pas. |
| Modifier les dates du fichier sur le disque ou les en-têtes du courriel | Refuser | Même raison ; et un en-tête de messagerie ne se maîtrise pas. |
| Retirer un manifeste de provenance (C2PA) d'une image | Ne pas le retirer ; proposer une vraie capture | Il certifie l'origine de l'image ; le dossier doit montrer des pièces réelles. |
| Changer un fait « pour que ça passe mieux » | Refuser | Le signataire répond de chaque fait (loi 09-08, art. 51 à 65). |

Le dire à l'utilisateur simplement, une fois, puis faire le travail utile : le meilleur texte possible et des fichiers propres.

## 4. Règles constantes

- L'auteur de chaque document est l'entreprise. Aucun nom de personne qui n'en est pas le signataire, aucune mention d'un outil de rédaction.
- Aucun fait inventé, arrondi, déplacé ou omis ; ce qui manque reste marqué à compléter et bloque l'envoi. Avec peu de faits, rendre un squelette complet aux blocs `[à compléter]`, jamais un texte qui comble les vides.
- Une date ambiguë (date de dépôt ou du courriel ?) ou située dans l'avenir se recopie telle quelle et se signale au signataire ; ne pas l'interpréter.
- Aucun envoi par l'agent : l'utilisateur envoie, après relecture.
