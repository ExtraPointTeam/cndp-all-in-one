***

#### English

# CNDP All-in-One

Documentation of the four skills. For installation and an overview, see the [README](../README.md). Commands are run from the folder of the skill concerned. The skill instructions and script messages are written in French.

## cndp-submission: the CNDP filing

**Use it when** you need to declare processing activities to the CNDP, request an authorisation, file a transfer abroad, amend an earlier filing or handle a request from a data subject (access, rectification, objection, complaint).

**How it works**, in ten phases:

1. Welcome and a single grouped questionnaire, including three blocking questions (working folder, your role, commitments).
2. Reading your material.
3. Inventory of processing activities, with data minimisation.
4. Choosing the regime and forms.
5. Providers and transfers.
6. Gathering evidence.
7. Filling in the forms.
8. Audit before filing (`check_dossier.py`, a fact validation sheet and a risk sheet).
9. Filing, by one of the three routes of article 24 of Decree No. 2-09-165. Only the CNDP’s acknowledgement proves the filing.
10. After filing: no collection before the acknowledgement or authorisation; production of the declared scope (`cndp-perimetre.json`, `PERIMETRE-DECLARE-CNDP.md`).

| Form | Purpose |
|---|---|
| F211 | Standard declaration |
| F214 | Simplified declaration, for processing that conforms to a CNDP model decision |
| F112 | Authorisation request (for example sensitive data or the national identity card number) |
| F113 | Simplified authorisation request |
| F118 | Transfer abroad, in principle one per recipient |
| F115 | Public register designation |

```
python scripts/check_dossier.py --dossier <file folder> --manifeste <manifest>
```

Exit codes: 0 nothing found, 1 problem, 2 check impossible, 3 review required. The manifest format is described in `references/depot-et-suivi.md`.

**Limits:** you sign, send, pay, accept terms and type passwords yourself. The embedded knowledge is dated 19 December 2026 and works offline: check the official source before filing.

## cndp-code-guard: the code guard

**Use it when** an agent writes or changes code that touches personal data, trackers or third-party services.

**How it works:** the agent reads the declared scope from the files, never from memory. It asks seven questions (purpose, data, persons, recipients and hosts, country, retention, security). When a request goes beyond the scope, it offers three options: **A** do it in a compliant way now (recommended), **B** code it behind a closed gate and amend the declaration, **C** drop it. A gated feature is off by default, and the application refuses to start in production without the acknowledgement reference.

```
python scripts/garde_code.py verifier --perimetre cndp-perimetre.json
python scripts/garde_code.py scanner --perimetre cndp-perimetre.json --racine .
```

`--git-indexe` checks staged files only (pre-commit hook); `--json` gives JSON output. Findings: `ECART` (out of scope, exit code 1), `PORTE` (declared but not yet approved), `A_VERIFIER` (to be decided one by one). `--strict` returns exit code 3 while a gate or a point to check remains. Installing it in your project (agent instructions, pre-commit hook, CI step) requires your consent.

**Limits:** the scanner looks for technical signatures. A clean result is not proof of compliance.

## cndp-user-protector: protecting you from the agent

**Use it when** the agent may read contracts, documents under NDA, customer data or secrets.

**How it works:** a warning and five questions at the start (NDA documents, places never to read, log location, vendor settings, automatic guard); a written commitment from the agent; protected documents are never read and recursive searches over them are blocked. After an accidental read the agent stops, says so, records an incident with the file’s fingerprint and treats itself as bound by the NDA.

```
python scripts/journal.py init --journal <log>
python scripts/journal.py ajouter --journal <log> --type NOTE --texte "..."
python scripts/journal.py verifier --journal <log>
python scripts/journal.py sceau --journal <log>
python scripts/journal.py afficher --journal <log>
python scripts/journal.py empreinte --fichier <file>
python scripts/masquer.py --entree <file> --sortie <masked copy>
python scripts/garde_nda.py --tester "<path>"
```

`journal.py` keeps a hash-chained log with a seal. `masquer.py` masks email addresses, IBAN, Moroccan bank account numbers (RIB), card numbers, phone numbers, national identity card numbers and IPv4 addresses (`--colonnes` masks whole CSV columns; the `--table` file holds the real values, so keep it away from the agent). `garde_nda.py` is a hook that blocks access to the paths listed in `.cndp-protege`.

**Limits:** the hook only works with agents that support hooks (Claude Code, for example). It checks paths and names, not contents, and a path built at run time can get past it. Names written in free text are not masked.

## cndp-submission-humanizer: writing and metadata

**Use it when** an email, letter or document has to be sent to an authority or a provider.

**How it works:** the agent rewrites in French, Arabic or English without changing the facts, checks the text against the original, then cleans the attachments. It refuses tricks meant to evade AI detectors.

```
python scripts/verifier_texte.py <text> --reference <original> --interdits "name1,name2"
python scripts/nettoyer_metadonnees.py inspecter <files>
python scripts/nettoyer_metadonnees.py nettoyer --entree <file> --sortie <copy> --auteur "<company name>"
```

The text check flags mentions of AI tools, leftovers, forbidden names, changed facts, invisible characters and look-alike letters (`--autoriser` allows a mention that is a fact of the file). Metadata removal covers Word, Excel and PowerPoint files, PDF, JPEG and PNG.

**Limits:** it works on a copy; C2PA content credentials are kept; nothing is fabricated or backdated. Clean documents **before** signing them.

***

#### Français

# CNDP All-in-One

Documentation des quatre skills. Pour l’installation et la vue d’ensemble, voir le [README](../README.md). Les commandes se lancent depuis le dossier du skill concerné.

## cndp-submission : le dossier CNDP

**Quand l’utiliser :** déclarer des traitements à la CNDP, demander une autorisation, notifier un transfert à l’étranger, modifier un dépôt antérieur ou répondre à une personne concernée (accès, rectification, opposition, réclamation).

**Fonctionnement**, en dix phases :

1. Accueil et questionnaire unique, avec trois questions bloquantes (dossier de travail, votre rôle, engagements).
2. Lecture de vos éléments.
3. Inventaire des traitements, avec minimisation des données.
4. Choix du régime et des formulaires.
5. Prestataires et transferts.
6. Collecte des preuves.
7. Remplissage des formulaires.
8. Audit avant dépôt (`check_dossier.py`, fiche de validation des faits et fiche des risques).
9. Dépôt, par l’une des trois voies de l’article 24 du décret n° 2-09-165. Seul l’accusé de la CNDP prouve le dépôt.
10. Après le dépôt : aucune collecte avant le récépissé ou l’autorisation ; production du périmètre déclaré (`cndp-perimetre.json`, `PERIMETRE-DECLARE-CNDP.md`).

| Formulaire | Objet |
|---|---|
| F211 | Déclaration normale |
| F214 | Déclaration simplifiée, pour un traitement conforme à une décision type de la CNDP |
| F112 | Demande d’autorisation (données sensibles ou numéro de CNIE, par exemple) |
| F113 | Demande d’autorisation simplifiée |
| F118 | Transfert à l’étranger, en principe un par destinataire |
| F115 | Désignation au titre d’un registre public |

```
python scripts/check_dossier.py --dossier <dossier> --manifeste <manifeste>
```

Codes de sortie : 0 rien à signaler, 1 anomalie, 2 contrôle impossible, 3 revue requise. Le format du manifeste est décrit dans `references/depot-et-suivi.md`.

**Limites :** la signature, l’envoi, le paiement, l’acceptation de conditions et les mots de passe restent vos actes. Les connaissances embarquées datent du 19 décembre 2026 et fonctionnent hors ligne : vérifiez la source officielle avant de déposer.

## cndp-code-guard : la garde du code

**Quand l’utiliser :** un agent écrit ou modifie du code qui touche des données personnelles, des traceurs ou des services tiers.

**Fonctionnement :** l’agent lit le périmètre déclaré dans les fichiers, jamais de mémoire. Il pose sept questions (finalité, données, personnes, destinataires et hôtes, pays, conservation, sécurité). Quand une demande sort du périmètre, il propose trois options : **A** faire conforme dès maintenant (recommandée), **B** coder derrière une porte fermée et modifier la déclaration, **C** renoncer. Une fonction sous porte est désactivée par défaut, et l’application refuse de démarrer en production sans la référence du récépissé.

```
python scripts/garde_code.py verifier --perimetre cndp-perimetre.json
python scripts/garde_code.py scanner --perimetre cndp-perimetre.json --racine .
```

`--git-indexe` ne contrôle que les fichiers indexés (crochet pre-commit) ; `--json` donne une sortie JSON. Constats : `ECART` (hors périmètre, code de sortie 1), `PORTE` (déclaré mais pas encore accordé), `A_VERIFIER` (à trancher un par un). `--strict` rend le code 3 tant qu’il reste une porte ou un point à vérifier. L’installation dans votre projet (consignes de l’agent, crochet pre-commit, étape CI) demande votre accord.

**Limites :** le script cherche des signatures techniques. Un résultat sans écart ne prouve pas la conformité.

## cndp-user-protector : vous protéger de l’agent

**Quand l’utiliser :** l’agent risque de lire des contrats, des documents sous NDA, des données de clients ou des secrets.

**Fonctionnement :** un avertissement et cinq questions au départ (documents sous NDA, emplacements à ne jamais lire, emplacement du journal, réglages du fournisseur, garde automatique) ; un engagement écrit de l’agent ; les documents protégés ne sont jamais lus et les recherches récursives sur eux sont bloquées. Après une lecture par erreur, l’agent s’arrête, le dit, consigne un incident avec l’empreinte du fichier et se tient pour lié par le NDA.

```
python scripts/journal.py init --journal <journal>
python scripts/journal.py ajouter --journal <journal> --type NOTE --texte "..."
python scripts/journal.py verifier --journal <journal>
python scripts/journal.py sceau --journal <journal>
python scripts/journal.py afficher --journal <journal>
python scripts/journal.py empreinte --fichier <fichier>
python scripts/masquer.py --entree <fichier> --sortie <copie masquée>
python scripts/garde_nda.py --tester "<chemin>"
```

`journal.py` tient un journal chaîné par empreintes, avec un sceau. `masquer.py` masque adresses électroniques, IBAN, RIB, numéros de carte, téléphones, CNIE et adresses IPv4 (`--colonnes` masque des colonnes CSV entières ; le fichier `--table` contient les vraies valeurs : tenez-le hors de portée de l’agent). `garde_nda.py` est un crochet qui bloque l’accès aux chemins listés dans `.cndp-protege`.

**Limites :** le crochet ne fonctionne qu’avec les agents qui en acceptent (Claude Code, par exemple). Il contrôle des chemins et des noms, pas des contenus, et un chemin construit à l’exécution peut lui échapper. Les noms écrits en texte libre ne sont pas masqués.

## cndp-submission-humanizer : écriture et métadonnées

**Quand l’utiliser :** un courriel, une lettre ou un document doit partir vers une administration ou un prestataire.

**Fonctionnement :** l’agent réécrit en français, en arabe ou en anglais sans changer les faits, compare le texte à l’original, puis nettoie les pièces jointes. Il refuse les astuces destinées à tromper les détecteurs d’IA.

```
python scripts/verifier_texte.py <texte> --reference <original> --interdits "nom1,nom2"
python scripts/nettoyer_metadonnees.py inspecter <fichiers>
python scripts/nettoyer_metadonnees.py nettoyer --entree <fichier> --sortie <copie> --auteur "<raison sociale>"
```

Le contrôle du texte signale les mentions d’outils d’IA, les restes de brouillon, les noms interdits, les faits modifiés, les caractères invisibles et les lettres sosies (`--autoriser` admet une mention qui est un fait du dossier). Le retrait des métadonnées couvre les fichiers Word, Excel et PowerPoint, les PDF, les JPEG et les PNG.

**Limites :** le travail se fait sur une copie ; les attestations de contenu C2PA sont conservées ; rien n’est fabriqué ni antidaté. Nettoyez les documents **avant** de les signer.

***

#### Español

# CNDP All-in-One

Documentación de las cuatro skills. Para la instalación y la visión general, consulta el [README](../README.md). Los comandos se ejecutan desde la carpeta de la skill correspondiente. Las instrucciones de las skills y los mensajes de los scripts están en francés.

## cndp-submission: el expediente ante la CNDP

**Úsala cuando** tengas que declarar tratamientos ante la CNDP, solicitar una autorización, notificar una transferencia al extranjero, modificar una presentación anterior o atender a un interesado (acceso, rectificación, oposición, reclamación).

**Funcionamiento**, en diez fases:

1. Bienvenida y un único cuestionario, con tres preguntas bloqueantes (carpeta de trabajo, tu función, compromisos).
2. Lectura de tu material.
3. Inventario de tratamientos, aplicando la minimización de datos.
4. Elección del régimen y de los formularios.
5. Proveedores y transferencias.
6. Recopilación de pruebas.
7. Cumplimentación de los formularios.
8. Revisión previa a la presentación (`check_dossier.py`, ficha de validación de hechos y ficha de riesgos).
9. Presentación por una de las tres vías del artículo 24 del decreto n.º 2-09-165. Solo el acuse de la CNDP demuestra la presentación.
10. Después: no se recogen datos antes del acuse de recibo o de la autorización; se genera el perímetro declarado (`cndp-perimetre.json`, `PERIMETRE-DECLARE-CNDP.md`).

| Formulario | Objeto |
|---|---|
| F211 | Declaración normal |
| F214 | Declaración simplificada, para tratamientos conformes a una decisión tipo de la CNDP |
| F112 | Solicitud de autorización (por ejemplo, datos sensibles o número del documento de identidad) |
| F113 | Solicitud de autorización simplificada |
| F118 | Transferencia al extranjero, en principio uno por destinatario |
| F115 | Designación relativa a un registro público |

```
python scripts/check_dossier.py --dossier <carpeta> --manifeste <manifiesto>
```

Códigos de salida: 0 sin observaciones, 1 problema, 2 control imposible, 3 revisión necesaria. El formato del manifiesto se describe en `references/depot-et-suivi.md`.

**Límites:** firmar, enviar, pagar, aceptar condiciones e introducir contraseñas son actos tuyos. Los conocimientos incluidos están fechados el 19 de diciembre de 2026 y funcionan sin conexión: comprueba la fuente oficial antes de presentar.

## cndp-code-guard: la vigilancia del código

**Úsala cuando** un agente escriba o modifique código que afecte a datos personales, rastreadores o servicios de terceros.

**Funcionamiento:** el agente lee el perímetro declarado en los archivos, nunca de memoria. Plantea siete preguntas (finalidad, datos, personas, destinatarios y servidores, país, conservación, seguridad). Cuando una petición se sale del perímetro, propone tres opciones: **A** hacerlo ya de forma conforme (recomendada), **B** programarlo tras una puerta cerrada y modificar la declaración, **C** renunciar. Una función tras la puerta está desactivada por defecto, y la aplicación se niega a arrancar en producción sin la referencia del acuse.

```
python scripts/garde_code.py verifier --perimetre cndp-perimetre.json
python scripts/garde_code.py scanner --perimetre cndp-perimetre.json --racine .
```

`--git-indexe` revisa solo los archivos preparados (gancho pre-commit); `--json` devuelve JSON. Resultados: `ECART` (fuera del perímetro, código de salida 1), `PORTE` (declarado pero aún sin autorizar), `A_VERIFIER` (hay que decidir caso por caso). `--strict` devuelve el código 3 mientras quede una puerta o un punto por verificar. Instalarla en tu proyecto (instrucciones del agente, gancho pre-commit, paso de CI) requiere tu consentimiento.

**Límites:** el script busca firmas técnicas. Un resultado limpio no demuestra el cumplimiento.

## cndp-user-protector: protegerte del agente

**Úsala cuando** el agente pueda leer contratos, documentos sujetos a NDA, datos de clientes o secretos.

**Funcionamiento:** una advertencia y cinco preguntas al empezar (documentos con NDA, ubicaciones que nunca debe leer, ubicación del registro, ajustes del proveedor, protección automática); un compromiso escrito del agente; los documentos protegidos nunca se leen y las búsquedas recursivas sobre ellos se bloquean. Tras una lectura por error, el agente se detiene, lo dice, registra un incidente con la huella del archivo y se considera sujeto al NDA.

```
python scripts/journal.py init --journal <registro>
python scripts/journal.py ajouter --journal <registro> --type NOTE --texte "..."
python scripts/journal.py verifier --journal <registro>
python scripts/journal.py sceau --journal <registro>
python scripts/journal.py afficher --journal <registro>
python scripts/journal.py empreinte --fichier <archivo>
python scripts/masquer.py --entree <archivo> --sortie <copia enmascarada>
python scripts/garde_nda.py --tester "<ruta>"
```

`journal.py` mantiene un registro encadenado mediante huellas y con un sello. `masquer.py` enmascara correos electrónicos, IBAN, cuentas bancarias marroquíes (RIB), números de tarjeta, teléfonos, documentos de identidad marroquíes y direcciones IPv4 (`--colonnes` enmascara columnas CSV enteras; el archivo de `--table` contiene los valores reales: mantenlo fuera del alcance del agente). `garde_nda.py` es un gancho que bloquea el acceso a las rutas indicadas en `.cndp-protege`.

**Límites:** el gancho solo funciona con agentes que admiten ganchos (Claude Code, por ejemplo). Comprueba rutas y nombres, no contenidos, y una ruta construida en tiempo de ejecución puede eludirlo. Los nombres escritos en texto libre no se enmascaran.

## cndp-submission-humanizer: redacción y metadatos

**Úsala cuando** haya que enviar un correo, una carta o un documento a una administración o a un proveedor.

**Funcionamiento:** el agente reescribe en francés, árabe o inglés sin cambiar los hechos, compara el texto con el original y después limpia los adjuntos. Rechaza los trucos para eludir los detectores de IA.

```
python scripts/verifier_texte.py <texto> --reference <original> --interdits "nombre1,nombre2"
python scripts/nettoyer_metadonnees.py inspecter <archivos>
python scripts/nettoyer_metadonnees.py nettoyer --entree <archivo> --sortie <copia> --auteur "<razón social>"
```

La revisión del texto señala menciones de herramientas de IA, restos de borrador, nombres prohibidos, hechos alterados, caracteres invisibles y letras de apariencia engañosa (`--autoriser` admite una mención que sea un hecho del expediente). El borrado de metadatos abarca archivos de Word, Excel y PowerPoint, PDF, JPEG y PNG.

**Límites:** trabaja sobre una copia; las credenciales de contenido C2PA se conservan; no se inventa ni se antedata nada. Limpia los documentos **antes** de firmarlos.

***

#### Italiano

# CNDP All-in-One

Documentazione delle quattro skill. Per l’installazione e la panoramica, vedi il [README](../README.md). I comandi si eseguono dalla cartella della skill interessata. Le istruzioni delle skill e i messaggi degli script sono in francese.

## cndp-submission: la pratica CNDP

**Quando usarla:** per dichiarare trattamenti alla CNDP, chiedere un’autorizzazione, notificare un trasferimento all’estero, modificare un deposito precedente o rispondere a un interessato (accesso, rettifica, opposizione, reclamo).

**Funzionamento**, in dieci fasi:

1. Accoglienza e un unico questionario, con tre domande bloccanti (cartella di lavoro, il tuo ruolo, impegni).
2. Lettura del tuo materiale.
3. Inventario dei trattamenti, con minimizzazione dei dati.
4. Scelta del regime e dei moduli.
5. Fornitori e trasferimenti.
6. Raccolta delle prove.
7. Compilazione dei moduli.
8. Verifica prima del deposito (`check_dossier.py`, scheda di convalida dei fatti e scheda dei rischi).
9. Deposito tramite una delle tre modalità dell’articolo 24 del decreto n. 2-09-165. Solo la ricevuta della CNDP prova il deposito.
10. Dopo il deposito: nessuna raccolta prima della ricevuta o dell’autorizzazione; produzione del perimetro dichiarato (`cndp-perimetre.json`, `PERIMETRE-DECLARE-CNDP.md`).

| Modulo | Oggetto |
|---|---|
| F211 | Dichiarazione ordinaria |
| F214 | Dichiarazione semplificata, per trattamenti conformi a una decisione tipo della CNDP |
| F112 | Richiesta di autorizzazione (per esempio dati sensibili o numero della carta d’identità) |
| F113 | Richiesta di autorizzazione semplificata |
| F118 | Trasferimento all’estero, in linea di principio uno per destinatario |
| F115 | Designazione relativa a un registro pubblico |

```
python scripts/check_dossier.py --dossier <cartella> --manifeste <manifesto>
```

Codici di uscita: 0 nulla da segnalare, 1 problema, 2 controllo impossibile, 3 revisione necessaria. Il formato del manifesto è descritto in `references/depot-et-suivi.md`.

**Limiti:** firma, invio, pagamento, accettazione delle condizioni e password restano azioni tue. Le conoscenze incluse sono aggiornate al 19 dicembre 2026 e funzionano offline: controlla la fonte ufficiale prima del deposito.

## cndp-code-guard: il controllo del codice

**Quando usarla:** un agente scrive o modifica codice che tocca dati personali, tracciatori o servizi di terzi.

**Funzionamento:** l’agente legge il perimetro dichiarato dai file, mai a memoria. Pone sette domande (finalità, dati, persone, destinatari e host, paese, conservazione, sicurezza). Quando una richiesta esce dal perimetro, propone tre opzioni: **A** realizzarla subito in modo conforme (consigliata), **B** svilupparla dietro una porta chiusa e modificare la dichiarazione, **C** rinunciare. Una funzione dietro la porta è disattivata per impostazione predefinita e l’applicazione si rifiuta di avviarsi in produzione senza il riferimento della ricevuta.

```
python scripts/garde_code.py verifier --perimetre cndp-perimetre.json
python scripts/garde_code.py scanner --perimetre cndp-perimetre.json --racine .
```

`--git-indexe` controlla solo i file in staging (hook pre-commit); `--json` produce un output JSON. Esiti: `ECART` (fuori perimetro, codice di uscita 1), `PORTE` (dichiarato ma non ancora autorizzato), `A_VERIFIER` (da decidere caso per caso). `--strict` restituisce il codice 3 finché resta una porta o un punto da verificare. L’installazione nel tuo progetto (istruzioni dell’agente, hook pre-commit, passaggio di CI) richiede il tuo consenso.

**Limiti:** lo script cerca firme tecniche. Un risultato pulito non prova la conformità.

## cndp-user-protector: proteggerti dall’agente

**Quando usarla:** l’agente può leggere contratti, documenti coperti da NDA, dati dei clienti o segreti.

**Funzionamento:** un’avvertenza e cinque domande all’inizio (documenti sotto NDA, posizioni da non leggere mai, posizione del registro, impostazioni del fornitore, protezione automatica); un impegno scritto dell’agente; i documenti protetti non vengono mai letti e le ricerche ricorsive su di essi sono bloccate. Dopo una lettura per errore, l’agente si ferma, lo dichiara, registra un incidente con l’impronta del file e si considera vincolato dall’NDA.

```
python scripts/journal.py init --journal <registro>
python scripts/journal.py ajouter --journal <registro> --type NOTE --texte "..."
python scripts/journal.py verifier --journal <registro>
python scripts/journal.py sceau --journal <registro>
python scripts/journal.py afficher --journal <registro>
python scripts/journal.py empreinte --fichier <file>
python scripts/masquer.py --entree <file> --sortie <copia mascherata>
python scripts/garde_nda.py --tester "<percorso>"
```

`journal.py` tiene un registro concatenato tramite impronte, con un sigillo. `masquer.py` maschera indirizzi email, IBAN, conti bancari marocchini (RIB), numeri di carta, telefoni, carte d’identità marocchine e indirizzi IPv4 (`--colonnes` maschera intere colonne CSV; il file di `--table` contiene i valori reali: tienilo fuori dalla portata dell’agente). `garde_nda.py` è un hook che blocca l’accesso ai percorsi elencati in `.cndp-protege`.

**Limiti:** l’hook funziona solo con agenti che supportano gli hook (Claude Code, per esempio). Controlla percorsi e nomi, non contenuti, e un percorso costruito durante l’esecuzione può sfuggirgli. I nomi scritti in testo libero non vengono mascherati.

## cndp-submission-humanizer: scrittura e metadati

**Quando usarla:** un’email, una lettera o un documento deve essere inviato a un’amministrazione o a un fornitore.

**Funzionamento:** l’agente riscrive in francese, arabo o inglese senza cambiare i fatti, confronta il testo con l’originale e poi ripulisce gli allegati. Rifiuta gli espedienti per eludere i rilevatori di IA.

```
python scripts/verifier_texte.py <testo> --reference <originale> --interdits "nome1,nome2"
python scripts/nettoyer_metadonnees.py inspecter <file>
python scripts/nettoyer_metadonnees.py nettoyer --entree <file> --sortie <copia> --auteur "<ragione sociale>"
```

Il controllo del testo segnala riferimenti a strumenti di IA, residui di bozza, nomi vietati, fatti modificati, caratteri invisibili e lettere dall’aspetto ingannevole (`--autoriser` ammette un riferimento che è un fatto della pratica). La rimozione dei metadati riguarda file Word, Excel e PowerPoint, PDF, JPEG e PNG.

**Limiti:** lavora su una copia; le credenziali di contenuto C2PA sono conservate; nulla viene inventato o retrodatato. Ripulisci i documenti **prima** di firmarli.

***

<div dir="rtl" lang="ar">

#### العربية

# CNDP All-in-One

توثيق المهارات الأربع. للتثبيت والنظرة العامة راجع ملف [README](../README.md). تُنفَّذ الأوامر من مجلد المهارة المعنية. تعليمات المهارات ورسائل البرامج النصية مكتوبة بالفرنسية.

## cndp-submission: ملف اللجنة الوطنية

**متى تستعملها:** للتصريح بمعالجات لدى CNDP، أو طلب إذن، أو التبليغ بنقل معطيات إلى الخارج، أو تعديل إيداع سابق، أو الرد على شخص معني (حق الولوج أو التصحيح أو التعرض أو الشكاية).

**طريقة العمل** في عشر مراحل:

1. استقبال واستبيان واحد مجمَّع، يتضمن ثلاثة أسئلة حاسمة (مجلد العمل، صفتك، الالتزامات).
2. قراءة ما تقدمه من وثائق.
3. جرد المعالجات مع الاقتصار على المعطيات الضرورية.
4. تحديد النظام القانوني والاستمارات.
5. المتعاقدون ونقل المعطيات.
6. جمع الأدلة.
7. ملء الاستمارات.
8. تدقيق قبل الإيداع (`check_dossier.py`، وبطاقة التحقق من الوقائع، وبطاقة المخاطر).
9. الإيداع بإحدى الطرق الثلاث المنصوص عليها في المادة 24 من المرسوم رقم 2.09.165. ولا يثبت الإيداع إلا إشعار اللجنة.
10. بعد الإيداع: لا تُجمع أي معطيات قبل التوصل بالوصل أو الإذن، ويُعدّ النطاق المصرَّح به (`cndp-perimetre.json` و`PERIMETRE-DECLARE-CNDP.md`).

| الاستمارة | موضوعها |
|---|---|
| F211 | تصريح عادي |
| F214 | تصريح مبسَّط لمعالجة مطابقة لقرار نموذجي صادر عن اللجنة |
| F112 | طلب إذن (مثلًا عند معالجة معطيات حساسة أو رقم البطاقة الوطنية للتعريف) |
| F113 | طلب إذن مبسَّط |
| F118 | نقل المعطيات إلى الخارج، وتُعدّ مبدئيًا استمارة لكل جهة متلقية |
| F115 | تعيين يخص سجلًا عموميًا |

<div dir="ltr">

```
python scripts/check_dossier.py --dossier <folder> --manifeste <manifest>
```

</div>

رموز الخروج: 0 لا ملاحظات، و1 خلل، و2 تعذّر الفحص، و3 تلزم مراجعة. صيغة ملف البيان (manifest) موضحة في `references/depot-et-suivi.md`.

**الحدود:** التوقيع والإرسال والأداء وقبول الشروط وإدخال كلمات السر أفعال تقوم بها أنت. المعارف المضمَّنة محيَّنة إلى 19 دجنبر 2026 وتعمل دون اتصال، فتحقق من المصدر الرسمي قبل الإيداع.

## cndp-code-guard: حراسة الشيفرة

**متى تستعملها:** حين يكتب الوكيل أو يعدّل شيفرة تمس معطيات شخصية أو أدوات تتبع أو خدمات خارجية.

**طريقة العمل:** يقرأ الوكيل النطاق المصرَّح به من الملفات لا من ذاكرته، ويطرح سبعة أسئلة (الغاية، المعطيات، الأشخاص، المتلقون والخوادم، البلد، مدة الحفظ، الأمن). وعندما يخرج الطلب عن النطاق يقترح ثلاثة خيارات: **أ.** إنجازه الآن بطريقة مطابقة (الخيار الموصى به)، **ب.** برمجته خلف باب مغلق مع تعديل التصريح، **ج.** التخلي عنه. تكون الخاصية خلف الباب معطَّلة افتراضيًا، ويرفض التطبيق الإقلاع في بيئة الإنتاج دون مرجع الوصل.

<div dir="ltr">

```
python scripts/garde_code.py verifier --perimetre cndp-perimetre.json
python scripts/garde_code.py scanner --perimetre cndp-perimetre.json --racine .
```

</div>

يقتصر الخيار `--git-indexe` على الملفات المضافة إلى الفهرس (خطاف pre-commit)، ويعطي `--json` النتيجة بصيغة JSON. النتائج: `ECART` (خارج النطاق، رمز الخروج 1)، و`PORTE` (مصرَّح به ولم يُرخَّص بعد)، و`A_VERIFIER` (يُبتّ فيه حالة بحالة). ويعيد الخيار `--strict` الرمز 3 ما دام هناك باب لم يُغلق أو نقطة تنتظر التحقق. ولا يُثبَّت في مشروعك (تعليمات الوكيل، خطاف pre-commit، مرحلة التكامل المستمر) إلا بموافقتك.

**الحدود:** يبحث البرنامج عن بصمات تقنية، وخلوّ النتيجة من الفوارق ليس دليلًا على المطابقة.

## cndp-user-protector: حمايتك من الوكيل

**متى تستعملها:** حين يُحتمل أن يقرأ الوكيل عقودًا أو وثائق خاضعة لعدم الإفشاء أو معطيات زبائن أو أسرارًا.

**طريقة العمل:** تنبيه وخمسة أسئلة في البداية (الوثائق الخاضعة لعدم الإفشاء، الأماكن التي لا تُقرأ أبدًا، مكان السجل، إعدادات المزوّد، الحماية التلقائية)، ثم تعهد مكتوب من الوكيل. لا تُقرأ الوثائق المحمية إطلاقًا، ويُمنع البحث المتكرر داخلها. وإذا قرأ شيئًا منها خطأً توقف وأعلن ذلك، وسجّل الحادث مع بصمة الملف، وعدّ نفسه ملزمًا بعدم الإفشاء.

<div dir="ltr">

```
python scripts/journal.py init --journal <log>
python scripts/journal.py ajouter --journal <log> --type NOTE --texte "..."
python scripts/journal.py verifier --journal <log>
python scripts/journal.py sceau --journal <log>
python scripts/journal.py afficher --journal <log>
python scripts/journal.py empreinte --fichier <file>
python scripts/masquer.py --entree <file> --sortie <masked copy>
python scripts/garde_nda.py --tester "<path>"
```

</div>

يمسك `journal.py` سجلًا مترابطًا بالبصمات ومختومًا. ويخفي `masquer.py` عناوين البريد الإلكتروني، وأرقام IBAN والتعريف البنكي (RIB)، وأرقام البطاقات البنكية والهاتف والبطاقة الوطنية، وعناوين IPv4. يخفي الخيار `--colonnes` أعمدة كاملة من ملف CSV، أما ملف `--table` فيتضمن القيم الحقيقية، فأبقه بعيدًا عن الوكيل. و`garde_nda.py` خطاف يمنع الوصول إلى المسارات المدرجة في `.cndp-protege`.

**الحدود:** لا يعمل الخطاف إلا مع الوكلاء الذين يدعمون الخطافات (مثل Claude Code)، وهو يراقب المسارات والأسماء لا المحتوى، وقد يفلت منه مسار يُركَّب أثناء التنفيذ. ولا تُخفى الأسماء الواردة في نص حر.

## cndp-submission-humanizer: الصياغة والبيانات الوصفية

**متى تستعملها:** حين يتعين إرسال بريد أو رسالة أو وثيقة إلى إدارة أو متعاقد.

**طريقة العمل:** يعيد الوكيل الصياغة بالعربية أو الفرنسية أو الإنجليزية دون تغيير الوقائع، ويقارن النص بالأصل، ثم ينظف المرفقات. ويرفض الحيل الرامية إلى خداع كاشفات الذكاء الاصطناعي.

<div dir="ltr">

```
python scripts/verifier_texte.py <text> --reference <original> --interdits "name1,name2"
python scripts/nettoyer_metadonnees.py inspecter <files>
python scripts/nettoyer_metadonnees.py nettoyer --entree <file> --sortie <copy> --auteur "<company name>"
```

</div>

يرصد فحص النص ذكر أدوات الذكاء الاصطناعي، وبقايا المسودات، والأسماء الممنوعة، والوقائع المغيَّرة، والرموز الخفية، والحروف المتشابهة المضلِّلة (ويسمح `--autoriser` بذكرٍ يُعدّ واقعة من وقائع الملف). وتشمل إزالة البيانات الوصفية ملفات Word وExcel وPowerPoint وPDF وJPEG وPNG.

**الحدود:** يجري العمل على نسخة، ويُحتفظ ببيانات المصدر C2PA، ولا يُختلق شيء ولا يُؤرَّخ بتاريخ سابق. نظّف الوثائق **قبل** توقيعها.

</div>
