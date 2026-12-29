***

#### English

# CNDP All-in-One

## Version history

### 1.5.0 — 29 December 2026

- `cndp-submission`: new method to collect exact provider facts from the start (identity sheet, official registries, identifier type per jurisdiction, related companies, refusals and silence), with a model message announcing what will be declared.
- Writing rules drawn from the CNDP's requests: one commitment per provider, exact head office and storage location, exact identifier type, short purpose, detailed information notice with room for the authorization number.
- Oral remarks from the CNDP: record them, correct only what is asked, never modify signed files, check each point.

### 1.4.1 — 29 December 2026

- `cndp-submission`: e-mail and WhatsApp filings now cover what people send on their own initiative: categories declared as not requested, offences excluded (art. 49), ten-year retention for a trader's business correspondence (Commercial Code, art. 26), mail policy recommended.
- F118: “En cours” goes in the column that matches the base filing (receipt or authorization). PDF forms: Yes/No choices must be stored as PDF names, or the signing service may refuse the file; check of the signed files. List the impacts of each possible CNDP answer before it arrives.
- `cndp-code-guard`: one gate per filing and per purpose, never named after the form number alone.

### 1.4.0 — 28 December 2026

- `cndp-submission`: e-mail and WhatsApp now have their own filings, generic for the whole business: “Gestion des courriers” (F113 or F214, deliberation D-113-2020) and “Gestion des clients” through WhatsApp (F112). This replaces the earlier reading that treated WhatsApp as a plain telephone operator.
- New list of the corrections the CNDP asks for in practice: short names, a single purpose per provider, full provider identity, the commitment on legal continuity for transfers.

### 1.3.7 — 24 December 2026

- Filing channels: shorter wording.

### 1.3.6 — 24 December 2026

- Filing e-mail: it now goes, in one message, to `notification@cndp.ma` and, by precaution, to `contact@cndp.ma`, `fo-cndp@cndp.ma` and `qualite-gestion-notification@cndp.ma`.

### 1.3.5 — 24 December 2026

- Filing channels: the four channels the CNDP now lists (e-mail, the CNDP FORMS platform, the digital bureau d'ordre, the head office) are recorded in `cndp-submission`. By precaution the filing e-mail goes to both `notification@cndp.ma` and `contact@cndp.ma`, in one message, with a copy address to check that it left. The CNDP FORMS address did not answer on 24 December 2026; the skill says so.
- Sanctions: the list of offences and penalties was compared line by line with the CNDP's official list (15 offences). Missing details were added: continuing after a withdrawal (art. 52), re-use of retained data (art. 55), negligence, seizure of equipment and erasure of data (art. 61), the definition of repeat offence (art. 65). `cndp-code-guard` now carries the full list, so it works without `cndp-submission`, and the table of requests to refuse (`cndp-user-protector`, `cndp-submission`) covers four more requests. The welcome message now states what is at stake.

### 1.3.4 — 21 December 2026

- README: the animated example now comes right after the summary line, above the fold. The static illustration of the same scene was removed from “How to use it”.

### 1.3.3 — 21 December 2026

- README: an animated example (`docs/images/demo-chat.gif`), a fictional conversation between a user and an AI agent showing the filing, the code guard and the email rewrite.

### 1.3.2 — 21 December 2026

- README: a banner at the top, a “How to use it” section (install, ask in plain words, answer the questionnaire, check with the scripts) with a table of what each skill gives you and the command to check it, and an illustration of the code guard answering an out-of-scope request.

### 1.3.1 — 21 December 2026

- README: a “Start in 2 minutes” section with copy-and-paste commands for the universal `skills` command line (Claude Code, Codex, Cursor, Copilot and other agents), the GitHub CLI (`gh skill`) and the Claude Code plugin, a one-sentence summary and a terminal capture. The repository layout was checked against the open Agent Skills specification (names, descriptions, folders): no change needed in the skills.

### 1.3.0 — 20 December 2026

- Contributing guide (CONTRIBUTING.md): how to propose a change, the rules to follow (no personal data, no secret, official legal sources, tests, five languages, CC BY 4.0), the check before a pull request, and the responsibility of contributors and of forks. Terms of use, item 11, state that Extra Point is not responsible for third-party contributions, forks or derived packages.
- New script `outils/verifier-contribution.py`: detects e-mail addresses, phone numbers, workstation paths, secrets and commit identities that are not GitHub “noreply” addresses, without printing the value found. A pull request template, a code-owner file and an automatic check on every pull request complete it.

### 1.2.2 — 20 December 2026

- Static analysis (SonarQube, Semgrep, gitleaks): no bug, vulnerability or secret. Seven regular expressions that could slow down on crafted input are now bounded (e-mail addresses, Office relationship parts, HTML links, revision identifiers). No change in behaviour on normal documents.

### 1.2.1 — 20 December 2026

- Documentation: installation for cloud sessions, Cowork, scheduled cloud tasks and organizations (account upload, organization deployment by an Owner, direct install from GitHub); Claude upload steps aligned with the current interface (“Add” > “Upload skill”, `.skill` accepted).
- `cndp-user-protector`: on claude.ai, Cowork and ChatGPT there is no hook, so the automatic guard is declined by default, and the skill warns not to upload NDA-covered documents to a cloud session.

### 1.2.0 — 20 December 2026

- Corrections following a full code review of the scripts.
- `check_dossier.py`: a file listed in `reutilisations` and attached to several emails is no longer reported as a duplicate; each review request is printed once.
- `garde_nda.py`: file names such as “secretariat” or “secretaire” are no longer taken for a confidentiality marker; “secret”, “secrets” and “NDA” stay detected.
- `garde_code.py`: a derogation citing “art. 120” or “art. 249” no longer passes for Article 12 or 49 (exact article number); 11 more trackers detected (HubSpot, Cloudflare Web Analytics, Google Maps, YouTube embed, X pixel, Pinterest, Snap, Zendesk, Mailchimp, Brevo, Vercel Analytics).
- `nettoyer_metadonnees.py`: files are always closed after reading or writing.
- Three new automated tests (28 in total).

### 1.1.0 — 20 December 2026

- Corrections following a legal, privacy and code audit of the four skills.
- Legal content: confidentiality first, then facts; four states for a fact (proven, not proven, unknown, not applicable); scope and exceptions checked before choosing a form; health data (Article 22) completed; provider countries separated into confirmed, possible and unknown; a blocking non-compliance can no longer be accepted as a risk; validation of the file by a Moroccan lawyer or jurist recommended before filing.
- `check_dossier.py`: paths confined to the file folder, empty manifest refused, pages without text and images require a review, tolerances bound to a file fingerprint. **Manifest format changed**: see `references/depot-et-suivi.md` §3.
- `garde_code.py`: reads the indexed content, stricter scope schema (`chemins`, `derogation`, one transfer per recipient and country), no line content printed, `--strict` option.
- `garde_nda.py`, `journal.py`, `masquer.py`: nested rules are combined, empty calls are blocked, `@strict` mode; the log is created with `init` and protected by a lock; no existing file is overwritten.
- `nettoyer_metadonnees.py`, `verifier_texte.py`: signed, C2PA-certified or active-content files are not modified; units, signs and negations are checked.
- Exit codes of the checking scripts: 0 nothing found, 1 problem, 2 check impossible, 3 review required.
- Automated tests run on Linux and Windows before any release.

### 1.0.0 — 20 December 2026

- First release of “CNDP All-in-One”, a family of four skills.
- `cndp-submission`: builds the filing; refers to the companion skills and produces the declared scope as soon as the filing is made (`cndp-perimetre.json`, `PERIMETRE-DECLARE-CNDP.md`).
- `cndp-code-guard`: keeps code within the declared scope, seven questions before any change that affects a person, closed gate for what is not yet approved, `garde_code.py` script.
- `cndp-user-protector`: opening warning, protection of documents under NDA, written commitment from the agent, chained evidence log with a seal, procedure after an accidental read, local masking of personal data, guard hook for agents that support it.
- `cndp-submission-humanizer`: natural, courteous writing without changing a fact, fact comparison between two versions, metadata removal from Office, PDF and image files.
- Documentation and legal pages in five languages (English, French, Spanish, Italian, Arabic).
- Archives published automatically when a version tag is pushed (`.github/workflows/release.yml`).

***

#### Français

# CNDP All-in-One

## Historique des versions

### 1.5.0 — 29 décembre 2026

- `cndp-submission` : nouvelle méthode pour réunir dès le départ les informations exactes des prestataires (fiche d'identité, registres officiels, type d'identifiant selon la juridiction, société liée, refus et silence), avec un modèle de message annonçant ce qui sera déclaré.
- Règles de rédaction tirées des demandes de la CNDP : un engagement par prestataire, siège et lieu de stockage exacts, type d'identifiant exact, finalité courte, mention d'information détaillée avec la place du numéro d'autorisation.
- Remarques orales de la CNDP : les consigner, ne corriger que ce qui est demandé, ne jamais modifier les fichiers signés, contrôler chaque point.

### 1.4.1 — 29 décembre 2026

- `cndp-submission` : les dossiers messagerie et WhatsApp couvrent ce que les personnes envoient d'elles-mêmes : catégories déclarées comme non demandées, infractions exclues (art. 49), dix ans pour la correspondance commerciale d'un commerçant (Code de commerce, art. 26), politique de gestion des courriers recommandée.
- F118 : « En cours » va dans la colonne qui correspond à la formalité de base (récépissé ou autorisation). Formulaires PDF : les choix Oui / Non s'enregistrent comme des noms PDF, sinon le service de signature peut refuser le fichier ; contrôle des fichiers signés. Impacts de chaque réponse possible de la CNDP listés avant sa réception.
- `cndp-code-guard` : une porte par formalité et par finalité, jamais nommée d'après le seul numéro du formulaire.

### 1.4.0 — 28 décembre 2026

- `cndp-submission` : la messagerie et WhatsApp ont chacune leur dossier, générique pour toute l'activité : « Gestion des courriers » (F113 ou F214, délibération D-113-2020) et « Gestion des clients » par WhatsApp (F112). Cela remplace la lecture qui assimilait WhatsApp à un simple opérateur téléphonique.
- Nouvelle liste des corrections que la CNDP demande en pratique : noms courts, une seule finalité par prestataire, identité complète du prestataire, engagement sur la continuité juridique pour les transferts.

### 1.3.7 — 24 décembre 2026

- Canaux de dépôt : formulation resserrée.

### 1.3.6 — 24 décembre 2026

- Courriel de dépôt : il part désormais, en un seul message, à `notification@cndp.ma` et, par précaution, à `contact@cndp.ma`, `fo-cndp@cndp.ma` et `qualite-gestion-notification@cndp.ma`.

### 1.3.5 — 24 décembre 2026

- Canaux de dépôt : les quatre canaux que la CNDP indique désormais (courriel, plateforme CNDP FORMS, bureau d'ordre digital, siège) sont consignés dans `cndp-submission`. Par précaution, le courriel de dépôt part à `notification@cndp.ma` et à `contact@cndp.ma`, dans un seul message, avec une adresse en copie pour vérifier qu'il est parti. L'adresse de CNDP FORMS ne répondait pas le 24 décembre 2026 : le skill le dit.
- Sanctions : la liste des infractions et des peines a été comparée ligne à ligne à la liste officielle de la CNDP (15 infractions). Détails manquants ajoutés : poursuite de l'activité après un retrait (art. 52), réutilisation de données conservées (art. 55), négligence, saisie du matériel et effacement des données (art. 61), définition de la récidive (art. 65). `cndp-code-guard` porte désormais la liste complète et fonctionne sans `cndp-submission` ; le tableau des demandes à refuser (`cndp-user-protector`, `cndp-submission`) couvre quatre demandes de plus. Le message d'accueil dit maintenant ce qui est en jeu.

### 1.3.4 — 21 décembre 2026

- README : l'exemple animé suit désormais directement la phrase de présentation, sans avoir à défiler. L'illustration statique de la même scène a été retirée de « Comment l'utiliser ».

### 1.3.3 — 21 décembre 2026

- README : un exemple animé (`docs/images/demo-chat.gif`), conversation fictive entre un utilisateur et un agent d'IA montrant le dossier, le garde du code et la réécriture d'un courriel.

### 1.3.2 — 21 décembre 2026

- README : un bandeau en tête, une section « Comment l'utiliser » (installer, demander en mots simples, répondre au questionnaire, contrôler avec les scripts) avec un tableau de ce que chaque skill apporte et de la commande de contrôle, et une illustration du garde du code face à une demande hors périmètre.

### 1.3.1 — 21 décembre 2026

- README : une section « Démarrer en 2 minutes » avec des commandes à copier pour la ligne de commande universelle `skills` (Claude Code, Codex, Cursor, Copilot et autres agents), le GitHub CLI (`gh skill`) et le plugin Claude Code, une phrase de présentation et une capture de terminal. La structure du dépôt a été vérifiée au regard de la spécification ouverte Agent Skills (noms, descriptions, dossiers) : aucune modification nécessaire dans les skills.

### 1.3.0 — 20 décembre 2026

- Guide de contribution (CONTRIBUTING.md) : comment proposer une modification, les règles à respecter (aucune donnée personnelle, aucun secret, sources juridiques officielles, tests, cinq langues, CC BY 4.0), le contrôle avant une pull request, et la responsabilité des contributeurs et des forks. Les conditions d'utilisation, point 11, précisent qu'Extra Point n'est pas responsable des contributions de tiers, des forks ni des paquets dérivés.
- Nouveau script `outils/verifier-contribution.py` : détecte adresses électroniques, numéros de téléphone, chemins de poste de travail, secrets et identités de commit qui ne sont pas des adresses « noreply » de GitHub, sans afficher la valeur trouvée. Un modèle de pull request, un fichier de propriétaires du code et un contrôle automatique à chaque pull request le complètent.

### 1.2.2 — 20 décembre 2026

- Analyse statique (SonarQube, Semgrep, gitleaks) : aucun bogue, aucune vulnérabilité, aucun secret. Sept expressions régulières qui pouvaient ralentir sur une entrée forgée sont désormais bornées (adresses électroniques, relations Office, liens HTML, identifiants de révision). Aucun changement de comportement sur des documents normaux.

### 1.2.1 — 20 décembre 2026

- Documentation : installation pour les sessions cloud, Cowork, les tâches cloud planifiées et les organisations (téléversement dans le compte, déploiement par un propriétaire, installation directe depuis GitHub) ; étapes de téléversement Claude alignées sur l'interface actuelle (« Add » > « Upload skill », `.skill` accepté).
- `cndp-user-protector` : sur claude.ai, Cowork et ChatGPT il n'existe pas de crochet, la garde automatique est donc écartée d'office, et le skill avertit de ne pas téléverser de document couvert par un NDA dans une session cloud.

### 1.2.0 — 20 décembre 2026

- Corrections issues d'une revue complète du code des scripts.
- `check_dossier.py` : un fichier listé dans `reutilisations` et joint à plusieurs courriels n'est plus signalé comme doublon ; chaque demande de revue est affichée une seule fois.
- `garde_nda.py` : les noms de fichiers comme « secretariat » ou « secretaire » ne sont plus pris pour un marqueur de confidentialité ; « secret », « secrets » et « NDA » restent détectés.
- `garde_code.py` : une dérogation citant « art. 120 » ou « art. 249 » ne vaut plus pour l'article 12 ou 49 (numéro d'article exact) ; 11 traceurs de plus détectés (HubSpot, Cloudflare Web Analytics, Google Maps, YouTube intégré, pixel X, Pinterest, Snap, Zendesk, Mailchimp, Brevo, Vercel Analytics).
- `nettoyer_metadonnees.py` : les fichiers sont toujours refermés après lecture ou écriture.
- Trois nouveaux tests automatisés (28 au total).

### 1.1.0 — 20 décembre 2026

- Corrections issues d’un audit juridique, de confidentialité et du code des quatre skills.
- Fond juridique : la confidentialité d’abord, puis les faits ; quatre états pour un fait (prouvé, non prouvé, inconnu, non applicable) ; champ de la loi et exceptions vérifiés avant de choisir un formulaire ; données de santé (art. 22) complétées ; pays des prestataires séparés en confirmés, possibles et inconnus ; une non-conformité bloquante ne s’accepte plus comme un risque ; validation du dossier par un avocat ou un juriste marocain recommandée avant le dépôt.
- `check_dossier.py` : chemins confinés au dossier, manifeste vide refusé, pages sans texte et images soumises à revue, tolérances liées à l’empreinte d’un fichier. **Format du manifeste modifié** : voir `references/depot-et-suivi.md` §3.
- `garde_code.py` : lecture du contenu indexé, schéma du périmètre plus strict (`chemins`, `derogation`, un transfert par destinataire et par pays), aucun contenu de ligne affiché, option `--strict`.
- `garde_nda.py`, `journal.py`, `masquer.py` : règles imbriquées cumulées, appels vides bloqués, mode `@strict` ; journal créé par `init` et protégé par un verrou ; aucun fichier existant écrasé.
- `nettoyer_metadonnees.py`, `verifier_texte.py` : les fichiers signés, certifiés C2PA ou à contenu actif ne sont pas modifiés ; unités, signes et négations contrôlés.
- Codes de sortie des scripts de contrôle : 0 rien à signaler, 1 anomalie, 2 contrôle impossible, 3 revue requise.
- Tests automatiques exécutés sous Linux et Windows avant toute publication.

### 1.0.0 — 20 décembre 2026

- Première publication de « CNDP All-in-One », une famille de quatre skills.
- `cndp-submission` : constitue le dossier ; renvoie aux skills compagnons et produit, dès le dépôt, le périmètre déclaré (`cndp-perimetre.json`, `PERIMETRE-DECLARE-CNDP.md`).
- `cndp-code-guard` : garde du code dans le périmètre déclaré, sept questions avant toute modification touchant une personne, porte fermée pour ce qui n’est pas encore accordé, script `garde_code.py`.
- `cndp-user-protector` : avertissement de départ, garde des documents sous NDA, engagement écrit de l’agent, journal de preuves chaîné avec sceau, procédure après une lecture par erreur, masquage local des données de personnes, crochet de garde pour les agents qui l’acceptent.
- `cndp-submission-humanizer` : rédaction naturelle et courtoise sans changer un fait, contrôle des faits entre deux versions, retrait des métadonnées des fichiers Office, PDF et images.
- Documentation et pages juridiques en cinq langues (anglais, français, espagnol, italien, arabe).
- Publication automatique des archives à la pose d’une étiquette de version (`.github/workflows/release.yml`).

***

#### Español

# CNDP All-in-One

## Historial de versiones

### 1.5.0 — 29 de diciembre de 2026

- `cndp-submission`: nuevo método para reunir desde el principio los datos exactos de los proveedores (ficha de identidad, registros oficiales, tipo de identificador según la jurisdicción, sociedad vinculada, negativa y silencio), con un modelo de mensaje que anuncia lo que se declarará.
- Reglas de redacción extraídas de las peticiones de la CNDP: un compromiso por proveedor, sede y lugar de almacenamiento exactos, tipo de identificador exacto, finalidad breve, nota informativa detallada con espacio para el número de autorización.
- Observaciones orales de la CNDP: anotarlas, corregir solo lo pedido, no modificar nunca los archivos firmados, comprobar cada punto.

### 1.4.1 — 29 de diciembre de 2026

- `cndp-submission`: los expedientes de correo electrónico y WhatsApp cubren lo que las personas envían por iniciativa propia: categorías declaradas como no solicitadas, infracciones excluidas (art. 49), diez años para la correspondencia comercial de un comerciante (Código de Comercio, art. 26), política de gestión del correo recomendada.
- F118: «En cours» va en la columna que corresponde al trámite de base (recibo o autorización). Formularios PDF: las opciones Sí / No se guardan como nombres PDF; de lo contrario, el servicio de firma puede rechazar el archivo; control de los archivos firmados. Impactos de cada respuesta posible de la CNDP enumerados antes de recibirla.
- `cndp-code-guard`: una puerta por trámite y por finalidad, nunca nombrada solo por el número del formulario.

### 1.4.0 — 28 de diciembre de 2026

- `cndp-submission`: el correo electrónico y WhatsApp tienen cada uno su expediente, genérico para toda la actividad: «Gestion des courriers» (F113 o F214, deliberación D-113-2020) y «Gestion des clients» por WhatsApp (F112). Sustituye la lectura que equiparaba WhatsApp a un simple operador telefónico.
- Nueva lista de las correcciones que la CNDP pide en la práctica: nombres cortos, una sola finalidad por proveedor, identidad completa del proveedor, compromiso de continuidad jurídica para las transferencias.

### 1.3.7 — 24 de diciembre de 2026

- Canales de depósito: redacción más breve.

### 1.3.6 — 24 de diciembre de 2026

- Correo de depósito: ahora se envía, en un solo mensaje, a `notification@cndp.ma` y, por precaución, a `contact@cndp.ma`, `fo-cndp@cndp.ma` y `qualite-gestion-notification@cndp.ma`.

### 1.3.5 — 24 de diciembre de 2026

- Canales de depósito: los cuatro canales que ahora indica la CNDP (correo electrónico, plataforma CNDP FORMS, oficina de registro digital, sede) quedan recogidos en `cndp-submission`. Por precaución, el correo de depósito se envía a `notification@cndp.ma` y a `contact@cndp.ma`, en un solo mensaje, con una dirección en copia para comprobar que ha salido. La dirección de CNDP FORMS no respondía el 24 de diciembre de 2026: el skill lo indica.
- Sanciones: la lista de infracciones y penas se ha comparado línea por línea con la lista oficial de la CNDP (15 infracciones). Se han añadido los detalles que faltaban: continuar la actividad tras una retirada (art. 52), reutilización de datos conservados (art. 55), negligencia, incautación del material utilizado y borrado de datos (art. 61), definición de reincidencia (art. 65). `cndp-code-guard` incluye ahora la lista completa y funciona sin `cndp-submission`; la tabla de peticiones que se rechazan (`cndp-user-protector`, `cndp-submission`) cubre cuatro peticiones más. El mensaje de bienvenida indica ahora lo que está en juego.

### 1.3.4 — 21 de diciembre de 2026

- README: el ejemplo animado va ahora justo después de la frase de presentación, sin necesidad de desplazarse. Se retiró de «Cómo usarlo» la ilustración estática de la misma escena.

### 1.3.3 — 21 de diciembre de 2026

- README: un ejemplo animado (`docs/images/demo-chat.gif`), conversación ficticia entre un usuario y un agente de IA que muestra el expediente, el guardián del código y la reescritura de un correo.

### 1.3.2 — 21 de diciembre de 2026

- README: un banner en la cabecera, una sección «Cómo usarlo» (instalar, pedir con palabras sencillas, responder al cuestionario, comprobar con los scripts) con una tabla de lo que aporta cada skill y del comando de comprobación, y una ilustración del guardián del código ante una petición fuera del ámbito.

### 1.3.1 — 21 de diciembre de 2026

- README: una sección «Empezar en 2 minutos» con comandos para copiar para la línea de comandos universal `skills` (Claude Code, Codex, Cursor, Copilot y otros agentes), el GitHub CLI (`gh skill`) y el plugin de Claude Code, una frase de presentación y una captura de terminal. Se comprobó la estructura del repositorio con la especificación abierta Agent Skills (nombres, descripciones, carpetas): no hizo falta cambiar nada en las skills.

### 1.3.0 — 20 de diciembre de 2026

- Guía de contribución (CONTRIBUTING.md): cómo proponer un cambio, las reglas que se deben respetar (ningún dato personal, ningún secreto, fuentes jurídicas oficiales, pruebas, cinco idiomas, CC BY 4.0), la comprobación antes de una pull request y la responsabilidad de los colaboradores y de los forks. Las condiciones de uso, punto 11, precisan que Extra Point no es responsable de las contribuciones de terceros, de los forks ni de los paquetes derivados.
- Nuevo script `outils/verifier-contribution.py`: detecta direcciones de correo, números de teléfono, rutas de equipo, secretos e identidades de commit que no sean direcciones «noreply» de GitHub, sin mostrar el valor encontrado. Lo completan una plantilla de pull request, un archivo de propietarios del código y una comprobación automática en cada pull request.

### 1.2.2 — 20 de diciembre de 2026

- Análisis estático (SonarQube, Semgrep, gitleaks): ningún error, vulnerabilidad ni secreto. Siete expresiones regulares que podían ralentizarse con una entrada manipulada ahora tienen límites (direcciones de correo, relaciones de Office, enlaces HTML, identificadores de revisión). Sin cambios de comportamiento en documentos normales.

### 1.2.1 — 20 de diciembre de 2026

- Documentación: instalación para sesiones en la nube, Cowork, tareas programadas en la nube y organizaciones (subida a la cuenta, despliegue por un propietario, instalación directa desde GitHub); pasos de subida de Claude alineados con la interfaz actual («Add» > «Upload skill», se acepta `.skill`).
- `cndp-user-protector`: en claude.ai, Cowork y ChatGPT no existe gancho (hook), así que la protección automática se descarta por defecto y la skill advierte de no subir documentos cubiertos por un NDA a una sesión en la nube.

### 1.2.0 — 20 de diciembre de 2026

- Correcciones tras una revisión completa del código de los scripts.
- `check_dossier.py`: un archivo indicado en `reutilisations` y adjunto a varios correos ya no se señala como duplicado; cada solicitud de revisión se muestra una sola vez.
- `garde_nda.py`: nombres de archivo como «secretariat» o «secretaire» ya no se toman por un marcador de confidencialidad; «secret», «secrets» y «NDA» siguen detectándose.
- `garde_code.py`: una excepción que cita «art. 120» o «art. 249» ya no vale para el artículo 12 o 49 (número exacto de artículo); 11 rastreadores más detectados (HubSpot, Cloudflare Web Analytics, Google Maps, YouTube incrustado, píxel de X, Pinterest, Snap, Zendesk, Mailchimp, Brevo, Vercel Analytics).
- `nettoyer_metadonnees.py`: los archivos se cierran siempre tras leerse o escribirse.
- Tres nuevas pruebas automatizadas (28 en total).

### 1.1.0 — 20 de diciembre de 2026

- Correcciones derivadas de una auditoría jurídica, de confidencialidad y del código de las cuatro skills.
- Contenido jurídico: primero la confidencialidad, después los hechos; cuatro estados para un hecho (probado, no probado, desconocido, no aplicable); ámbito de la ley y excepciones revisados antes de elegir un formulario; datos de salud (art. 22) completados; países de los proveedores separados en confirmados, posibles y desconocidos; un incumplimiento bloqueante ya no puede aceptarse como riesgo; se recomienda que un abogado o jurista marroquí valide el expediente antes de presentarlo.
- `check_dossier.py`: rutas limitadas a la carpeta, manifiesto vacío rechazado, páginas sin texto e imágenes sujetas a revisión, tolerancias vinculadas a la huella de un archivo. **El formato del manifiesto cambia**: ver `references/depot-et-suivi.md` §3.
- `garde_code.py`: lee el contenido preparado, esquema de perímetro más estricto (`chemins`, `derogation`, una transferencia por destinatario y país), no muestra contenido de líneas, opción `--strict`.
- `garde_nda.py`, `journal.py`, `masquer.py`: las reglas anidadas se acumulan, las llamadas vacías se bloquean, modo `@strict`; el registro se crea con `init` y se protege con un bloqueo; no se sobrescribe ningún archivo existente.
- `nettoyer_metadonnees.py`, `verifier_texte.py`: los archivos firmados, certificados C2PA o con contenido activo no se modifican; se comprueban unidades, signos y negaciones.
- Códigos de salida de los scripts de control: 0 sin observaciones, 1 problema, 2 control imposible, 3 revisión necesaria.
- Pruebas automáticas en Linux y Windows antes de cualquier publicación.

### 1.0.0 — 20 de diciembre de 2026

- Primera publicación de «CNDP All-in-One», una familia de cuatro skills.
- `cndp-submission`: prepara el expediente; remite a las skills complementarias y genera, desde la presentación, el perímetro declarado (`cndp-perimetre.json`, `PERIMETRE-DECLARE-CNDP.md`).
- `cndp-code-guard`: mantiene el código dentro del perímetro declarado, siete preguntas antes de cualquier cambio que afecte a una persona, puerta cerrada para lo que aún no está autorizado, script `garde_code.py`.
- `cndp-user-protector`: advertencia inicial, protección de documentos sujetos a NDA, compromiso escrito del agente, registro de pruebas encadenado y sellado, procedimiento tras una lectura por error, enmascaramiento local de datos personales, gancho de protección para los agentes que lo admiten.
- `cndp-submission-humanizer`: redacción natural y cortés sin cambiar ningún hecho, comparación de hechos entre dos versiones, borrado de metadatos en archivos de Office, PDF e imágenes.
- Documentación y páginas legales en cinco idiomas (inglés, francés, español, italiano y árabe).
- Publicación automática de los archivos al subir una etiqueta de versión (`.github/workflows/release.yml`).

***

#### Italiano

# CNDP All-in-One

## Cronologia delle versioni

### 1.5.0 — 29 dicembre 2026

- `cndp-submission`: nuovo metodo per raccogliere fin dall'inizio i dati esatti dei fornitori (scheda identificativa, registri ufficiali, tipo di identificativo secondo la giurisdizione, società collegata, rifiuto e silenzio), con un modello di messaggio che annuncia cosa sarà dichiarato.
- Regole di redazione tratte dalle richieste della CNDP: un impegno per fornitore, sede e luogo di conservazione esatti, tipo di identificativo esatto, finalità breve, informativa dettagliata con lo spazio per il numero di autorizzazione.
- Osservazioni orali della CNDP: annotarle, correggere solo quanto richiesto, non modificare mai i file firmati, verificare ogni punto.

### 1.4.1 — 29 dicembre 2026

- `cndp-submission`: i fascicoli per posta elettronica e WhatsApp coprono ciò che le persone inviano di propria iniziativa: categorie dichiarate come non richieste, reati esclusi (art. 49), dieci anni per la corrispondenza commerciale di un commerciante (Codice di commercio, art. 26), politica di gestione della corrispondenza raccomandata.
- F118: «En cours» va nella colonna che corrisponde alla pratica di base (ricevuta o autorizzazione). Moduli PDF: le scelte Sì / No vanno salvate come nomi PDF, altrimenti il servizio di firma può rifiutare il file; controllo dei file firmati. Impatti di ogni possibile risposta della CNDP elencati prima di riceverla.
- `cndp-code-guard`: una porta per pratica e per finalità, mai denominata solo con il numero del modulo.

### 1.4.0 — 28 dicembre 2026

- `cndp-submission`: la posta elettronica e WhatsApp hanno ciascuno il proprio fascicolo, generico per tutta l'attività: «Gestion des courriers» (F113 o F214, delibera D-113-2020) e «Gestion des clients» tramite WhatsApp (F112). Sostituisce la lettura che equiparava WhatsApp a un semplice operatore telefonico.
- Nuovo elenco delle correzioni che la CNDP chiede nella pratica: nomi brevi, una sola finalità per fornitore, identità completa del fornitore, impegno sulla continuità giuridica per i trasferimenti.

### 1.3.7 — 24 dicembre 2026

- Canali di deposito: testo più breve.

### 1.3.6 — 24 dicembre 2026

- E-mail di deposito: ora parte, in un unico messaggio, verso `notification@cndp.ma` e, per precauzione, verso `contact@cndp.ma`, `fo-cndp@cndp.ma` e `qualite-gestion-notification@cndp.ma`.

### 1.3.5 — 24 dicembre 2026

- Canali di deposito: i quattro canali che la CNDP indica ora (e-mail, piattaforma CNDP FORMS, ufficio di protocollo digitale, sede) sono riportati in `cndp-submission`. Per precauzione, l'e-mail di deposito parte verso `notification@cndp.ma` e `contact@cndp.ma`, in un unico messaggio, con un indirizzo in copia per verificare che sia partita. L'indirizzo di CNDP FORMS non rispondeva il 24 dicembre 2026: lo skill lo segnala.
- Sanzioni: l'elenco delle infrazioni e delle pene è stato confrontato riga per riga con l'elenco ufficiale della CNDP (15 infrazioni). Sono stati aggiunti i dettagli mancanti: prosecuzione dell'attività dopo un ritiro (art. 52), riutilizzo di dati conservati (art. 55), negligenza, sequestro del materiale e cancellazione dei dati (art. 61), definizione di recidiva (art. 65). `cndp-code-guard` contiene ora l'elenco completo e funziona senza `cndp-submission`; la tabella delle richieste da rifiutare (`cndp-user-protector`, `cndp-submission`) copre quattro richieste in più. Il messaggio di benvenuto indica ora che cosa è in gioco.

### 1.3.4 — 21 dicembre 2026

- README: l'esempio animato segue ora subito la frase di presentazione, senza dover scorrere. L'illustrazione statica della stessa scena è stata rimossa da «Come usarlo».

### 1.3.3 — 21 dicembre 2026

- README: un esempio animato (`docs/images/demo-chat.gif`), conversazione fittizia tra un utente e un agente di IA che mostra la pratica, il guardiano del codice e la riscrittura di un'e-mail.

### 1.3.2 — 21 dicembre 2026

- README: un banner in testa, una sezione «Come usarlo» (installare, chiedere con parole semplici, rispondere al questionario, verificare con gli script) con una tabella di ciò che offre ogni skill e del comando di verifica, e un'illustrazione del guardiano del codice davanti a una richiesta fuori perimetro.

### 1.3.1 — 21 dicembre 2026

- README: una sezione «Iniziare in 2 minuti» con comandi da copiare per la riga di comando universale `skills` (Claude Code, Codex, Cursor, Copilot e altri agenti), la GitHub CLI (`gh skill`) e il plugin di Claude Code, una frase di presentazione e una schermata del terminale. La struttura del repository è stata verificata rispetto alla specifica aperta Agent Skills (nomi, descrizioni, cartelle): nessuna modifica necessaria nelle skill.

### 1.3.0 — 20 dicembre 2026

- Guida alla contribuzione (CONTRIBUTING.md): come proporre una modifica, le regole da rispettare (nessun dato personale, nessun segreto, fonti giuridiche ufficiali, test, cinque lingue, CC BY 4.0), il controllo prima di una pull request e la responsabilità dei contributori e dei fork. Le condizioni d'uso, punto 11, precisano che Extra Point non è responsabile dei contributi di terzi, dei fork né dei pacchetti derivati.
- Nuovo script `outils/verifier-contribution.py`: rileva indirizzi e-mail, numeri di telefono, percorsi della postazione, segreti e identità di commit che non siano indirizzi «noreply» di GitHub, senza mostrare il valore trovato. Lo completano un modello di pull request, un file dei proprietari del codice e un controllo automatico a ogni pull request.

### 1.2.2 — 20 dicembre 2026

- Analisi statica (SonarQube, Semgrep, gitleaks): nessun bug, vulnerabilità o segreto. Sette espressioni regolari che potevano rallentare con un input costruito ad arte sono ora limitate (indirizzi e-mail, relazioni Office, link HTML, identificatori di revisione). Nessuna modifica di comportamento sui documenti normali.

### 1.2.1 — 20 dicembre 2026

- Documentazione: installazione per sessioni cloud, Cowork, attività cloud pianificate e organizzazioni (caricamento nell'account, distribuzione da parte di un proprietario, installazione diretta da GitHub); passaggi di caricamento di Claude allineati all'interfaccia attuale («Add» > «Upload skill», `.skill` accettato).
- `cndp-user-protector`: su claude.ai, Cowork e ChatGPT non esiste un hook, quindi la protezione automatica è esclusa d'ufficio e la skill avverte di non caricare documenti coperti da NDA in una sessione cloud.

### 1.2.0 — 20 dicembre 2026

- Correzioni derivate da una revisione completa del codice degli script.
- `check_dossier.py`: un file elencato in `reutilisations` e allegato a più e-mail non viene più segnalato come duplicato; ogni richiesta di revisione è stampata una sola volta.
- `garde_nda.py`: nomi di file come «secretariat» o «secretaire» non sono più scambiati per un indicatore di riservatezza; «secret», «secrets» e «NDA» restano rilevati.
- `garde_code.py`: una deroga che cita «art. 120» o «art. 249» non vale più per l'articolo 12 o 49 (numero di articolo esatto); rilevati 11 tracker in più (HubSpot, Cloudflare Web Analytics, Google Maps, YouTube incorporato, pixel X, Pinterest, Snap, Zendesk, Mailchimp, Brevo, Vercel Analytics).
- `nettoyer_metadonnees.py`: i file vengono sempre chiusi dopo lettura o scrittura.
- Tre nuovi test automatici (28 in totale).

### 1.1.0 — 20 dicembre 2026

- Correzioni derivate da un audit giuridico, di riservatezza e del codice delle quattro skill.
- Contenuto giuridico: prima la riservatezza, poi i fatti; quattro stati per un fatto (provato, non provato, ignoto, non applicabile); ambito della legge ed eccezioni verificati prima di scegliere un modulo; dati sanitari (art. 22) completati; paesi dei fornitori distinti in confermati, possibili e ignoti; una non conformità bloccante non può più essere accettata come rischio; si raccomanda la convalida della pratica da parte di un avvocato o giurista marocchino prima del deposito.
- `check_dossier.py`: percorsi confinati nella cartella, manifesto vuoto rifiutato, pagine senza testo e immagini soggette a revisione, tolleranze legate all’impronta di un file. **Il formato del manifesto cambia**: vedi `references/depot-et-suivi.md` §3.
- `garde_code.py`: legge il contenuto in staging, schema del perimetro più rigoroso (`chemins`, `derogation`, un trasferimento per destinatario e paese), nessun contenuto di riga mostrato, opzione `--strict`.
- `garde_nda.py`, `journal.py`, `masquer.py`: le regole annidate si sommano, le chiamate vuote sono bloccate, modalità `@strict`; il registro si crea con `init` ed è protetto da un blocco; nessun file esistente viene sovrascritto.
- `nettoyer_metadonnees.py`, `verifier_texte.py`: i file firmati, certificati C2PA o con contenuto attivo non vengono modificati; controllati unità, segni e negazioni.
- Codici di uscita degli script di controllo: 0 nulla da segnalare, 1 problema, 2 controllo impossibile, 3 revisione necessaria.
- Test automatici su Linux e Windows prima di ogni pubblicazione.

### 1.0.0 — 20 dicembre 2026

- Prima pubblicazione di «CNDP All-in-One», una famiglia di quattro skill.
- `cndp-submission`: costruisce la pratica; rimanda alle skill complementari e produce, fin dal deposito, il perimetro dichiarato (`cndp-perimetre.json`, `PERIMETRE-DECLARE-CNDP.md`).
- `cndp-code-guard`: mantiene il codice entro il perimetro dichiarato, sette domande prima di ogni modifica che riguarda una persona, porta chiusa per ciò che non è ancora autorizzato, script `garde_code.py`.
- `cndp-user-protector`: avvertenza iniziale, protezione dei documenti coperti da NDA, impegno scritto dell’agente, registro di prove concatenato con sigillo, procedura dopo una lettura per errore, mascheramento locale dei dati personali, hook di protezione per gli agenti che lo supportano.
- `cndp-submission-humanizer`: scrittura naturale e cortese senza cambiare un fatto, confronto dei fatti tra due versioni, rimozione dei metadati da file Office, PDF e immagini.
- Documentazione e pagine legali in cinque lingue (inglese, francese, spagnolo, italiano, arabo).
- Pubblicazione automatica degli archivi al push di un tag di versione (`.github/workflows/release.yml`).

***

<div dir="rtl" lang="ar">

#### العربية

# CNDP All-in-One

## سجل الإصدارات

### 1.5.0 — 29 دجنبر 2026

- `cndp-submission`: طريقة جديدة لجمع المعلومات الدقيقة عن مقدمي الخدمات منذ البداية (بطاقة التعريف، السجلات الرسمية، نوع المعرّف حسب الولاية القضائية، الشركة المرتبطة، الرفض والصمت)، مع نموذج رسالة تعلن ما سيتم التصريح به.
- قواعد صياغة مستخلصة من طلبات اللجنة: التزام لكل مقدم خدمة، العنوان الدقيق للمقر ومكان التخزين، نوع المعرّف الدقيق، غاية قصيرة، إشعار إخبار مفصل مع خانة لرقم الإذن.
- الملاحظات الشفوية للجنة: تدوينها، تصحيح المطلوب فقط، عدم تعديل الملفات الموقعة أبدا، ومراقبة كل نقطة.

### 1.4.1 — 29 دجنبر 2026

- `cndp-submission`: أصبح ملفا البريد الإلكتروني وواتساب يشملان ما يرسله الأشخاص من تلقاء أنفسهم: فئات مصرَّح بها على أنها غير مطلوبة، واستبعاد المخالفات (المادة 49)، وعشر سنوات للمراسلات التجارية للتاجر (مدونة التجارة، المادة 26)، مع التوصية بسياسة لتدبير المراسلات.
- F118: توضع عبارة «En cours» في العمود المطابق للإجراء الأصلي (وصل أو إذن). استمارات PDF: تُحفَظ اختيارات نعم / لا كأسماء PDF، وإلا فقد ترفض خدمة التوقيع الملف؛ ومراقبة الملفات الموقعة. وتُحصر آثار كل جواب محتمل من CNDP قبل التوصل به.
- `cndp-code-guard`: بوابة لكل إجراء ولكل غاية، ولا تُسمى أبدًا برقم الاستمارة وحده.

### 1.4.0 — 28 دجنبر 2026

- `cndp-submission`: أصبح لكل من البريد الإلكتروني وواتساب ملف خاص به، عام يشمل نشاط المقاولة كله: «Gestion des courriers» (F113 أو F214، المداولة D-113-2020) و«Gestion des clients» عبر واتساب (F112). ويعوض ذلك القراءة السابقة التي كانت تعتبر واتساب مجرد متعهد هاتف.
- قائمة جديدة بالتصحيحات التي تطلبها اللجنة الوطنية عمليا: تسميات قصيرة، غاية واحدة لكل مزود، هوية كاملة للمزود، والالتزام بالاستمرارية القانونية عند نقل المعطيات.

### 1.3.7 — 24 دجنبر 2026

- قنوات الإيداع: صياغة أوجز.

### 1.3.6 — 24 دجنبر 2026

- بريد الإيداع: يُرسَل الآن، في رسالة واحدة، إلى `notification@cndp.ma` وكإجراء احترازي إلى `contact@cndp.ma` و`fo-cndp@cndp.ma` و`qualite-gestion-notification@cndp.ma`.

### 1.3.5 — 24 دجنبر 2026

- قنوات الإيداع: القنوات الأربع التي تذكرها CNDP الآن (البريد الإلكتروني، منصة CNDP FORMS، مكتب الضبط الرقمي، المقر) صارت مدوَّنة في `cndp-submission`. وكإجراء احترازي يُرسَل بريد الإيداع إلى `notification@cndp.ma` وإلى `contact@cndp.ma` في رسالة واحدة، مع عنوان في النسخة للتأكد من أن الرسالة خرجت. ولم يكن عنوان CNDP FORMS يستجيب يوم 24 دجنبر 2026، والمهارة تذكر ذلك.
- العقوبات: قورنت قائمة المخالفات والعقوبات سطرًا بسطر مع القائمة الرسمية للجنة (15 مخالفة). وأُضيفت التفاصيل الناقصة: مواصلة النشاط بعد سحب الوصل أو الترخيص (المادة 52)، إعادة استعمال معطيات محتفظ بها (المادة 55)، الإهمال وحجز العتاد ومحو المعطيات (المادة 61)، تعريف حالة العود (المادة 65). ويحمل `cndp-code-guard` الآن القائمة كاملة ويعمل دون `cndp-submission`، ويشمل جدول الطلبات المرفوضة (`cndp-user-protector` و`cndp-submission`) أربعة طلبات إضافية. وتذكر رسالة الاستقبال الآن ما هو على المحك.

### 1.3.4 — 21 دجنبر 2026

- ملف README: صار المثال المتحرك يأتي مباشرة بعد جملة التقديم دون الحاجة إلى التمرير. وحُذف الرسم الثابت للمشهد نفسه من قسم «كيف تستعملها».

### 1.3.3 — 21 دجنبر 2026

- ملف README: مثال متحرك (`docs/images/demo-chat.gif`)، محادثة افتراضية بين مستخدم ووكيل ذكاء اصطناعي تعرض الملف وحارس الشيفرة وإعادة صياغة رسالة.

### 1.3.2 — 21 دجنبر 2026

- ملف README: لافتة في الأعلى، وقسم «كيف تستعملها» (التثبيت، والطلب بكلمات بسيطة، والإجابة عن الاستبيان، والتحقق بالسكربتات) مع جدول بما تقدمه كل مهارة وأمر التحقق، ورسم توضيحي لحارس الشيفرة أمام طلب خارج النطاق.

### 1.3.1 — 21 دجنبر 2026

- ملف README: قسم «ابدأ في دقيقتين» بأوامر جاهزة للنسخ لأداة سطر الأوامر العامة `skills` (Claude Code وCodex وCursor وCopilot ووكلاء آخرون) ولـ GitHub CLI ‏(`gh skill`) ولإضافة Claude Code، مع جملة تعريفية ولقطة من الطرفية. وجرى التحقق من بنية المستودع وفق مواصفة Agent Skills المفتوحة (الأسماء والأوصاف والمجلدات): لا تغيير لازم في المهارات.

### 1.3.0 — 20 دجنبر 2026

- دليل المساهمة (CONTRIBUTING.md): كيف تقترح تعديلاً، والقواعد الواجب احترامها (لا معطيات شخصية ولا أسرار، ومصادر قانونية رسمية، واختبارات، وخمس لغات، ورخصة CC BY 4.0)، والفحص قبل طلب الدمج، ومسؤولية المساهمين والنسخ (forks). وتوضح شروط الاستخدام، البند 11، أن إكسترا بوينت غير مسؤولة عن مساهمات الغير ولا عن النسخ ولا عن الحزم المشتقة.
- سكربت جديد `outils/verifier-contribution.py`: يكشف عناوين البريد وأرقام الهاتف ومسارات الجهاز والأسرار وهويات الإيداع التي ليست عناوين «noreply» الخاصة بـ GitHub، دون عرض القيمة المكتشفة. ويكمله قالب لطلبات الدمج وملف لمالكي الشيفرة وفحص آلي عند كل طلب دمج.

### 1.2.2 — 20 دجنبر 2026

- التحليل الساكن (SonarQube وSemgrep وgitleaks): لا أخطاء ولا ثغرات ولا أسرار. أصبحت سبعة تعابير نمطية قد تتباطأ مع مدخلات مصطنعة محدودة الطول (عناوين البريد وعلاقات Office وروابط HTML ومعرّفات المراجعة). لا تغيير في السلوك مع الوثائق العادية.

### 1.2.1 — 20 دجنبر 2026

- التوثيق: التثبيت للجلسات السحابية وCowork والمهام السحابية المجدولة والمؤسسات (الرفع إلى الحساب، أو نشر المالك، أو التثبيت المباشر من GitHub)، وتوحيد خطوات الرفع في Claude مع الواجهة الحالية («Add» ثم «Upload skill»، ويُقبل `.skill`).
- `cndp-user-protector`: لا يوجد خطّاف (hook) في claude.ai وCowork وChatGPT، لذا تُستبعد الحماية التلقائية افتراضيًا، وتحذّر المهارة من رفع وثائق تغطيها اتفاقية عدم إفصاح إلى جلسة سحابية.

### 1.2.0 — 20 دجنبر 2026

- تصحيحات ناتجة عن مراجعة كاملة لشيفرة السكربتات.
- `check_dossier.py`: لم يعد الملف المدرج في `reutilisations` والمرفق بعدة رسائل إلكترونية يُعدّ تكرارًا؛ ويُعرض كل طلب مراجعة مرة واحدة.
- `garde_nda.py`: لم تعد أسماء ملفات مثل «secretariat» أو «secretaire» تُعدّ علامة سرّية؛ وتبقى «secret» و«secrets» و«NDA» مكتشَفة.
- `garde_code.py`: لم يعد الاستثناء الذي يذكر «art. 120» أو «art. 249» صالحًا للمادة 12 أو 49 (رقم المادة الدقيق)؛ كما اكتُشف 11 متتبعًا إضافيًا (HubSpot وCloudflare Web Analytics وGoogle Maps وYouTube المضمّن وبكسل X وPinterest وSnap وZendesk وMailchimp وBrevo وVercel Analytics).
- `nettoyer_metadonnees.py`: تُغلَق الملفات دائمًا بعد القراءة أو الكتابة.
- ثلاثة اختبارات آلية جديدة (28 في المجموع).

### 1.1.0 — 20 دجنبر 2026

- تصحيحات ناتجة عن تدقيق قانوني وتدقيق للسرية وللشيفرة شمل المهارات الأربع.
- المضمون القانوني: السرية أولًا ثم الوقائع؛ أربع حالات لكل واقعة (مثبتة، غير مثبتة، مجهولة، غير منطبقة)؛ التحقق من نطاق القانون والاستثناءات قبل اختيار الاستمارة؛ استكمال أحكام المعطيات الصحية (المادة 22)؛ التمييز بين بلدان المزوّدين المؤكدة والممكنة والمجهولة؛ لم يعد بالإمكان قبول مخالفة مانعة بوصفها خطرًا؛ ويُوصى بأن يصادق محامٍ أو رجل قانون مغربي على الملف قبل إيداعه.
- `check_dossier.py`: حصر المسارات داخل مجلد الملف، ورفض البيان الفارغ، وإخضاع الصفحات الخالية من النص والصور للمراجعة، وربط الاستثناءات ببصمة الملف. **تغيّرت صيغة ملف البيان**: راجع `references/depot-et-suivi.md` §3.
- `garde_code.py`: قراءة المحتوى المفهرس، ومخطط أكثر صرامة للنطاق (`chemins` و`derogation` ونقل واحد لكل مرسل إليه وكل بلد)، دون عرض محتوى الأسطر، مع الخيار `--strict`.
- `garde_nda.py` و`journal.py` و`masquer.py`: تتراكم القواعد المتداخلة، وتُمنع النداءات الفارغة، مع وضع `@strict`؛ ينشأ السجل بالأمر `init` ويحميه قفل؛ ولا يُكتب فوق أي ملف موجود.
- `nettoyer_metadonnees.py` و`verifier_texte.py`: لا تُعدَّل الملفات الموقعة أو الحاملة لشهادة C2PA أو ذات المحتوى النشط؛ وتُراقَب الوحدات والإشارات وأدوات النفي.
- رموز خروج برامج المراقبة: 0 لا ملاحظات، 1 خلل، 2 تعذّر الفحص، 3 تلزم مراجعة.
- اختبارات آلية على Linux وWindows قبل أي نشر.

### 1.0.0 — 20 دجنبر 2026

- أول إصدار من «CNDP All-in-One»، وهي مجموعة من أربع مهارات.
- `cndp-submission`: تُعدّ الملف؛ وتحيل على المهارات المرافقة، وتُنتج منذ الإيداع النطاق المصرَّح به (`cndp-perimetre.json` و`PERIMETRE-DECLARE-CNDP.md`).
- `cndp-code-guard`: إبقاء الشيفرة داخل النطاق المصرَّح به، وسبعة أسئلة قبل أي تعديل يمس شخصًا، وباب مغلق لما لم يُرخَّص به بعد، والبرنامج `garde_code.py`.
- `cndp-user-protector`: تنبيه عند البداية، وحماية الوثائق الخاضعة لعدم الإفشاء، وتعهد مكتوب من الوكيل، وسجل أدلة مترابط ومختوم، ومسطرة بعد أي قراءة خاطئة، وإخفاء محلي للمعطيات الشخصية، وخطاف حماية للوكلاء الذين يدعمونه.
- `cndp-submission-humanizer`: صياغة طبيعية ولبقة دون تغيير أي واقعة، ومقارنة الوقائع بين صيغتين، وإزالة البيانات الوصفية من ملفات Office وPDF والصور.
- التوثيق والصفحات القانونية بخمس لغات (الإنجليزية والفرنسية والإسبانية والإيطالية والعربية).
- نشر الملفات تلقائيًا عند دفع وسم إصدار (`.github/workflows/release.yml`).

</div>
