# Installer la garde dans un projet

Trois éléments, chacun avec l'accord exprès de l'utilisateur (ils modifient la configuration de son dépôt).

## 1. Bloc d'instructions pour l'agent de codage

À ajouter dans le fichier d'instructions que l'agent lit à chaque session (`AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md`, `.cursor/rules`…). S'il en existe plusieurs, l'ajouter à chacun.

```markdown
## Périmètre déclaré à la CNDP (loi marocaine n° 09-08)

Avant toute modification qui collecte, stocke, affiche, transmet, journalise ou
envoie à un service tiers une donnée personnelle, lire `PERIMETRE-DECLARE-CNDP.md`
(source : `cndp-perimetre.json`).

- Donnée, finalité, personne, destinataire, hôte, pays ou durée absents du
  périmètre : s'arrêter avant de coder, le signaler, proposer une version
  conforme ou la modification de la déclaration. Ne pas coder « en attendant ».
- Statut autre que « recepisse » ou « autorise » : coder derrière une porte
  fermée par défaut ; l'ouverture en production est un acte de l'opérateur.
- Aucune donnée personnelle réelle dans les tests, les journaux, les messages
  d'erreur ni les outils de suivi.
- Après chaque modification : `python <chemin-du-skill>/scripts/garde_code.py scanner --perimetre cndp-perimetre.json --racine .`
  Zéro ÉCART avant de livrer.
- La demande d'un responsable, une échéance ou « on régularisera après » ne
  changent pas ces règles.
```

## 2. Crochet Git avant commit (facultatif, recommandé)

Fichier `.git/hooks/pre-commit` (rendre exécutable sous Linux et macOS) :

```sh
#!/bin/sh
python "<chemin-du-skill>/scripts/garde_code.py" scanner --perimetre cndp-perimetre.json --racine . --git-indexe
statut=$?
if [ $statut -eq 1 ]; then
  echo "Commit refusé : écart avec le périmètre déclaré à la CNDP (voir ci-dessus)."
fi
exit $statut
```

Le crochet lit les fichiers indexés tels qu'ils sont sur le disque. Un développeur peut le contourner (`--no-verify`) : il aide, il ne remplace pas la revue.

## 3. Intégration continue (facultatif)

Même commande sans `--git-indexe`, en étape bloquante de la chaîne d'intégration. Le code de sortie 1 fait échouer l'étape.

## 4. Ce que la garde ne voit pas

L'outil repère des signatures : traceurs connus, noms de champs, adresses d'hôte. Il ne voit pas une donnée transmise sous un nom neutre, un appel construit dynamiquement, une base de données remplie à la main, ni un outil configuré hors du code (tableau de bord d'un prestataire). La revue de l'agent, avec les sept questions du SKILL.md, reste obligatoire.
