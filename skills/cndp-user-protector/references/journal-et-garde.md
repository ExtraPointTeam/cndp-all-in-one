# Journal de preuves et garde automatique

## 1. Le journal

Fichier JSONL, une entrée par ligne, ajoutée et jamais réécrite. Emplacement par défaut : `<dossier de travail>/00-JOURNAL-PROTECTION.jsonl`, dans un dossier privé (hors dépôt de code et dossiers partagés ou synchronisés), avec une durée de conservation décidée et aucune suppression en cas de litige. Il se crée une fois par `init` ; les autres commandes refusent un journal absent.

```
python <dossier-du-skill>/scripts/journal.py init --journal <fichier>
python <dossier-du-skill>/scripts/journal.py ajouter --journal <fichier> --type ENGAGEMENT --texte "<texte>"
python <dossier-du-skill>/scripts/journal.py ajouter --journal <fichier> --type INCIDENT --texte "<faits>" --fichier "<fichier lu par erreur>"
python <dossier-du-skill>/scripts/journal.py verifier --journal <fichier> [--sceau <sceau recopié>]
python <dossier-du-skill>/scripts/journal.py sceau --journal <fichier>
python <dossier-du-skill>/scripts/journal.py afficher --journal <fichier>
python <dossier-du-skill>/scripts/journal.py empreinte --fichier <fichier>
```

| Type | Quand |
|---|---|
| `AVERTISSEMENT` | l'avertissement de départ a été donné |
| `ENGAGEMENT` | début du travail, puis chaque étape sensible |
| `LECTURE` | lecture d'un document d'un tiers ou de données de personnes, autorisée par l'utilisateur |
| `REFUS` | l'agent refuse ou la garde bloque une lecture |
| `INCIDENT` | lecture ou transmission non demandée, erreur découverte |
| `DECISION_UTILISATEUR` | réponse de l'utilisateur qui autorise ou décide : la décision, sans donnée personnelle ni secret |
| `ENVOI` | un contenu part vers un outil ou un service autre que la conversation |
| `NOTE` | tout autre fait utile |

Règles :
- Écrire **au moment des faits**, pas en fin de session.
- Aucune donnée confidentielle ni personnelle dans le texte : décrire (« contrat d'un prestataire, 3 pages »), ne pas citer. Le script refuse un texte contenant une adresse électronique, un téléphone, une CNIE ou un long numéro ; il ne reconnaît pas un nom de personne.
- `--texte -` lit le texte sur l'entrée standard, ce qui évite qu'il reste dans l'historique des commandes.
- Codes de sortie : 0 = fait ; 1 = journal altéré ; 2 = impossible. Un fichier `<journal>.lock` évite que deux écritures se croisent ; s'il reste après un arrêt brutal, vérifier qu'aucune écriture n'est en cours avant de le retirer.
- Pour un fichier, `--fichier` note chemin, taille et SHA-256 : l'empreinte prouve plus tard de quel fichier il s'agissait, sans en garder le contenu. Le calcul se fait sur le poste : le script lit les octets mais n'en affiche rien, donc rien du contenu ne parvient à l'agent ni au fournisseur. `--fichier` est donc permis aussi pour un `REFUS` sur un document protégé, et recommandé pour un `INCIDENT`.
- Si `verifier` signale une altération, le dire à l'utilisateur et ne pas réparer : le script refuse d'ailleurs d'écrire dans un journal altéré.

Ce que le chaînage prouve, et ce qu'il ne prouve pas : modifier, insérer ou supprimer une entrée ancienne casse la chaîne. Réécrire tout le fichier, ou en couper la fin, ne se voit pas par le fichier seul. D'où le **sceau** (`verifier --sceau` contrôle qu'il s'y trouve encore) : à la fin de chaque session (et après chaque incident), l'utilisateur recopie la dernière empreinte hors de portée de l'agent (courriel à lui-même, document daté). Un journal qui ne retrouve plus un sceau recopié a été réécrit ou tronqué.

Sans exécution de script (agent sans terminal) : tenir le journal en Markdown, une ligne par fait avec date et heure UTC, et demander à l'utilisateur d'en garder une copie datée à chaque étape.

## 2. La garde automatique (agents qui acceptent des crochets)

`scripts/garde_nda.py` est un crochet exécuté avant chaque appel d'outil. C'est un filtre par motifs, pas une frontière de sécurité : pour une vraie isolation, ajouter les permissions du système ou le bac à sable de l'agent, et installer le skill hors du dossier de travail. Il bloque la lecture, la recherche ou l'écriture visant un chemin protégé et note chaque refus au journal.

1. Fichier `.cndp-protege` à la racine du dossier de travail. L'agent peut le créer ou y ajouter des chemins à la demande expresse de l'utilisateur, avant d'installer la garde ; seul l'utilisateur en retire. Une fois la garde active, elle bloque toute écriture de ce fichier, du journal et des réglages `.claude/settings*.json` : c'est l'utilisateur qui les modifie.

```
# Documents à ne jamais lire (motifs * ** ?, relatifs à ce dossier ou absolus)
contrats/
clients/**/*.xlsx
D:/Partenaires/**
@journal 00-JOURNAL-PROTECTION.jsonl
```

Directives facultatives : `@sans-marqueurs` (ne bloque plus sur les seuls marqueurs du nom), `@recherche-recursive-autorisee` (n'empêche plus les recherches récursives dans un dossier qui contient des documents protégés). Ces deux directives réduisent la protection : l'utilisateur seul les ajoute, en connaissance de cause.

`@strict` la renforce : seuls les outils de fichiers et de dialogue connus passent, les commandes shell et les sous-agents sont bloqués. Quand plusieurs `.cndp-protege` s'appliquent, ils se cumulent : un fichier imbriqué n'affaiblit jamais son parent.

2. Déclaration du crochet, pour Claude Code, dans `.claude/settings.json` du projet (ou les réglages de l'utilisateur) :

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "*",
        "hooks": [
          { "type": "command", "command": "python \"<dossier-du-skill>/scripts/garde_nda.py\"" }
        ]
      }
    ]
  }
}
```

Le motif `*` fait contrôler tous les outils, y compris ceux des serveurs MCP qui lisent des fichiers. Modifier ces réglages est un acte de l'utilisateur : l'agent propose le texte, il ne l'installe qu'avec son accord exprès, et il dit que la session doit être relancée pour que le crochet s'applique.

3. Tester : `python <dossier-du-skill>/scripts/garde_nda.py --tester "<chemin>"` affiche « PROTÉGÉ » (code 1) ou « Non protégé. » (code 0). Il teste la règle, pas le branchement : après installation, demander la lecture d'un fichier fictif protégé, créé pour l'essai, et constater le blocage.

Limites, à dire à l'utilisateur :
- La garde ne fonctionne que dans un agent qui exécute des crochets. Dans une conversation sur le web (Claude.ai, ChatGPT), seules les règles du SKILL.md s'appliquent.
- Elle reconnaît des chemins et des noms, pas des contenus : un document confidentiel au nom anodin, hors de `.cndp-protege`, n'est pas bloqué.
- Elle suit les changements de dossier (`cd`, `Set-Location`), développe les motifs (`*`, `?`), lit un mot comme le shell (guillemets collés retirés) et ramène un chemin Windows à sa forme réelle (flux `::$DATA`, points finaux, nom court, lien). Une commande qui construit un chemin à l'exécution (variable, script, contenu écrit puis lancé) peut encore lui échapper. L'agent s'interdit de chercher à la contourner (SKILL.md, §6).
- Seule exception : dans une commande `journal.py` seule (une ligne, sans `$`, `` ` ``, `( )`, `{ }` ni `@`), la valeur de `--fichier` peut être un fichier protégé, car le journal n'en garde que le chemin, la taille et l'empreinte. Tout le reste de la commande, `--texte` compris, est contrôlé.
- Fermée par défaut : en cas d'erreur de la garde ou d'appel illisible, l'appel est bloqué et le motif est donné. Si cela se répète, l'utilisateur désactive le crochet lui-même, le temps de corriger.
