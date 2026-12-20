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
- Aucune donnée personnelle réelle dans les tests. Les journaux, messages
  d'erreur et outils de suivi ne gardent que le nécessaire ; les journaux
  techniques ont une durée et des accès définis, déclarés au périmètre.
- Après chaque modification : `python <chemin-du-skill>/scripts/garde_code.py scanner --perimetre cndp-perimetre.json --racine .`
  Zéro ÉCART avant de livrer ; les points à vérifier se tranchent un par un.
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

Le crochet lit le contenu indexé (et le périmètre indexé), pas le brouillon sur le disque. Un développeur peut le contourner (`--no-verify`) : il aide, il ne remplace pas la revue.

## 3. Intégration continue (facultatif)

Même commande sans `--git-indexe`, avec `--strict`, en étape bloquante de la chaîne d'intégration : 1 = écart, 2 = contrôle impossible, 3 = porte ou point à vérifier encore ouvert.

## 4. Ce que la garde ne voit pas

L'outil repère des signatures : traceurs connus, noms de champs, adresses d'hôte. Il ne voit pas une donnée transmise sous un nom neutre, un appel construit dynamiquement, une base de données remplie à la main, ni un outil configuré hors du code (tableau de bord d'un prestataire). Il ne lit ni les fichiers de secrets, ni les fichiers protégés par `.cndp-protege`, ni les fichiers de plus de 1 Mo ou d'un format non prévu (il les signale ou les compte dans la couverture), et ne suit pas les liens ni les sous-modules. Les indices d'identité et de courriel reposent sur des noms de champs. La revue de l'agent, avec les sept questions du SKILL.md, reste obligatoire.
