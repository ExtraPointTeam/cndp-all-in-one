***

#### English

# CNDP All-in-One

## Contributing

Contributions are welcome: a corrected form, a new tracker, a clearer instruction, a translation, a bug fix or a test. Extra Point (https://www.extrapoint.ma) is the publisher and maintains the official repository, `ExtraPointTeam/cndp-all-in-one`.

### How to contribute

1. For anything beyond a small fix, open an issue first and describe the change, so that effort is not wasted.
2. Fork the repository, create a branch, make your change, then open a pull request on `main`.
3. Run the checks before you open it:
   - `python -m unittest discover -s tests` (all tests must pass; add a test for every behaviour you change);
   - `python outils/verifier-contribution.py --base origin/main` (looks for personal data and secrets in what you added).
4. A maintainer reviews the pull request. The automatic checks must be green. The review is human: nothing is merged without it, and Extra Point may ask for changes or decline a contribution without giving a reason.

### Rules to respect

- **No personal data, ever.** No name of a person, e-mail address, telephone number, identity number, workstation path, screenshot or real document, neither in the files nor in the commit messages. Use made-up data (`example.com`, “Company X”). This applies to you too: do not put your own name or address in a file.
- **Commit identity.** Commit with your GitHub “noreply” address (GitHub, Settings, Emails, “Keep my email addresses private”), not with a personal address. Once a commit is public, it stays visible in the history.
- **No secret** (token, key, password), even a revoked one.
- **No company or client name** in the skills, except the names of the trackers and services the scripts detect.
- **Legal content.** Every statement on Law No. 09-08, a form, a deadline or a CNDP decision must rest on an official source (cndp.ma, the Official Bulletin) that you cite with its date. Distinguish what the law says, what is an interpretation and what is a hypothesis. Never promise that a file will be accepted, nor that a document is undetectable or “100% human”.
- **Scripts.** Python standard library only, no network call, no command run from a file’s content, and exit codes kept (0 nothing found, 1 problem, 2 check impossible, 3 review required).
- **Languages.** The documentation exists in five languages (English, French, Spanish, Italian, Arabic). If you change one, change all five, or say clearly in the pull request which ones remain to be done.
- **Licence.** By submitting a contribution you confirm that you wrote it or have the right to submit it, and you publish it under the same licence as the project, Creative Commons Attribution 4.0 International (CC BY 4.0), crediting Extra Point as publisher of the project.
- **Conduct.** Be courteous and factual. Offensive, discriminatory or promotional content is removed.

### If personal data or a secret slips in

Do not discuss it in a public issue. Report it privately as described in [SECURITY.md](SECURITY.md), so that it can be removed from the history. A secret must also be revoked by whoever owns it.

### Responsibility

- **Contributions.** Each contributor is responsible for what they submit. A merged contribution does not mean that Extra Point guarantees it or endorses its author, and the review does not replace legal advice. Extra Point may amend or remove a contribution at any time.
- **Forks, copies and modified versions.** Anyone may copy and modify the project under the licence. These forks and the packages derived from them are independent of Extra Point: Extra Point does not review, maintain, support or endorse them, and is not responsible for their content, for what others added to them, or for their use.
- **Official version.** Only the releases published on `github.com/ExtraPointTeam/cndp-all-in-one` come from Extra Point; check them against `SHA256SUMS.txt`. A fork must not present itself as the work, the official version or the product of Extra Point, nor use its name as publisher, and must credit the original and indicate its changes as the licence requires.
- **No legal advice.** The skills and their contributions do not replace a lawyer. See the [terms of use](CONDITIONS-UTILISATION.md).

These provisions apply to the extent permitted by law and add nothing to the licence’s disclaimer of warranties and limitation of liability.

***

#### Français

# CNDP All-in-One

## Contribuer

Les contributions sont bienvenues : un formulaire corrigé, un traceur de plus, une consigne plus claire, une traduction, la correction d'un bogue ou un test. Extra Point (https://www.extrapoint.ma) est l'éditeur et tient le dépôt officiel, `ExtraPointTeam/cndp-all-in-one`.

### Comment contribuer

1. Pour tout ce qui dépasse une petite correction, ouvrez d'abord un ticket (issue) qui décrit le changement, afin de ne pas perdre votre temps.
2. Faites un fork du dépôt, créez une branche, faites votre changement, puis ouvrez une pull request vers `main`.
3. Lancez les contrôles avant de l'ouvrir :
   - `python -m unittest discover -s tests` (tous les tests doivent passer ; ajoutez un test pour chaque comportement que vous changez) ;
   - `python outils/verifier-contribution.py --base origin/main` (cherche des données personnelles et des secrets dans ce que vous avez ajouté).
4. Un mainteneur relit la pull request. Les contrôles automatiques doivent être verts. La relecture est humaine : rien n'est fusionné sans elle, et Extra Point peut demander des modifications ou refuser une contribution sans en donner le motif.

### Règles à respecter

- **Aucune donnée personnelle, jamais.** Aucun nom de personne, adresse électronique, numéro de téléphone, numéro d'identité, chemin de poste de travail, capture d'écran ou document réel, ni dans les fichiers ni dans les messages de commit. Utilisez des données inventées (`example.com`, « Société X »). Cela vaut aussi pour vous : ne mettez ni votre nom ni votre adresse dans un fichier.
- **Identité de commit.** Faites vos commits avec votre adresse « noreply » GitHub (GitHub, Settings, Emails, « Keep my email addresses private »), pas avec une adresse personnelle. Un commit public reste visible dans l'historique.
- **Aucun secret** (jeton, clé, mot de passe), même révoqué.
- **Aucun nom d'entreprise ou de client** dans les skills, sauf les noms des traceurs et services que les scripts détectent.
- **Contenu juridique.** Toute affirmation sur la loi n° 09-08, un formulaire, un délai ou une délibération de la CNDP doit reposer sur une source officielle (cndp.ma, Bulletin officiel) que vous citez avec sa date. Distinguez ce que dit la loi, ce qui est une interprétation et ce qui est une hypothèse. Ne promettez jamais qu'un dossier sera accepté, ni qu'un document est indétectable ou « 100 % humain ».
- **Scripts.** Bibliothèque standard de Python seulement, aucun appel réseau, aucune commande exécutée à partir du contenu d'un fichier, codes de sortie conservés (0 rien trouvé, 1 problème, 2 contrôle impossible, 3 revue requise).
- **Langues.** La documentation existe en cinq langues (anglais, français, espagnol, italien, arabe). Si vous en changez une, changez les cinq, ou indiquez clairement dans la pull request celles qui restent à faire.
- **Licence.** En soumettant une contribution, vous confirmez que vous en êtes l'auteur ou que vous avez le droit de la soumettre, et vous la publiez sous la même licence que le projet, Creative Commons Attribution 4.0 International (CC BY 4.0), en créditant Extra Point comme éditeur du projet.
- **Conduite.** Soyez courtois et factuel. Les contenus offensants, discriminatoires ou publicitaires sont supprimés.

### Si une donnée personnelle ou un secret s'est glissé

N'en parlez pas dans un ticket public. Signalez-le en privé comme l'indique [SECURITY.md](SECURITY.md), afin de le retirer de l'historique. Un secret doit en plus être révoqué par son propriétaire.

### Responsabilité

- **Contributions.** Chaque contributeur est responsable de ce qu'il soumet. Une contribution fusionnée ne signifie pas qu'Extra Point la garantit ni qu'elle approuve son auteur, et la relecture ne remplace pas un avis juridique. Extra Point peut modifier ou retirer une contribution à tout moment.
- **Forks, copies et versions modifiées.** Chacun peut copier et modifier le projet selon la licence. Ces forks et les paquets qui en dérivent sont indépendants d'Extra Point : Extra Point ne les relit pas, ne les maintient pas, ne les soutient pas et ne les approuve pas, et n'est pas responsable de leur contenu, de ce que d'autres y ont ajouté, ni de leur usage.
- **Version officielle.** Seules les releases publiées sur `github.com/ExtraPointTeam/cndp-all-in-one` viennent d'Extra Point ; vérifiez-les avec `SHA256SUMS.txt`. Un fork ne doit pas se présenter comme l'œuvre, la version officielle ou le produit d'Extra Point, ni utiliser son nom comme éditeur, et doit créditer l'original et indiquer ses modifications comme l'exige la licence.
- **Pas de conseil juridique.** Les skills et leurs contributions ne remplacent pas un avocat. Voir les [conditions d'utilisation](CONDITIONS-UTILISATION.md).

Ces dispositions s'appliquent dans la mesure permise par la loi et n'ajoutent rien à l'exclusion de garanties et à la limitation de responsabilité de la licence.

***

#### Español

# CNDP All-in-One

## Contribuir

Las contribuciones son bienvenidas: un formulario corregido, un rastreador más, una instrucción más clara, una traducción, la corrección de un error o una prueba. Extra Point (https://www.extrapoint.ma) es el editor y mantiene el repositorio oficial, `ExtraPointTeam/cndp-all-in-one`.

### Cómo contribuir

1. Para cualquier cosa que vaya más allá de una corrección pequeña, abre primero una incidencia (issue) que describa el cambio, para no perder tu tiempo.
2. Haz un fork del repositorio, crea una rama, realiza tu cambio y abre una pull request hacia `main`.
3. Ejecuta las comprobaciones antes de abrirla:
   - `python -m unittest discover -s tests` (todas las pruebas deben pasar; añade una prueba por cada comportamiento que cambies);
   - `python outils/verifier-contribution.py --base origin/main` (busca datos personales y secretos en lo que has añadido).
4. Un mantenedor revisa la pull request. Las comprobaciones automáticas deben estar en verde. La revisión es humana: nada se fusiona sin ella, y Extra Point puede pedir cambios o rechazar una contribución sin dar el motivo.

### Reglas que se deben respetar

- **Ningún dato personal, nunca.** Ningún nombre de persona, dirección de correo, número de teléfono, número de identidad, ruta de un equipo de trabajo, captura de pantalla ni documento real, ni en los archivos ni en los mensajes de commit. Usa datos inventados (`example.com`, «Empresa X»). Esto también vale para ti: no pongas tu nombre ni tu dirección en un archivo.
- **Identidad del commit.** Haz los commits con tu dirección «noreply» de GitHub (GitHub, Settings, Emails, «Keep my email addresses private»), no con una dirección personal. Un commit público permanece visible en el historial.
- **Ningún secreto** (token, clave, contraseña), ni siquiera revocado.
- **Ningún nombre de empresa o cliente** en las skills, salvo los nombres de los rastreadores y servicios que detectan los scripts.
- **Contenido jurídico.** Toda afirmación sobre la ley n.º 09-08, un formulario, un plazo o una deliberación de la CNDP debe basarse en una fuente oficial (cndp.ma, Boletín Oficial) que cites con su fecha. Distingue lo que dice la ley, lo que es una interpretación y lo que es una hipótesis. Nunca prometas que un expediente será aceptado, ni que un documento es indetectable o «100 % humano».
- **Scripts.** Solo la biblioteca estándar de Python, sin llamadas de red, sin ejecutar comandos a partir del contenido de un archivo, y manteniendo los códigos de salida (0 nada encontrado, 1 problema, 2 comprobación imposible, 3 revisión requerida).
- **Idiomas.** La documentación existe en cinco idiomas (inglés, francés, español, italiano, árabe). Si cambias uno, cambia los cinco, o indica claramente en la pull request cuáles quedan pendientes.
- **Licencia.** Al enviar una contribución confirmas que eres su autor o que tienes derecho a enviarla, y la publicas bajo la misma licencia que el proyecto, Creative Commons Atribución 4.0 Internacional (CC BY 4.0), acreditando a Extra Point como editor del proyecto.
- **Conducta.** Sé cortés y objetivo. Los contenidos ofensivos, discriminatorios o publicitarios se eliminan.

### Si se cuela un dato personal o un secreto

No lo comentes en una incidencia pública. Comunícalo en privado como indica [SECURITY.md](SECURITY.md), para retirarlo del historial. Además, el propietario debe revocar el secreto.

### Responsabilidad

- **Contribuciones.** Cada colaborador es responsable de lo que envía. Una contribución fusionada no significa que Extra Point la garantice ni que respalde a su autor, y la revisión no sustituye el asesoramiento jurídico. Extra Point puede modificar o retirar una contribución en cualquier momento.
- **Forks, copias y versiones modificadas.** Cualquiera puede copiar y modificar el proyecto conforme a la licencia. Estos forks y los paquetes derivados son independientes de Extra Point: Extra Point no los revisa, no los mantiene, no los respalda ni los apoya, y no es responsable de su contenido, de lo que otros hayan añadido ni de su uso.
- **Versión oficial.** Solo las versiones publicadas en `github.com/ExtraPointTeam/cndp-all-in-one` proceden de Extra Point; compruébalas con `SHA256SUMS.txt`. Un fork no debe presentarse como obra, versión oficial o producto de Extra Point, ni usar su nombre como editor, y debe acreditar el original e indicar sus cambios como exige la licencia.
- **Sin asesoramiento jurídico.** Las skills y sus contribuciones no sustituyen a un abogado. Consulta las [condiciones de uso](CONDITIONS-UTILISATION.md).

Estas disposiciones se aplican en la medida permitida por la ley y no añaden nada a la exclusión de garantías y la limitación de responsabilidad de la licencia.

***

#### Italiano

# CNDP All-in-One

## Contribuire

I contributi sono benvenuti: un modulo corretto, un tracker in più, un'istruzione più chiara, una traduzione, la correzione di un bug o un test. Extra Point (https://www.extrapoint.ma) è l'editore e gestisce il repository ufficiale, `ExtraPointTeam/cndp-all-in-one`.

### Come contribuire

1. Per tutto ciò che va oltre una piccola correzione, apri prima una segnalazione (issue) che descriva la modifica, per non sprecare il tuo tempo.
2. Fai un fork del repository, crea un ramo, apporta la modifica e apri una pull request verso `main`.
3. Esegui i controlli prima di aprirla:
   - `python -m unittest discover -s tests` (tutti i test devono passare; aggiungi un test per ogni comportamento che modifichi);
   - `python outils/verifier-contribution.py --base origin/main` (cerca dati personali e segreti in ciò che hai aggiunto).
4. Un manutentore rivede la pull request. I controlli automatici devono essere verdi. La revisione è umana: nulla viene unito senza di essa, ed Extra Point può chiedere modifiche o rifiutare un contributo senza indicarne il motivo.

### Regole da rispettare

- **Nessun dato personale, mai.** Nessun nome di persona, indirizzo e-mail, numero di telefono, numero di identità, percorso di una postazione di lavoro, schermata o documento reale, né nei file né nei messaggi di commit. Usa dati inventati (`example.com`, «Società X»). Vale anche per te: non inserire in un file il tuo nome né il tuo indirizzo.
- **Identità del commit.** Fai i commit con il tuo indirizzo «noreply» di GitHub (GitHub, Settings, Emails, «Keep my email addresses private»), non con un indirizzo personale. Un commit pubblico resta visibile nella cronologia.
- **Nessun segreto** (token, chiave, password), nemmeno se revocato.
- **Nessun nome di azienda o cliente** nelle skill, salvo i nomi dei tracker e dei servizi rilevati dagli script.
- **Contenuto giuridico.** Ogni affermazione sulla legge n. 09-08, un modulo, un termine o una deliberazione della CNDP deve basarsi su una fonte ufficiale (cndp.ma, Bollettino ufficiale) che citi con la sua data. Distingui ciò che dice la legge, ciò che è un'interpretazione e ciò che è un'ipotesi. Non promettere mai che una pratica sarà accettata, né che un documento è non rilevabile o «100% umano».
- **Script.** Solo la libreria standard di Python, nessuna chiamata di rete, nessun comando eseguito a partire dal contenuto di un file, codici di uscita mantenuti (0 nulla trovato, 1 problema, 2 controllo impossibile, 3 revisione richiesta).
- **Lingue.** La documentazione esiste in cinque lingue (inglese, francese, spagnolo, italiano, arabo). Se ne modifichi una, modificale tutte e cinque, oppure indica chiaramente nella pull request quali restano da fare.
- **Licenza.** Inviando un contributo confermi di esserne l'autore o di avere il diritto di inviarlo, e lo pubblichi con la stessa licenza del progetto, Creative Commons Attribuzione 4.0 Internazionale (CC BY 4.0), citando Extra Point come editore del progetto.
- **Condotta.** Sii cortese e oggettivo. I contenuti offensivi, discriminatori o promozionali vengono rimossi.

### Se un dato personale o un segreto sfugge

Non parlarne in una segnalazione pubblica. Segnalalo in privato come indicato in [SECURITY.md](SECURITY.md), così da rimuoverlo dalla cronologia. Inoltre il segreto deve essere revocato dal suo titolare.

### Responsabilità

- **Contributi.** Ogni contributore è responsabile di ciò che invia. Un contributo unito non significa che Extra Point lo garantisca né che approvi il suo autore, e la revisione non sostituisce una consulenza legale. Extra Point può modificare o rimuovere un contributo in qualsiasi momento.
- **Fork, copie e versioni modificate.** Chiunque può copiare e modificare il progetto secondo la licenza. Questi fork e i pacchetti che ne derivano sono indipendenti da Extra Point: Extra Point non li rivede, non li mantiene, non li sostiene né li approva, e non è responsabile del loro contenuto, di ciò che altri vi hanno aggiunto né del loro uso.
- **Versione ufficiale.** Solo le release pubblicate su `github.com/ExtraPointTeam/cndp-all-in-one` provengono da Extra Point; verificale con `SHA256SUMS.txt`. Un fork non deve presentarsi come opera, versione ufficiale o prodotto di Extra Point, né usarne il nome come editore, e deve citare l'originale e indicare le proprie modifiche come richiede la licenza.
- **Nessuna consulenza legale.** Le skill e i loro contributi non sostituiscono un avvocato. Vedi le [condizioni d'uso](CONDITIONS-UTILISATION.md).

Queste disposizioni si applicano nei limiti consentiti dalla legge e non aggiungono nulla all'esclusione di garanzie e alla limitazione di responsabilità della licenza.

***

#### العربية

# CNDP All-in-One

## المساهمة

المساهمات مرحَّب بها: نموذج مصحَّح، أو متتبّع إضافي، أو تعليمة أوضح، أو ترجمة، أو إصلاح خطأ، أو اختبار. شركة Extra Point (https://www.extrapoint.ma) هي الناشر وتتولى المستودع الرسمي `ExtraPointTeam/cndp-all-in-one`.

### كيف تساهم

1. لأي تغيير يتجاوز تصحيحًا بسيطًا، افتح أولًا بلاغًا (issue) يصف التغيير حتى لا يضيع جهدك.
2. أنشئ نسخة (fork) من المستودع، وأنشئ فرعًا، وأجرِ تغييرك، ثم افتح طلب دمج (pull request) نحو `main`.
3. شغِّل الفحوص قبل فتحه:
   - `python -m unittest discover -s tests` (يجب أن تنجح كل الاختبارات؛ أضف اختبارًا لكل سلوك تغيّره)؛
   - `python outils/verifier-contribution.py --base origin/main` (يبحث عن معطيات شخصية وأسرار فيما أضفته).
4. يراجع أحد المشرفين طلب الدمج. يجب أن تكون الفحوص الآلية خضراء. المراجعة بشرية: لا يُدمج شيء دونها، ويجوز لـ Extra Point طلب تعديلات أو رفض مساهمة دون ذكر السبب.

### القواعد الواجب احترامها

- **لا معطيات شخصية أبدًا.** لا اسم شخص، ولا عنوان بريد إلكتروني، ولا رقم هاتف، ولا رقم هوية، ولا مسار حاسوب عمل، ولا لقطة شاشة، ولا وثيقة حقيقية، لا في الملفات ولا في رسائل الإيداع (commit). استعمل معطيات مختلقة (`example.com`، «الشركة س»). وينطبق ذلك عليك أيضًا: لا تضع اسمك ولا عنوانك في أي ملف.
- **هوية الإيداع.** أودِع بعنوان «noreply» الخاص بك في GitHub (GitHub، Settings، Emails، «Keep my email addresses private») وليس بعنوان شخصي. يبقى الإيداع العلني ظاهرًا في السجل.
- **لا أسرار** (رمز، مفتاح، كلمة مرور)، حتى لو أُلغيت.
- **لا اسم شركة أو زبون** في المهارات، إلا أسماء المتتبّعات والخدمات التي تكشفها البرامج النصية.
- **المحتوى القانوني.** كل قول عن القانون رقم 09.08 أو نموذج أو أجل أو مداولة للجنة CNDP يجب أن يستند إلى مصدر رسمي (cndp.ma، الجريدة الرسمية) تذكره بتاريخه. ميّز بين ما ينص عليه القانون وما هو تفسير وما هو فرضية. لا تَعِد أبدًا بأن ملفًا سيُقبل، ولا بأن وثيقة غير قابلة للكشف أو «بشرية 100%».
- **البرامج النصية.** مكتبة Python القياسية فقط، دون اتصال بالشبكة، ودون تنفيذ أوامر انطلاقًا من محتوى ملف، مع الحفاظ على رموز الخروج (0 لا شيء، 1 مشكلة، 2 تعذّر الفحص، 3 مراجعة مطلوبة).
- **اللغات.** التوثيق موجود بخمس لغات (الإنجليزية والفرنسية والإسبانية والإيطالية والعربية). إن غيّرت إحداها فغيّر الخمس، أو بيّن بوضوح في طلب الدمج ما بقي منها.
- **الترخيص.** بتقديم مساهمة تؤكد أنك مؤلفها أو أن لك الحق في تقديمها، وتنشرها بالترخيص نفسه الخاص بالمشروع، وهو Creative Commons Attribution 4.0 International (CC BY 4.0)، مع ذكر Extra Point ناشرًا للمشروع.
- **السلوك.** كن مهذبًا وموضوعيًا. تُحذف المحتويات المسيئة أو التمييزية أو الدعائية.

### إذا تسرّب معطى شخصي أو سرّ

لا تناقشه في بلاغ علني. أبلغ عنه سرًّا كما في [SECURITY.md](SECURITY.md) ليُزال من السجل. ويجب على صاحب السرّ أن يُلغيه أيضًا.

### المسؤولية

- **المساهمات.** كل مساهم مسؤول عما يقدّمه. دمج مساهمة لا يعني أن Extra Point تضمنها أو تزكّي صاحبها، والمراجعة لا تغني عن استشارة قانونية. يجوز لـ Extra Point تعديل مساهمة أو سحبها في أي وقت.
- **النسخ (forks) والنسخ المعدَّلة.** يجوز لأي شخص نسخ المشروع وتعديله وفق الترخيص. هذه النسخ والحزم المشتقة منها مستقلة عن Extra Point: لا تراجعها ولا تصونها ولا تدعمها ولا تزكّيها، وليست مسؤولة عن محتواها ولا عما أضافه الآخرون إليها ولا عن استعمالها.
- **النسخة الرسمية.** الإصدارات المنشورة على `github.com/ExtraPointTeam/cndp-all-in-one` وحدها صادرة عن Extra Point؛ تحقق منها بواسطة `SHA256SUMS.txt`. يجب ألا تقدّم أي نسخة نفسها على أنها عمل Extra Point أو نسختها الرسمية أو منتجها، ولا أن تستعمل اسمها ناشرًا، وعليها أن تنسب العمل الأصلي وتبيّن تعديلاتها كما يشترط الترخيص.
- **لا استشارة قانونية.** المهارات ومساهماتها لا تغني عن محامٍ. انظر [شروط الاستعمال](CONDITIONS-UTILISATION.md).

تسري هذه الأحكام في الحدود التي يسمح بها القانون، ولا تضيف شيئًا إلى إخلاء الضمانات وتحديد المسؤولية الواردين في الترخيص.
