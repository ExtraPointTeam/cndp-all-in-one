<p align="center"><img src="docs/images/banner.svg" alt="CNDP All-in-One: CNDP filing, code guard, user protection and natural writing for AI agents" width="100%"></p>

***

#### English

# CNDP All-in-One

**Prepare, check and protect your CNDP filing (Moroccan Law 09-08) with your AI agent, from the filing to the code.** [Start in 2 minutes](#start-en)

Four skills for AI assistants (Claude, ChatGPT, Codex and any agent that supports the open Agent Skills standard). They take a Moroccan company, association or sole trader from filing its personal data processing with the CNDP (the National Commission for the Control of Personal Data Protection, Law No. 09-08) all the way to the code of its product. They also protect you against the risks the AI agent itself creates.

> **Independent tool.** These skills do not come from the CNDP and are neither approved nor recommended by it. The decision on a filing belongs to the CNDP alone, and no tool can guarantee it. Laws and forms change: the current official source (cndp.ma, the Official Bulletin) always prevails over what the skills say.

**Detailed documentation:** [docs/SKILLS.md](docs/SKILLS.md). The skill instructions and the script messages are written in French. The assistant can talk with you in French, Arabic or English.

<a id="start-en"></a>

## Start in 2 minutes

Pick the line that matches your tool. Each command installs the four skills.

```
# Universal CLI (Claude Code, Codex, Cursor, Copilot and other agents)
npx skills add ExtraPointTeam/cndp-all-in-one --list   # list only
npx skills add ExtraPointTeam/cndp-all-in-one          # install

# GitHub CLI (`gh skill`, preview feature)
gh skill install ExtraPointTeam/cndp-all-in-one --all --agent claude-code --scope user

# Claude Code plugin
/plugin marketplace add ExtraPointTeam/cndp-all-in-one
/plugin install cndp-all-in-one@extra-point
```

Check before installing: the first command lists the skills without installing anything. The `skills` command sends anonymous installation statistics; set `DISABLE_TELEMETRY=1` to turn them off. The scripts need Python 3.

**Claude and ChatGPT (web, desktop):** upload the ZIP from the [Releases page](https://github.com/ExtraPointTeam/cndp-all-in-one/releases), see [Installation](#installation).

![Terminal capture: the four skills found in the repository](docs/images/demo.svg)

## How to use it

You do not learn any command. Install the skills, then ask your agent in plain words: each skill starts by itself from what you ask.

1. **Install** with one of the commands above.
2. **Ask** your agent, for example: “Prepare the CNDP filing for my website.”, “My hosting provider is outside Morocco: what do I have to file?”, “Add Google Analytics to the site.”, “Read this provider contract.”, “Make this email to the CNDP clearer and clean up the attachments.”
3. **Answer the questionnaire.** The agent asks its questions in one grouped list, works only from proven facts, and stops before anything you must do yourself (sign, send, pay).
4. **Check the result** with the scripts of each skill (table below). Exit code 0 means nothing found, 1 a problem, 2 check impossible, 3 review required.

![Illustration: the code guard answers a request that goes beyond the declared scope](docs/images/usage.svg)

![Animated example: a conversation between a user and an AI agent using the four skills](docs/images/demo-chat.gif)

| Skill | You get | Check it yourself |
|---|---|---|
| `cndp-submission` | The filing, form by form, then the declared scope (`cndp-perimetre.json`, `PERIMETRE-DECLARE-CNDP.md`) | `python scripts/check_dossier.py --dossier <folder> --manifeste <manifest>` |
| `cndp-code-guard` | Code kept within the declared scope; out-of-scope requests get options A, B or C | `python scripts/garde_code.py verifier --perimetre cndp-perimetre.json` |
| `cndp-user-protector` | NDA documents left unread, a written commitment and a tamper-evident evidence log | `python scripts/journal.py verifier --journal <log>` |
| `cndp-submission-humanizer` | Natural, accurate wording and attachments without author or editing metadata | `python scripts/nettoyer_metadonnees.py inspecter <files>` |

Commands are run from the folder of the skill concerned. Full details: [docs/SKILLS.md](docs/SKILLS.md).

## The four skills

| Skill | What it does |
|---|---|
| `cndp-submission` | Builds the filing from start to finish: finds the right regime for each processing activity (forms F211, F214, F112, F113, F118, F115), covers providers and transfers abroad, gathers evidence, fills in the forms with proven facts only, audits the file before it is sent, then guides submission, follow-up and later amendments. It ends by producing the **declared scope**. |
| `cndp-code-guard` | Keeps your code within the declared scope. It tells the coding agent what to read and check before touching personal data, stops and offers a compliant route when a request goes beyond the scope, ships anything not yet approved behind a closed gate, and checks the repository with a script. |
| `cndp-user-protector` | Protects you from the agent: warns you that it reads more than it shows and that what it reads goes to its vendor, keeps documents under a non-disclosure agreement (NDA) out of its reach, has it commit in writing before each sensitive step, keeps a tamper-evident evidence log and imposes an honest procedure after an accidental read. |
| `cndp-submission-humanizer` | Rewrites emails and documents in natural, courteous language on behalf of your company without changing a single fact, and strips attachments of their metadata (author, software, timestamps, editing time, comments). |

They work together, and each one also works on its own.

## What the skills will not do

- They do not sign, send, pay for or accept anything on your behalf.
- They state no fact without evidence, and they refuse backdating, false declarations and collecting data before the CNDP has issued its acknowledgement receipt (*récépissé*).
- They promise neither “guaranteed” compliance nor “undetectable” text. The aim is an accurate, clear filing.
- The agent’s written commitment records what it announced and did. It does not transfer to an AI a legal responsibility it cannot bear.

## Installation

Each skill comes as a ZIP (`cndp-submission.zip`, `cndp-code-guard.zip`, `cndp-user-protector.zip`, `cndp-submission-humanizer.zip`), and the whole set as a plugin (`cndp-all-in-one-plugin.zip`). Download them from the [Releases page](https://github.com/ExtraPointTeam/cndp-all-in-one/releases) once a release is published, or build them yourself with `python outils/construire-archives.py`.

**Claude** (web, desktop and mobile): go to “Customize” > “Skills” > “Add” > “Upload skill” and pick the ZIP (or the `.skill` file) of one skill. Repeat for the others, or upload `cndp-all-in-one-plugin.zip` with “Upload plugin”. Code execution must be enabled in Claude’s settings for the scripts to run.

**Claude Code:** unzip each archive into `~/.claude/skills/`, so that every folder (`cndp-submission`, …) holds its `SKILL.md` directly. Alternatively, from a local copy of this repository, run `/plugin marketplace add <path to the repository>`, then `/plugin install cndp-all-in-one@extra-point`. The automatic guard for protected documents (`cndp-user-protector`) is set up separately, and only with your agreement: see `skills/cndp-user-protector/references/journal-et-garde.md` §2.

**Cloud sessions, Cowork, scheduled cloud tasks and organizations:** these environments do not read a local `~/.claude/skills/` folder. Upload the skills to the account as above or, on a Team or Enterprise plan, have an Owner add `cndp-all-in-one-plugin.zip` in “Organization settings” > “Plugins & skills” so that members get it. Claude Code can also install straight from GitHub: `/plugin marketplace add ExtraPointTeam/cndp-all-in-one`, then `/plugin install cndp-all-in-one@extra-point`. **Limits of the cloud:** the automatic guard for protected documents needs a hook, which only Claude Code offers. In claude.ai, Cowork and ChatGPT only the written rules apply, and a file uploaded to a cloud session is sent to the provider’s servers: do not upload documents covered by an NDA there. The scripts need code execution; without a PDF library they report a partial check.

**ChatGPT:** skills are available to eligible ChatGPT workspaces (depending on the plan and the administrator’s settings). Go to “Plugins” > “Skills” tab > “Add” > “Upload from your computer” and pick the ZIP of one skill.

**Codex and other agents:** unzip the archives into `~/.agents/skills/` (Codex) or your agent’s skills folder.

## Example requests

- “Prepare the CNDP filing for my website.”
- “My hosting provider is outside Morocco: what do I have to file with the CNDP?”
- “Add Google Analytics to the site.” (With `cndp-code-guard`, the agent checks the declared scope first.)
- “Read this provider contract.” (With `cndp-user-protector`, the agent first checks whether it is under NDA.)
- “Make this email to the CNDP clearer and clean up the attachments.”

## Repository layout

```
skills/
├── cndp-submission/            CNDP filing in ten phases, references, file checker
├── cndp-code-guard/            declared scope, code guard (garde_code.py)
├── cndp-user-protector/        warnings, NDA, chained log, guard, masking
└── cndp-submission-humanizer/  writing, metadata removal, fact checking
docs/SKILLS.md                  detailed documentation of the skills
plugin.json                     “Agent Plugins” manifest (ChatGPT, Codex)
.claude-plugin/                 manifests for Claude Code
outils/construire-archives.py   builds the distribution ZIPs
.github/workflows/release.yml   publishes a release when a version tag is pushed
LICENSE                         CC BY 4.0 licence
CONFIDENTIALITE.md              privacy policy
CONDITIONS-UTILISATION.md       terms of use
SECURITY.md                     how to report a vulnerability
CONTRIBUTING.md                 how to contribute
CHANGELOG.md                    version history
```

The scripts need Python 3.9 or later and no mandatory library. To read PDF files, install `pymupdf` or `pypdf`; without them the scripts say so and report a partial check. No script makes network calls.

## Personal data

The skills include no online service and send nothing by themselves: they run inside your assistant, on your files. The data you give them is processed by the vendor of the assistant you use, under that vendor’s terms. Details: [privacy policy](CONFIDENTIALITE.md).

## Updates and reporting

Has a form, a CNDP decision or an address changed? Tell Extra Point through the contact details published on https://www.extrapoint.ma, quoting the official page and its date, with no personal data and no document from any filing. For a security vulnerability, see [SECURITY.md](SECURITY.md).

**Contributing:** contributions are welcome, within the rules in [CONTRIBUTING.md](CONTRIBUTING.md): no personal data, tests, a check before the pull request, and the responsibility of contributors and of forks.

## Licence and publisher

© 2026 Extra Point. Published under the [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/) licence (see `LICENSE`). Any reuse must credit “CNDP All-in-One — Extra Point — CC BY 4.0”, link to the licence and indicate the changes made.

Extra Point — https://www.extrapoint.ma — [legal notices](https://www.extrapoint.ma/legal-notices), [website terms of use](https://www.extrapoint.ma/terms-of-use), [website privacy policy](https://www.extrapoint.ma/privacy-policy), [disclaimer](https://www.extrapoint.ma/disclaimer).

***

#### Français

# CNDP All-in-One

**Préparez, vérifiez et protégez votre dossier CNDP (loi marocaine 09-08) avec votre agent d'IA, du dépôt jusqu'au code.** [Démarrer en 2 minutes](#start-fr)

Quatre skills pour assistants IA (Claude, ChatGPT, Codex et tout agent compatible avec le standard ouvert « Agent Skills »). Ils accompagnent une entreprise marocaine, une association ou un indépendant, depuis la déclaration de ses traitements de données personnelles auprès de la CNDP (Commission nationale de contrôle de la protection des données à caractère personnel, loi n° 09-08) jusqu’au code de son produit. Ils vous protègent aussi contre les risques que l’agent d’IA vous fait lui-même courir.

> **Outil indépendant.** Ces skills n’émanent pas de la CNDP et ne sont ni validés ni recommandés par elle. La décision sur un dossier appartient à la seule CNDP : aucun outil ne peut la garantir. Les textes et les formulaires changent : la source officielle du jour (cndp.ma, Bulletin officiel) l’emporte toujours sur le contenu des skills.

**Documentation détaillée :** [docs/SKILLS.md](docs/SKILLS.md). Les consignes des skills et les messages des scripts sont rédigés en français. L’assistant peut vous répondre en français, en arabe ou en anglais.

<a id="start-fr"></a>

## Démarrer en 2 minutes

Choisissez la ligne qui correspond à votre outil. Chaque commande installe les quatre skills.

```
# CLI universel (Claude Code, Codex, Cursor, Copilot et autres agents)
npx skills add ExtraPointTeam/cndp-all-in-one --list   # list only
npx skills add ExtraPointTeam/cndp-all-in-one          # install

# GitHub CLI (`gh skill`, fonction en préversion)
gh skill install ExtraPointTeam/cndp-all-in-one --all --agent claude-code --scope user

# Plugin Claude Code
/plugin marketplace add ExtraPointTeam/cndp-all-in-one
/plugin install cndp-all-in-one@extra-point
```

Pour vérifier avant d'installer : la première commande liste les skills sans rien installer. La commande `skills` envoie des statistiques d'installation anonymes ; `DISABLE_TELEMETRY=1` les désactive. Les scripts demandent Python 3.

**Claude et ChatGPT (web, bureau) :** téléversez le ZIP depuis la [page des versions](https://github.com/ExtraPointTeam/cndp-all-in-one/releases), voir [Installation](#installation-1).

![Capture de terminal : les quatre skills trouvés dans le dépôt](docs/images/demo.svg)

## Comment l'utiliser

Aucune commande à apprendre. Installez les skills, puis parlez à votre agent en mots simples : chaque skill démarre tout seul à partir de votre demande.

1. **Installez** avec l'une des commandes ci-dessus.
2. **Demandez** à votre agent, par exemple : « Prépare le dossier CNDP de mon site. », « Mon hébergeur est hors du Maroc : que dois-je déposer ? », « Ajoute Google Analytics au site. », « Lis ce contrat de prestataire. », « Rends ce courriel à la CNDP plus clair et nettoie les pièces jointes. »
3. **Répondez au questionnaire.** L'agent pose ses questions en une seule liste groupée, ne travaille que sur des faits prouvés et s'arrête avant ce que vous devez faire vous-même (signer, envoyer, payer).
4. **Contrôlez le résultat** avec les scripts de chaque skill (tableau ci-dessous). Code de sortie 0 : rien trouvé ; 1 : problème ; 2 : contrôle impossible ; 3 : relecture requise.

![Illustration : le garde du code répond à une demande hors du périmètre déclaré](docs/images/usage.svg)

![Exemple animé : une conversation entre un utilisateur et un agent d'IA avec les quatre skills](docs/images/demo-chat.gif)

| Skill | Vous obtenez | À contrôler vous-même |
|---|---|---|
| `cndp-submission` | Le dossier, formulaire par formulaire, puis le périmètre déclaré (`cndp-perimetre.json`, `PERIMETRE-DECLARE-CNDP.md`) | `python scripts/check_dossier.py --dossier <dossier> --manifeste <manifeste>` |
| `cndp-code-guard` | Un code maintenu dans le périmètre déclaré ; toute demande hors périmètre reçoit les options A, B ou C | `python scripts/garde_code.py verifier --perimetre cndp-perimetre.json` |
| `cndp-user-protector` | Des documents sous NDA non lus, un engagement écrit et un journal de preuves infalsifiable | `python scripts/journal.py verifier --journal <journal>` |
| `cndp-submission-humanizer` | Une rédaction naturelle et exacte, des pièces sans métadonnées d'auteur ni de temps d'édition | `python scripts/nettoyer_metadonnees.py inspecter <fichiers>` |

Les commandes se lancent depuis le dossier du skill concerné. Détail complet : [docs/SKILLS.md](docs/SKILLS.md).

## Les quatre skills

| Skill | Rôle |
|---|---|
| `cndp-submission` | Constitue le dossier de bout en bout : qualifie chaque traitement (formulaires F211, F214, F112, F113, F118, F115), traite les prestataires et les transferts à l’étranger, réunit les pièces, remplit les formulaires avec des faits prouvés, contrôle le dossier avant envoi, puis guide le dépôt, le suivi et les modifications. Il produit à la fin le **périmètre déclaré**. |
| `cndp-code-guard` | Maintient le code dans le périmètre déclaré : indique à l’agent de codage quoi lire et vérifier avant de toucher à une donnée personnelle, s’arrête et propose une voie conforme quand une demande en sort, code porte fermée ce qui n’est pas encore accordé et contrôle le dépôt de code par un script. |
| `cndp-user-protector` | Vous protège de l’agent : vous avertit qu’il lit plus qu’il ne le montre et que ce qu’il lit part chez son fournisseur, tient à l’écart les documents sous accord de confidentialité (NDA), le fait s’engager par écrit avant chaque étape sensible, tient un journal de preuves chaîné et impose une procédure honnête après une lecture par erreur. |
| `cndp-submission-humanizer` | Réécrit courriels et documents dans une langue naturelle et courtoise, au nom de l’entreprise, sans changer un seul fait, et retire des pièces jointes leurs métadonnées (auteur, logiciel, horodatages, temps d’édition, commentaires). |

Ils se complètent et fonctionnent aussi séparément.

## Ce que les skills ne font pas

- Ils ne signent, n’envoient, ne paient et n’acceptent rien à votre place.
- Ils n’affirment aucun fait sans preuve et refusent toute antidate, toute fausse déclaration et toute collecte avant le récépissé.
- Ils ne promettent ni conformité « garantie » ni texte « indétectable » : ils visent un dossier exact et clair.
- L’engagement écrit de l’agent garde la trace de ce qu’il a annoncé et fait. Il ne transfère pas à une IA une responsabilité juridique qu’elle ne peut pas porter.

## Installation

Chaque skill est distribué en ZIP (`cndp-submission.zip`, `cndp-code-guard.zip`, `cndp-user-protector.zip`, `cndp-submission-humanizer.zip`), et l’ensemble en plugin (`cndp-all-in-one-plugin.zip`). Téléchargez-les depuis la [page des versions](https://github.com/ExtraPointTeam/cndp-all-in-one/releases) dès qu’une version est publiée, ou construisez-les avec `python outils/construire-archives.py`.

**Claude** (web, bureau et mobile) : « Customize » > « Skills » > « Add » > « Upload skill », puis choisissez le ZIP (ou le fichier `.skill`) d’un skill. Recommencez pour les autres, ou téléversez `cndp-all-in-one-plugin.zip` avec « Upload plugin ». L’exécution de code doit être activée dans les réglages de Claude pour que les scripts fonctionnent.

**Claude Code :** décompressez chaque archive dans `~/.claude/skills/`, de sorte que chaque dossier (`cndp-submission`, …) contienne directement son `SKILL.md`. Ou bien, depuis une copie locale de ce dépôt : `/plugin marketplace add <chemin du dépôt>`, puis `/plugin install cndp-all-in-one@extra-point`. La garde automatique des documents protégés (`cndp-user-protector`) se règle à part, avec votre accord : voir `skills/cndp-user-protector/references/journal-et-garde.md` §2.

**Sessions cloud, Cowork, tâches cloud planifiées et organisations :** ces environnements ne lisent pas un dossier local `~/.claude/skills/`. Téléversez les skills dans le compte comme ci-dessus ou, avec une offre Team ou Enterprise, faites ajouter `cndp-all-in-one-plugin.zip` par un propriétaire dans « Organization settings » > « Plugins & skills » : les membres le reçoivent. Claude Code peut aussi installer directement depuis GitHub : `/plugin marketplace add ExtraPointTeam/cndp-all-in-one`, puis `/plugin install cndp-all-in-one@extra-point`. **Limites du cloud :** la garde automatique des documents protégés exige un crochet, que seul Claude Code offre. Dans claude.ai, Cowork et ChatGPT, seules les règles écrites s’appliquent, et un fichier téléversé dans une session cloud part vers les serveurs du fournisseur : n’y téléversez pas de document couvert par un NDA. Les scripts demandent l’exécution de code ; sans bibliothèque PDF, ils signalent un contrôle partiel.

**ChatGPT :** les skills sont proposés aux espaces de travail ChatGPT qui y ont droit (selon l’offre et les réglages de l’administrateur). « Plugins » > onglet « Skills » > « Add » > « Upload from your computer », puis choisissez le ZIP d’un skill.

**Codex et autres agents :** décompressez les archives dans `~/.agents/skills/` (Codex) ou dans le dossier de skills de votre agent.

## Exemples de demandes

- « Prépare le dossier CNDP de mon site web. »
- « Mon hébergeur est hors du Maroc : que dois-je déposer auprès de la CNDP ? »
- « Ajoute Google Analytics au site. » (Avec `cndp-code-guard`, l’agent vérifie d’abord le périmètre déclaré.)
- « Lis ce contrat de prestataire. » (Avec `cndp-user-protector`, l’agent vérifie d’abord s’il est sous NDA.)
- « Rends ce courriel à la CNDP plus clair et nettoie les pièces jointes. »

## Contenu du dépôt

```
skills/
├── cndp-submission/            dossier CNDP en dix phases, références, contrôle du dossier
├── cndp-code-guard/            périmètre déclaré, garde du code (garde_code.py)
├── cndp-user-protector/        avertissements, NDA, journal chaîné, garde, masquage
└── cndp-submission-humanizer/  écriture, retrait des métadonnées, contrôle des faits
docs/SKILLS.md                  documentation détaillée des skills
plugin.json                     manifeste « Agent Plugins » (ChatGPT, Codex)
.claude-plugin/                 manifestes pour Claude Code
outils/construire-archives.py   construction des ZIP de distribution
.github/workflows/release.yml   publication d’une version à la pose d’une étiquette
LICENSE                         licence CC BY 4.0
CONFIDENTIALITE.md              politique de confidentialité
CONDITIONS-UTILISATION.md       conditions d’utilisation
SECURITY.md                     signaler une faille
CONTRIBUTING.md                 comment contribuer
CHANGELOG.md                    historique des versions
```

Les scripts demandent Python 3.9 ou plus récent, sans bibliothèque obligatoire. Pour lire les PDF, installez `pymupdf` ou `pypdf` ; sans elles, les scripts le signalent et rendent un contrôle partiel. Aucun script n’effectue d’appel réseau.

## Données personnelles

Les skills ne contiennent aucun service en ligne et n’envoient rien d’eux-mêmes : ils s’exécutent dans votre assistant, sur vos fichiers. Les données que vous leur confiez sont traitées par le fournisseur de l’assistant que vous utilisez, selon ses propres conditions. Détail : [politique de confidentialité](CONFIDENTIALITE.md).

## Mises à jour et signalements

Un formulaire, une délibération ou une adresse a changé ? Signalez-le à Extra Point par les coordonnées publiées sur https://www.extrapoint.ma, en citant la page officielle et sa date, sans donnée personnelle ni pièce d’un dossier. Pour une faille de sécurité, voir [SECURITY.md](SECURITY.md).

**Contribuer :** les contributions sont bienvenues, dans les règles de [CONTRIBUTING.md](CONTRIBUTING.md) : aucune donnée personnelle, des tests, un contrôle avant la pull request, et la responsabilité des contributeurs et des forks.

## Licence et éditeur

© 2026 Extra Point. Contenu publié sous licence [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/) (fichier `LICENSE`). Toute réutilisation mentionne « CNDP All-in-One — Extra Point — CC BY 4.0 », avec un lien vers la licence et l’indication des modifications.

Extra Point — https://www.extrapoint.ma — [mentions légales](https://www.extrapoint.ma/legal-notices), [conditions d’utilisation du site](https://www.extrapoint.ma/terms-of-use), [politique de confidentialité du site](https://www.extrapoint.ma/privacy-policy), [avertissement](https://www.extrapoint.ma/disclaimer).

***

#### Español

# CNDP All-in-One

**Prepare, revise y proteja su expediente CNDP (ley marroquí 09-08) con su agente de IA, desde la presentación hasta el código.** [Empezar en 2 minutos](#start-es)

Cuatro skills para asistentes de IA (Claude, ChatGPT, Codex y cualquier agente compatible con el estándar abierto Agent Skills). Acompañan a una empresa, asociación o profesional autónomo de Marruecos desde la declaración de sus tratamientos de datos personales ante la CNDP (Comisión Nacional de Control de la Protección de los Datos de Carácter Personal, ley n.º 09-08) hasta el código de su producto. Además, te protegen de los riesgos que el propio agente de IA puede crear.

> **Herramienta independiente.** Estas skills no proceden de la CNDP, que ni las ha validado ni las recomienda. La decisión sobre un expediente corresponde únicamente a la CNDP: ninguna herramienta puede garantizarla. Las normas y los formularios cambian: la fuente oficial vigente (cndp.ma, Boletín Oficial) prevalece siempre sobre lo que digan las skills.

**Documentación detallada:** [docs/SKILLS.md](docs/SKILLS.md). Las instrucciones de las skills y los mensajes de los scripts están escritos en francés. El asistente puede conversar contigo en francés, árabe o inglés.

<a id="start-es"></a>

## Empezar en 2 minutos

Elija la línea que corresponda a su herramienta. Cada comando instala las cuatro skills.

```
# CLI universal (Claude Code, Codex, Cursor, Copilot y otros agentes)
npx skills add ExtraPointTeam/cndp-all-in-one --list   # list only
npx skills add ExtraPointTeam/cndp-all-in-one          # install

# GitHub CLI (`gh skill`, función en versión preliminar)
gh skill install ExtraPointTeam/cndp-all-in-one --all --agent claude-code --scope user

# Plugin de Claude Code
/plugin marketplace add ExtraPointTeam/cndp-all-in-one
/plugin install cndp-all-in-one@extra-point
```

Para comprobar antes de instalar: el primer comando lista las skills sin instalar nada. El comando `skills` envía estadísticas de instalación anónimas; `DISABLE_TELEMETRY=1` las desactiva. Los scripts requieren Python 3.

**Claude y ChatGPT (web, escritorio):** suba el ZIP desde la [página de versiones](https://github.com/ExtraPointTeam/cndp-all-in-one/releases), vea [Instalación](#instalación).

![Captura de terminal: las cuatro skills encontradas en el repositorio](docs/images/demo.svg)

## Cómo usarlo

No hay que aprender ningún comando. Instale las skills y hable con su agente con palabras sencillas: cada skill se activa sola a partir de lo que usted pide.

1. **Instale** con uno de los comandos anteriores.
2. **Pida** a su agente, por ejemplo: «Prepara el expediente CNDP de mi sitio.», «Mi proveedor de alojamiento está fuera de Marruecos: ¿qué debo presentar?», «Añade Google Analytics al sitio.», «Lee este contrato de proveedor.», «Haz más claro este correo a la CNDP y limpia los adjuntos.»
3. **Responda al cuestionario.** El agente hace sus preguntas en una sola lista agrupada, trabaja solo con hechos probados y se detiene antes de lo que usted debe hacer personalmente (firmar, enviar, pagar).
4. **Compruebe el resultado** con los scripts de cada skill (tabla siguiente). Código de salida 0: nada encontrado; 1: problema; 2: comprobación imposible; 3: revisión necesaria.

![Ilustración: el guardián del código responde a una petición fuera del ámbito declarado](docs/images/usage.svg)

![Ejemplo animado: una conversación entre un usuario y un agente de IA con las cuatro skills](docs/images/demo-chat.gif)

| Skill | Usted obtiene | Compruébelo usted mismo |
|---|---|---|
| `cndp-submission` | El expediente, formulario por formulario, y luego el ámbito declarado (`cndp-perimetre.json`, `PERIMETRE-DECLARE-CNDP.md`) | `python scripts/check_dossier.py --dossier <carpeta> --manifeste <manifiesto>` |
| `cndp-code-guard` | Código mantenido dentro del ámbito declarado; una petición fuera del ámbito recibe las opciones A, B o C | `python scripts/garde_code.py verifier --perimetre cndp-perimetre.json` |
| `cndp-user-protector` | Documentos bajo NDA sin leer, un compromiso escrito y un registro de pruebas inviolable | `python scripts/journal.py verifier --journal <registro>` |
| `cndp-submission-humanizer` | Redacción natural y exacta, adjuntos sin metadatos de autor ni de tiempo de edición | `python scripts/nettoyer_metadonnees.py inspecter <archivos>` |

Los comandos se ejecutan desde la carpeta de la skill correspondiente. Detalle completo: [docs/SKILLS.md](docs/SKILLS.md).

## Las cuatro skills

| Skill | Qué hace |
|---|---|
| `cndp-submission` | Prepara el expediente de principio a fin: determina el régimen de cada tratamiento (formularios F211, F214, F112, F113, F118, F115), trata los proveedores y las transferencias al extranjero, reúne los justificantes, rellena los formularios solo con hechos probados, revisa el expediente antes del envío y después guía la presentación, el seguimiento y las modificaciones. Al final genera el **perímetro declarado**. |
| `cndp-code-guard` | Mantiene el código dentro del perímetro declarado: indica al agente de programación qué leer y comprobar antes de tocar datos personales, se detiene y propone una vía conforme cuando una petición se sale de él, programa con la puerta cerrada lo que aún no está autorizado y revisa el repositorio con un script. |
| `cndp-user-protector` | Te protege del agente: te advierte de que lee más de lo que muestra y de que lo que lee llega a su proveedor, mantiene fuera de su alcance los documentos sujetos a un acuerdo de confidencialidad (NDA), le exige un compromiso por escrito antes de cada paso delicado, lleva un registro de pruebas encadenado e impone un procedimiento honesto tras una lectura por error. |
| `cndp-submission-humanizer` | Reescribe correos y documentos en un lenguaje natural y cortés, en nombre de tu empresa y sin cambiar ni un solo hecho, y elimina de los adjuntos sus metadatos (autor, software, marcas de tiempo, tiempo de edición, comentarios). |

Se complementan entre sí y cada una funciona también por separado.

## Lo que las skills no hacen

- No firman, envían, pagan ni aceptan nada en tu lugar.
- No afirman ningún hecho sin prueba y rechazan antedatar documentos, hacer declaraciones falsas o recoger datos antes de recibir el acuse de recibo (*récépissé*) de la CNDP.
- No prometen un cumplimiento «garantizado» ni textos «indetectables»: buscan un expediente exacto y claro.
- El compromiso escrito del agente deja constancia de lo que anunció e hizo. No traslada a una IA una responsabilidad jurídica que esta no puede asumir.

## Instalación

Cada skill se distribuye en un ZIP (`cndp-submission.zip`, `cndp-code-guard.zip`, `cndp-user-protector.zip`, `cndp-submission-humanizer.zip`) y el conjunto como plugin (`cndp-all-in-one-plugin.zip`). Descárgalos desde la [página de versiones](https://github.com/ExtraPointTeam/cndp-all-in-one/releases) cuando haya una versión publicada, o genéralos con `python outils/construire-archives.py`.

**Claude** (web, escritorio y móvil): ve a «Customize» > «Skills» > «Add» > «Upload skill» y elige el ZIP (o el archivo `.skill`) de una skill. Repite el proceso con las demás, o sube `cndp-all-in-one-plugin.zip` con «Upload plugin». Para que funcionen los scripts, la ejecución de código debe estar activada en los ajustes de Claude.

**Claude Code:** descomprime cada archivo en `~/.claude/skills/`, de modo que cada carpeta (`cndp-submission`, …) contenga directamente su `SKILL.md`. O bien, desde una copia local de este repositorio, ejecuta `/plugin marketplace add <ruta del repositorio>` y después `/plugin install cndp-all-in-one@extra-point`. La protección automática de documentos (`cndp-user-protector`) se configura aparte y solo con tu consentimiento: consulta `skills/cndp-user-protector/references/journal-et-garde.md` §2.

**Sesiones en la nube, Cowork, tareas programadas en la nube y organizaciones:** estos entornos no leen una carpeta local `~/.claude/skills/`. Sube las skills a la cuenta como se indica arriba o, con un plan Team o Enterprise, pide a un propietario que añada `cndp-all-in-one-plugin.zip` en «Organization settings» > «Plugins & skills» para que lo reciban los miembros. Claude Code también puede instalar directamente desde GitHub: `/plugin marketplace add ExtraPointTeam/cndp-all-in-one` y después `/plugin install cndp-all-in-one@extra-point`. **Límites de la nube:** la protección automática de documentos necesita un gancho (hook), que solo ofrece Claude Code. En claude.ai, Cowork y ChatGPT solo se aplican las reglas escritas, y un archivo subido a una sesión en la nube se envía a los servidores del proveedor: no subas allí documentos cubiertos por un NDA. Los scripts requieren ejecución de código; sin biblioteca PDF, indican una revisión parcial.

**ChatGPT:** las skills están disponibles en los espacios de trabajo de ChatGPT que tengan acceso a ellas (según el plan y los ajustes del administrador). Ve a «Plugins» > pestaña «Skills» > «Add» > «Upload from your computer» y elige el ZIP de una skill.

**Codex y otros agentes:** descomprime los archivos en `~/.agents/skills/` (Codex) o en la carpeta de skills de tu agente.

## Ejemplos de peticiones

- «Prepara el expediente de la CNDP para mi sitio web.»
- «Mi proveedor de alojamiento está fuera de Marruecos: ¿qué tengo que presentar ante la CNDP?»
- «Añade Google Analytics al sitio.» (Con `cndp-code-guard`, el agente comprueba primero el perímetro declarado.)
- «Lee este contrato de un proveedor.» (Con `cndp-user-protector`, el agente comprueba primero si está sujeto a un NDA.)
- «Haz más claro este correo a la CNDP y limpia los adjuntos.»

## Estructura del repositorio

```
skills/
├── cndp-submission/            expediente CNDP en diez fases, referencias, revisión
├── cndp-code-guard/            perímetro declarado, vigilancia del código (garde_code.py)
├── cndp-user-protector/        advertencias, NDA, registro encadenado, protección, enmascaramiento
└── cndp-submission-humanizer/  redacción, borrado de metadatos, control de hechos
docs/SKILLS.md                  documentación detallada de las skills
plugin.json                     manifiesto «Agent Plugins» (ChatGPT, Codex)
.claude-plugin/                 manifiestos para Claude Code
outils/construire-archives.py   genera los ZIP de distribución
.github/workflows/release.yml   publica una versión al subir una etiqueta
LICENSE                         licencia CC BY 4.0
CONFIDENTIALITE.md              política de privacidad
CONDITIONS-UTILISATION.md       condiciones de uso
SECURITY.md                     cómo notificar una vulnerabilidad
CONTRIBUTING.md                 cómo contribuir
CHANGELOG.md                    historial de versiones
```

Los scripts requieren Python 3.9 o posterior y ninguna biblioteca obligatoria. Para leer archivos PDF, instala `pymupdf` o `pypdf`; sin ellas, los scripts lo indican y ofrecen una revisión parcial. Ningún script realiza llamadas de red.

## Datos personales

Las skills no incluyen ningún servicio en línea ni envían nada por sí mismas: se ejecutan dentro de tu asistente, sobre tus archivos. Los datos que les confíes los trata el proveedor del asistente que utilices, según sus propias condiciones. Más información en la [política de privacidad](CONFIDENTIALITE.md).

## Actualizaciones y avisos

¿Ha cambiado un formulario, una resolución de la CNDP o una dirección? Comunícaselo a Extra Point a través de los datos de contacto publicados en https://www.extrapoint.ma, citando la página oficial y su fecha, sin datos personales ni documentos de ningún expediente. Para una vulnerabilidad de seguridad, consulta [SECURITY.md](SECURITY.md).

**Contribuir:** las contribuciones son bienvenidas, con las reglas de [CONTRIBUTING.md](CONTRIBUTING.md): ningún dato personal, pruebas, una comprobación antes de la pull request y la responsabilidad de los colaboradores y de los forks.

## Licencia y editor

© 2026 Extra Point. Contenido publicado con licencia [Creative Commons Atribución 4.0 Internacional](https://creativecommons.org/licenses/by/4.0/) (archivo `LICENSE`). Toda reutilización debe citar «CNDP All-in-One — Extra Point — CC BY 4.0», enlazar la licencia e indicar los cambios realizados.

Extra Point — https://www.extrapoint.ma — [aviso legal](https://www.extrapoint.ma/legal-notices), [condiciones de uso del sitio](https://www.extrapoint.ma/terms-of-use), [política de privacidad del sitio](https://www.extrapoint.ma/privacy-policy), [descargo de responsabilidad](https://www.extrapoint.ma/disclaimer).

***

#### Italiano

# CNDP All-in-One

**Preparate, verificate e proteggete la vostra pratica CNDP (legge marocchina 09-08) con il vostro agente di IA, dal deposito al codice.** [Iniziare in 2 minuti](#start-it)

Quattro skill per assistenti di IA (Claude, ChatGPT, Codex e qualsiasi agente compatibile con lo standard aperto Agent Skills). Accompagnano un’impresa, un’associazione o un libero professionista in Marocco dalla dichiarazione dei trattamenti di dati personali alla CNDP (Commissione nazionale per il controllo della protezione dei dati personali, legge n. 09-08) fino al codice del prodotto. Ti proteggono inoltre dai rischi che lo stesso agente di IA può creare.

> **Strumento indipendente.** Queste skill non provengono dalla CNDP, che non le ha approvate né le raccomanda. La decisione su una pratica spetta solo alla CNDP: nessuno strumento può garantirla. Norme e moduli cambiano: la fonte ufficiale aggiornata (cndp.ma, Bollettino ufficiale) prevale sempre sul contenuto delle skill.

**Documentazione dettagliata:** [docs/SKILLS.md](docs/SKILLS.md). Le istruzioni delle skill e i messaggi degli script sono scritti in francese. L’assistente può dialogare con te in francese, arabo o inglese.

<a id="start-it"></a>

## Iniziare in 2 minuti

Scegliete la riga che corrisponde al vostro strumento. Ogni comando installa le quattro skill.

```
# CLI universale (Claude Code, Codex, Cursor, Copilot e altri agenti)
npx skills add ExtraPointTeam/cndp-all-in-one --list   # list only
npx skills add ExtraPointTeam/cndp-all-in-one          # install

# GitHub CLI (`gh skill`, funzione in anteprima)
gh skill install ExtraPointTeam/cndp-all-in-one --all --agent claude-code --scope user

# Plugin di Claude Code
/plugin marketplace add ExtraPointTeam/cndp-all-in-one
/plugin install cndp-all-in-one@extra-point
```

Per verificare prima di installare: il primo comando elenca le skill senza installare nulla. Il comando `skills` invia statistiche di installazione anonime; `DISABLE_TELEMETRY=1` le disattiva. Gli script richiedono Python 3.

**Claude e ChatGPT (web, desktop):** caricate lo ZIP dalla [pagina delle versioni](https://github.com/ExtraPointTeam/cndp-all-in-one/releases), vedere [Installazione](#installazione).

![Schermata del terminale: le quattro skill trovate nel repository](docs/images/demo.svg)

## Come usarlo

Nessun comando da imparare. Installate le skill e parlate al vostro agente con parole semplici: ogni skill parte da sola in base a ciò che chiedete.

1. **Installate** con uno dei comandi qui sopra.
2. **Chiedete** al vostro agente, per esempio: «Prepara la pratica CNDP del mio sito.», «Il mio hosting è fuori dal Marocco: che cosa devo depositare?», «Aggiungi Google Analytics al sito.», «Leggi questo contratto del fornitore.», «Rendi più chiara questa e-mail alla CNDP e pulisci gli allegati.»
3. **Rispondete al questionario.** L'agente pone le domande in un unico elenco raggruppato, lavora solo su fatti provati e si ferma prima di ciò che dovete fare voi (firmare, inviare, pagare).
4. **Verificate il risultato** con gli script di ogni skill (tabella sotto). Codice di uscita 0: nulla trovato; 1: problema; 2: verifica impossibile; 3: rilettura necessaria.

![Illustrazione: il guardiano del codice risponde a una richiesta fuori dal perimetro dichiarato](docs/images/usage.svg)

![Esempio animato: una conversazione tra un utente e un agente di IA con le quattro skill](docs/images/demo-chat.gif)

| Skill | Ottenete | Verificate voi stessi |
|---|---|---|
| `cndp-submission` | La pratica, modulo per modulo, poi il perimetro dichiarato (`cndp-perimetre.json`, `PERIMETRE-DECLARE-CNDP.md`) | `python scripts/check_dossier.py --dossier <cartella> --manifeste <manifesto>` |
| `cndp-code-guard` | Codice mantenuto nel perimetro dichiarato; una richiesta fuori perimetro riceve le opzioni A, B o C | `python scripts/garde_code.py verifier --perimetre cndp-perimetre.json` |
| `cndp-user-protector` | Documenti sotto NDA non letti, un impegno scritto e un registro di prove a prova di manomissione | `python scripts/journal.py verifier --journal <registro>` |
| `cndp-submission-humanizer` | Scrittura naturale e precisa, allegati senza metadati di autore né di tempo di modifica | `python scripts/nettoyer_metadonnees.py inspecter <file>` |

I comandi si eseguono dalla cartella della skill interessata. Dettagli completi: [docs/SKILLS.md](docs/SKILLS.md).

## Le quattro skill

| Skill | Che cosa fa |
|---|---|
| `cndp-submission` | Costruisce la pratica dall’inizio alla fine: individua il regime di ogni trattamento (moduli F211, F214, F112, F113, F118, F115), gestisce fornitori e trasferimenti all’estero, raccoglie i documenti di supporto, compila i moduli solo con fatti dimostrati, verifica la pratica prima dell’invio, poi guida il deposito, il monitoraggio e le modifiche. Alla fine produce il **perimetro dichiarato**. |
| `cndp-code-guard` | Mantiene il codice entro il perimetro dichiarato: dice all’agente di programmazione che cosa leggere e controllare prima di toccare dati personali, si ferma e propone una strada conforme quando una richiesta ne esce, sviluppa a porta chiusa ciò che non è ancora autorizzato e controlla il repository con uno script. |
| `cndp-user-protector` | Ti protegge dall’agente: ti avverte che legge più di quanto mostra e che ciò che legge arriva al suo fornitore, tiene fuori dalla sua portata i documenti coperti da un accordo di riservatezza (NDA), lo obbliga a impegnarsi per iscritto prima di ogni passaggio delicato, tiene un registro di prove concatenato e impone una procedura onesta dopo una lettura per errore. |
| `cndp-submission-humanizer` | Riscrive email e documenti in un linguaggio naturale e cortese, a nome della tua azienda e senza cambiare un solo fatto, ed elimina dagli allegati i metadati (autore, software, date e ore, tempo di modifica, commenti). |

Si completano a vicenda e ciascuna funziona anche da sola.

## Che cosa le skill non fanno

- Non firmano, inviano, pagano né accettano nulla al posto tuo.
- Non affermano alcun fatto senza prova e rifiutano retrodatazioni, dichiarazioni false e raccolte di dati prima della ricevuta (*récépissé*) della CNDP.
- Non promettono una conformità «garantita» né testi «non rilevabili»: puntano a una pratica esatta e chiara.
- L’impegno scritto dell’agente conserva traccia di ciò che ha annunciato e fatto. Non trasferisce a un’IA una responsabilità giuridica che non può assumersi.

## Installazione

Ogni skill è distribuita come ZIP (`cndp-submission.zip`, `cndp-code-guard.zip`, `cndp-user-protector.zip`, `cndp-submission-humanizer.zip`) e l’insieme come plugin (`cndp-all-in-one-plugin.zip`). Scaricali dalla [pagina delle release](https://github.com/ExtraPointTeam/cndp-all-in-one/releases) quando è pubblicata una versione, oppure creali con `python outils/construire-archives.py`.

**Claude** (web, desktop e mobile): apri «Customize» > «Skills» > «Add» > «Upload skill» e scegli lo ZIP (o il file `.skill`) di una skill. Ripeti per le altre, oppure carica `cndp-all-in-one-plugin.zip` con «Upload plugin». Per eseguire gli script, l’esecuzione del codice deve essere attiva nelle impostazioni di Claude.

**Claude Code:** decomprimi ogni archivio in `~/.claude/skills/`, in modo che ogni cartella (`cndp-submission`, …) contenga direttamente il proprio `SKILL.md`. In alternativa, da una copia locale di questo repository, esegui `/plugin marketplace add <percorso del repository>` e poi `/plugin install cndp-all-in-one@extra-point`. La protezione automatica dei documenti riservati (`cndp-user-protector`) si configura a parte e solo con il tuo consenso: vedi `skills/cndp-user-protector/references/journal-et-garde.md` §2.

**Sessioni cloud, Cowork, attività cloud pianificate e organizzazioni:** questi ambienti non leggono una cartella locale `~/.claude/skills/`. Carica le skill nell’account come sopra oppure, con un piano Team o Enterprise, chiedi a un proprietario di aggiungere `cndp-all-in-one-plugin.zip` in «Organization settings» > «Plugins & skills» perché i membri lo ricevano. Claude Code può anche installare direttamente da GitHub: `/plugin marketplace add ExtraPointTeam/cndp-all-in-one`, poi `/plugin install cndp-all-in-one@extra-point`. **Limiti del cloud:** la protezione automatica dei documenti riservati richiede un hook, offerto solo da Claude Code. In claude.ai, Cowork e ChatGPT valgono solo le regole scritte, e un file caricato in una sessione cloud viene inviato ai server del fornitore: non caricarvi documenti coperti da NDA. Gli script richiedono l’esecuzione del codice; senza una libreria PDF, segnalano un controllo parziale.

**ChatGPT:** le skill sono disponibili negli spazi di lavoro di ChatGPT abilitati (in base al piano e alle impostazioni dell’amministratore). Apri «Plugins» > scheda «Skills» > «Add» > «Upload from your computer» e scegli lo ZIP di una skill.

**Codex e altri agenti:** decomprimi gli archivi in `~/.agents/skills/` (Codex) o nella cartella delle skill del tuo agente.

## Esempi di richieste

- «Prepara la pratica CNDP per il mio sito web.»
- «Il mio provider di hosting è fuori dal Marocco: che cosa devo depositare presso la CNDP?»
- «Aggiungi Google Analytics al sito.» (Con `cndp-code-guard`, l’agente controlla prima il perimetro dichiarato.)
- «Leggi questo contratto con un fornitore.» (Con `cndp-user-protector`, l’agente verifica prima se è coperto da un NDA.)
- «Rendi più chiara questa email alla CNDP e ripulisci gli allegati.»

## Struttura del repository

```
skills/
├── cndp-submission/            pratica CNDP in dieci fasi, riferimenti, verifica
├── cndp-code-guard/            perimetro dichiarato, controllo del codice (garde_code.py)
├── cndp-user-protector/        avvertenze, NDA, registro concatenato, protezione, mascheramento
└── cndp-submission-humanizer/  scrittura, rimozione dei metadati, controllo dei fatti
docs/SKILLS.md                  documentazione dettagliata delle skill
plugin.json                     manifest «Agent Plugins» (ChatGPT, Codex)
.claude-plugin/                 manifest per Claude Code
outils/construire-archives.py   crea gli ZIP di distribuzione
.github/workflows/release.yml   pubblica una release al push di un tag
LICENSE                         licenza CC BY 4.0
CONFIDENTIALITE.md              informativa sulla privacy
CONDITIONS-UTILISATION.md       condizioni d’uso
SECURITY.md                     come segnalare una vulnerabilità
CONTRIBUTING.md                 come contribuire
CHANGELOG.md                    cronologia delle versioni
```

Gli script richiedono Python 3.9 o successivo e nessuna libreria obbligatoria. Per leggere i PDF, installa `pymupdf` o `pypdf`; senza, gli script lo segnalano e restituiscono un controllo parziale. Nessuno script effettua chiamate di rete.

## Dati personali

Le skill non includono alcun servizio online e non inviano nulla da sole: vengono eseguite nel tuo assistente, sui tuoi file. I dati che affidi loro sono trattati dal fornitore dell’assistente che usi, secondo le sue condizioni. Dettagli nell’[informativa sulla privacy](CONFIDENTIALITE.md).

## Aggiornamenti e segnalazioni

È cambiato un modulo, una delibera o un indirizzo? Segnalalo a Extra Point tramite i contatti pubblicati su https://www.extrapoint.ma, citando la pagina ufficiale e la relativa data, senza dati personali né documenti di alcuna pratica. Per una vulnerabilità di sicurezza, vedi [SECURITY.md](SECURITY.md).

**Contribuire:** i contributi sono benvenuti, secondo le regole di [CONTRIBUTING.md](CONTRIBUTING.md): nessun dato personale, test, un controllo prima della pull request e la responsabilità dei contributori e dei fork.

## Licenza ed editore

© 2026 Extra Point. Contenuto pubblicato con licenza [Creative Commons Attribuzione 4.0 Internazionale](https://creativecommons.org/licenses/by/4.0/) (file `LICENSE`). Ogni riutilizzo deve citare «CNDP All-in-One — Extra Point — CC BY 4.0», con un link alla licenza e l’indicazione delle modifiche apportate.

Extra Point — https://www.extrapoint.ma — [note legali](https://www.extrapoint.ma/legal-notices), [condizioni d’uso del sito](https://www.extrapoint.ma/terms-of-use), [informativa sulla privacy del sito](https://www.extrapoint.ma/privacy-policy), [avvertenza](https://www.extrapoint.ma/disclaimer).

***

<div dir="rtl" lang="ar">

#### العربية

# CNDP All-in-One

**حضّر ملفك لدى اللجنة الوطنية (القانون المغربي 09-08) وتحقق منه واحمِه مع وكيل الذكاء الاصطناعي، من الإيداع إلى الشيفرة.** [ابدأ في دقيقتين](#start-ar)

أربع مهارات (skills) لمساعدات الذكاء الاصطناعي: Claude وChatGPT وCodex، وكل وكيل يدعم المعيار المفتوح Agent Skills. ترافق هذه المهارات المقاولة أو الجمعية أو المهني المستقل في المغرب، من التصريح بمعالجات المعطيات ذات الطابع الشخصي لدى CNDP (اللجنة الوطنية لمراقبة حماية المعطيات ذات الطابع الشخصي، القانون رقم 09.08) إلى الشيفرة البرمجية لمنتَجه. وتحميك كذلك من المخاطر التي قد يسببها وكيل الذكاء الاصطناعي نفسه.

> **أداة مستقلة.** هذه المهارات ليست صادرة عن اللجنة الوطنية، ولم تصادق عليها ولا توصي بها. القرار بشأن أي ملف يعود إلى اللجنة وحدها، ولا يمكن لأي أداة أن تضمنه. النصوص والاستمارات تتغير، لذا فالمصدر الرسمي المحيَّن (cndp.ma والجريدة الرسمية) مقدَّم دائمًا على ما تتضمنه المهارات.

**التوثيق المفصَّل:** [docs/SKILLS.md](docs/SKILLS.md). تعليمات المهارات ورسائل البرامج النصية مكتوبة بالفرنسية، ويمكن للمساعد أن يحاورك بالعربية أو الفرنسية أو الإنجليزية.

<a id="start-ar"></a>

## ابدأ في دقيقتين

اختر السطر المناسب لأداتك. كل أمر يثبّت المهارات الأربع.

```
# واجهة أوامر عامة (Claude Code وCodex وCursor وCopilot ووكلاء آخرون)
npx skills add ExtraPointTeam/cndp-all-in-one --list   # list only
npx skills add ExtraPointTeam/cndp-all-in-one          # install

# GitHub CLI ‏(`gh skill`، ميزة تجريبية)
gh skill install ExtraPointTeam/cndp-all-in-one --all --agent claude-code --scope user

# إضافة Claude Code
/plugin marketplace add ExtraPointTeam/cndp-all-in-one
/plugin install cndp-all-in-one@extra-point
```

للتحقق قبل التثبيت: الأمر الأول يعرض المهارات دون تثبيت أي شيء. يرسل الأمر `skills` إحصاءات تثبيت مجهولة؛ يعطّلها `DISABLE_TELEMETRY=1`. وتتطلب البرامج النصية Python 3.

**Claude وChatGPT (الويب وسطح المكتب):** ارفع ملف ZIP من [صفحة الإصدارات](https://github.com/ExtraPointTeam/cndp-all-in-one/releases)، راجع قسم «التثبيت».

![لقطة من الطرفية: المهارات الأربع الموجودة في المستودع](docs/images/demo.svg)

## كيف تستعملها

لا حاجة إلى تعلّم أي أمر. ثبّت المهارات ثم خاطب وكيلك بكلمات بسيطة: تبدأ كل مهارة وحدها انطلاقًا مما تطلبه.

1. **ثبّت** بأحد الأوامر أعلاه.
2. **اطلب** من وكيلك، مثلًا: «حضّر ملف اللجنة الوطنية لموقعي.» أو «مزوّد الاستضافة خارج المغرب: ماذا يجب أن أودع؟» أو «أضف Google Analytics إلى الموقع.» أو «اقرأ عقد المزوّد هذا.» أو «اجعل هذه الرسالة إلى اللجنة أوضح ونظّف المرفقات.»
3. **أجب عن الاستبيان.** يطرح الوكيل أسئلته في قائمة واحدة مجمّعة، ولا يعمل إلا على وقائع مثبتة، ويتوقف قبل ما عليك فعله بنفسك (التوقيع والإرسال والدفع).
4. **تحقّق من النتيجة** بسكربتات كل مهارة (الجدول أدناه). رمز الخروج 0: لا شيء؛ 1: مشكلة؛ 2: الفحص مستحيل؛ 3: مراجعة لازمة.

![رسم توضيحي: حارس الشيفرة يردّ على طلب يتجاوز النطاق المصرَّح به](docs/images/usage.svg)

![مثال متحرك: محادثة بين مستخدم ووكيل ذكاء اصطناعي باستعمال المهارات الأربع](docs/images/demo-chat.gif)

| المهارة | ما تحصل عليه | تحقّق بنفسك |
|---|---|---|
| `cndp-submission` | الملف نموذجًا بنموذج، ثم النطاق المصرَّح به (`cndp-perimetre.json` و`PERIMETRE-DECLARE-CNDP.md`) | `python scripts/check_dossier.py --dossier <folder> --manifeste <manifest>` |
| `cndp-code-guard` | شيفرة تبقى داخل النطاق المصرَّح به؛ وأي طلب خارجه يتلقى الخيارات A أو B أو C | `python scripts/garde_code.py verifier --perimetre cndp-perimetre.json` |
| `cndp-user-protector` | وثائق NDA دون قراءة، والتزام كتابي، وسجل أدلة لا يُعبث به | `python scripts/journal.py verifier --journal <log>` |
| `cndp-submission-humanizer` | صياغة طبيعية ودقيقة، ومرفقات بلا بيانات وصفية عن المؤلف أو وقت التحرير | `python scripts/nettoyer_metadonnees.py inspecter <files>` |

تُنفَّذ الأوامر من مجلد المهارة المعنية. التفاصيل الكاملة: [docs/SKILLS.md](docs/SKILLS.md).

## المهارات الأربع

| المهارة | دورها |
|---|---|
| `cndp-submission` | تُعدّ الملف من البداية إلى النهاية: تحدد النظام القانوني لكل معالجة (الاستمارات F211 وF214 وF112 وF113 وF118 وF115)، وتعالج مسألة المتعاقدين ونقل المعطيات إلى الخارج، وتجمع الوثائق المثبتة، وتملأ الاستمارات بوقائع مثبتة فقط، وتدقق الملف قبل إرساله، ثم ترشدك في الإيداع والتتبع والتعديلات. وتُنتج في الأخير **النطاق المصرَّح به**. |
| `cndp-code-guard` | تُبقي الشيفرة داخل النطاق المصرَّح به: تحدد لوكيل البرمجة ما يجب قراءته والتحقق منه قبل المساس بأي معطى شخصي، وتتوقف وتقترح طريقًا مطابقًا للقانون عندما يخرج الطلب عن النطاق، وتبرمج ما لم يُرخَّص به بعدُ خلف «باب مغلق» (خاصية معطَّلة)، وتفحص المستودع ببرنامج نصي. |
| `cndp-user-protector` | تحميك من الوكيل: تنبهك إلى أنه يقرأ أكثر مما يُظهر وأن ما يقرؤه يصل إلى مزوِّده، وتُبقي الوثائق الخاضعة لاتفاقية عدم الإفشاء (NDA) بعيدة عنه، وتلزمه بتعهد مكتوب قبل كل خطوة حساسة، وتمسك سجل أدلة مترابط الحلقات، وتفرض مسطرة نزيهة بعد أي قراءة خاطئة. |
| `cndp-submission-humanizer` | تعيد صياغة الرسائل والوثائق بلغة طبيعية ولبقة باسم المقاولة دون تغيير أي واقعة، وتزيل من المرفقات بياناتها الوصفية (المؤلف والبرنامج والتواريخ ومدة التحرير والتعليقات). |

تتكامل هذه المهارات، ويمكن استعمال كل واحدة منها على حدة.

## ما لا تفعله المهارات

- لا توقّع ولا ترسل ولا تؤدي أي مبلغ ولا تقبل أي شيء نيابة عنك.
- لا تثبت أي واقعة دون دليل، وترفض تأريخ الوثائق بتاريخ سابق، والتصريحات الكاذبة، وجمع المعطيات قبل التوصل بوصل اللجنة (récépissé).
- لا تعدك بمطابقة «مضمونة» ولا بنص «يتعذر كشفه»، بل تسعى إلى ملف دقيق وواضح.
- التعهد المكتوب للوكيل يوثّق ما أعلن عنه وما قام به، لكنه لا ينقل إلى الذكاء الاصطناعي مسؤولية قانونية لا يستطيع تحملها.

## التثبيت

تُوزَّع كل مهارة في ملف ZIP ‏(`cndp-submission.zip` و`cndp-code-guard.zip` و`cndp-user-protector.zip` و`cndp-submission-humanizer.zip`)، وتُوزَّع المجموعة كاملة في صيغة إضافة (`cndp-all-in-one-plugin.zip`). نزّلها من [صفحة الإصدارات](https://github.com/ExtraPointTeam/cndp-all-in-one/releases) بعد نشر إصدار، أو أنشئها بنفسك بالأمر `python outils/construire-archives.py`.

**Claude** (الويب والحاسوب والهاتف): انتقل إلى «Customize» ثم «Skills» ثم «Add» ثم «Upload skill»، واختر ملف ZIP (أو ملف `.skill`) لإحدى المهارات، وكرر العملية مع الباقي، أو ارفع `cndp-all-in-one-plugin.zip` عبر «Upload plugin». يجب تفعيل تنفيذ الشيفرة في إعدادات Claude حتى تعمل البرامج النصية.

**Claude Code:** فك ضغط كل ملف في `~/.claude/skills/` بحيث يحتوي كل مجلد (`cndp-submission` وغيره) على ملف `SKILL.md` مباشرة. أو نفّذ، انطلاقًا من نسخة محلية لهذا المستودع، الأمر `/plugin marketplace add <path>` (مع مسار المستودع) ثم `/plugin install cndp-all-in-one@extra-point`. أما الحماية التلقائية للوثائق المحمية (`cndp-user-protector`) فتُضبط على حدة وبموافقتك فقط: راجع `skills/cndp-user-protector/references/journal-et-garde.md` §2.

**الجلسات السحابية وCowork والمهام السحابية المجدولة والمؤسسات:** لا تقرأ هذه البيئات مجلد `~/.claude/skills/` المحلي. ارفع المهارات إلى الحساب كما سبق، أو اطلب من مالك مؤسسة Team أو Enterprise إضافة `cndp-all-in-one-plugin.zip` في «Organization settings» ثم «Plugins & skills» ليحصل عليها الأعضاء. ويمكن لـ Claude Code التثبيت مباشرة من GitHub: `/plugin marketplace add ExtraPointTeam/cndp-all-in-one` ثم `/plugin install cndp-all-in-one@extra-point`. **حدود السحابة:** الحماية التلقائية للوثائق المحمية تحتاج إلى خطّاف (hook) لا يوفره سوى Claude Code. في claude.ai وCowork وChatGPT لا تسري سوى القواعد المكتوبة، وأي ملف يُرفع إلى جلسة سحابية يُرسل إلى خوادم المزوّد: لا ترفع إليها وثائق تغطيها اتفاقية عدم إفصاح (NDA). وتتطلب البرامج النصية تنفيذ الشيفرة؛ وبدون مكتبة PDF تنبّه إلى فحص جزئي.

**ChatGPT:** المهارات متاحة لمساحات عمل ChatGPT المؤهلة (حسب العرض وإعدادات المسؤول). انتقل إلى «Plugins» ثم تبويب «Skills» ثم «Add» ثم «Upload from your computer»، واختر ملف ZIP لإحدى المهارات.

**Codex والوكلاء الآخرون:** فك ضغط الملفات في `~/.agents/skills/` ‏(Codex) أو في مجلد المهارات الخاص بوكيلك.

## أمثلة على الطلبات

- «أعدّ ملف CNDP الخاص بموقعي الإلكتروني.»
- «مزوّد الاستضافة لديّ خارج المغرب: ما الذي يجب أن أودعه لدى اللجنة الوطنية؟»
- «أضف Google Analytics إلى الموقع.» (مع `cndp-code-guard` يتحقق الوكيل أولًا من النطاق المصرَّح به.)
- «اقرأ هذا العقد مع أحد المتعاقدين.» (مع `cndp-user-protector` يتحقق الوكيل أولًا مما إذا كان خاضعًا لاتفاقية عدم الإفشاء.)
- «اجعل هذه الرسالة الموجهة إلى اللجنة أوضح، ونظّف المرفقات.»

## محتوى المستودع

| المسار | محتواه |
|---|---|
| `skills/cndp-submission` | ملف اللجنة في عشر مراحل، ومراجع، وفحص الملف |
| `skills/cndp-code-guard` | النطاق المصرَّح به وحراسة الشيفرة (`garde_code.py`) |
| `skills/cndp-user-protector` | التنبيهات، وعدم الإفشاء، والسجل، والحماية، وإخفاء المعطيات |
| `skills/cndp-submission-humanizer` | الصياغة، وإزالة البيانات الوصفية، ومراقبة الوقائع |
| `docs/SKILLS.md` | التوثيق المفصَّل للمهارات |
| `plugin.json` و`.claude-plugin` | ملفات تعريف الإضافة |
| `outils/construire-archives.py` | إنشاء ملفات التوزيع |
| `.github/workflows/release.yml` | نشر إصدار عند دفع وسم (tag) |
| `LICENSE` | رخصة CC BY 4.0 |
| `CONFIDENTIALITE.md` | سياسة الخصوصية |
| `CONDITIONS-UTILISATION.md` | شروط الاستعمال |
| `SECURITY.md` | الإبلاغ عن ثغرة أمنية |
| `CONTRIBUTING.md` | كيفية المساهمة |
| `CHANGELOG.md` | سجل الإصدارات |

تتطلب البرامج النصية Python 3.9 أو أحدث، دون أي مكتبة إلزامية. لقراءة ملفات PDF ثبّت `pymupdf` أو `pypdf`؛ وفي غيابهما تنبهك البرامج إلى ذلك وتقدّم فحصًا جزئيًا. ولا يجري أي برنامج اتصالًا بالشبكة.

## المعطيات الشخصية

لا تتضمن المهارات أي خدمة على الإنترنت ولا ترسل شيئًا من تلقاء نفسها، بل تعمل داخل مساعدك وعلى ملفاتك. أما المعطيات التي تعهد بها إليها فيعالجها مزوّد المساعد الذي تستعمله وفق شروطه. للتفاصيل: [سياسة الخصوصية](CONFIDENTIALITE.md).

## التحديثات والإبلاغ

هل تغيرت استمارة أو مداولة أو عنوان؟ أبلغ Extra Point عبر وسائل الاتصال المنشورة على https://www.extrapoint.ma مع ذكر الصفحة الرسمية وتاريخها، دون أي معطى شخصي ودون أي وثيقة من ملف. وللإبلاغ عن ثغرة أمنية راجع [SECURITY.md](SECURITY.md).

**المساهمة:** المساهمات مرحَّب بها وفق قواعد [CONTRIBUTING.md](CONTRIBUTING.md): لا معطيات شخصية، واختبارات، وفحص قبل طلب الدمج، ومسؤولية المساهمين والنسخ (forks).

## الرخصة والناشر

© 2026 Extra Point. المحتوى منشور برخصة [المشاع الإبداعي: نَسب المصنَّف 4.0 دولي](https://creativecommons.org/licenses/by/4.0/) (الملف `LICENSE`). على كل إعادة استعمال أن تذكر «CNDP All-in-One — Extra Point — CC BY 4.0» مع رابط الرخصة وبيان التعديلات.

Extra Point — https://www.extrapoint.ma — [البيانات القانونية](https://www.extrapoint.ma/legal-notices)، [شروط استعمال الموقع](https://www.extrapoint.ma/terms-of-use)، [سياسة خصوصية الموقع](https://www.extrapoint.ma/privacy-policy)، [إخلاء المسؤولية](https://www.extrapoint.ma/disclaimer).

</div>
