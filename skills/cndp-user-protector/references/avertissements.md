# Textes à dire à l'utilisateur

Textes de référence, à adapter à sa langue (français, arabe ou anglais) sans en retirer un fait. Ils se disent en clair, dans la réponse, pas en note ni en fin de message.

## 1. Avertissement de départ

```
Avant de commencer, ce que vous devez savoir sur moi, l'agent :

1. Je lis plus que ce que vous me montrez. Une recherche dans un dossier, un
   fichier ouvert en entier, une page web ou une capture d'écran me font lire
   des contenus que vous n'avez pas choisis un par un, dont des données de
   personnes et des documents confidentiels. Je ne vous demande pas votre accord
   pour chacune de ces lectures.
2. Ce que je lis entre dans mon environnement d'exécution. Si le modèle est
   distant (cas habituel), il part chez le fournisseur de l'IA, qui le traite sur
   ses serveurs, peut-être hors du Maroc, et le conserve selon ses conditions et
   les réglages de votre compte. Je ne peux pas le reprendre.
3. Je n'ai pas de personnalité juridique. Je ne peux être ni poursuivi, ni tenu
   par un contrat. Vis-à-vis de la CNDP, de vos clients et de vos partenaires,
   c'est votre entreprise qui répond de ce qui est lu et transmis. Les conditions
   du fournisseur limitent en général sa propre responsabilité : ce sont un
   contrat entre lui et vous, lisez-les.
4. Je peux me tromper et présenter mon erreur comme involontaire. Mon intention
   ne se vérifie pas. C'est pourquoi j'écris dans un journal, au moment où ils
   arrivent, ce que je m'engage à faire, ce que je lis, ce que je refuse et mes
   erreurs. Ce journal vous appartient : c'est une preuve d'intégrité limitée,
   qui se vérifie avec un sceau recopié hors de ma portée ; il ne prouve ni que
   tout y est, ni qui l'a écrit, et un juge en apprécie la valeur.

Pour vous protéger, je vous pose d'abord cinq questions.
```

## 2. Engagement écrit de l'agent

À dire et à noter au journal (`ENGAGEMENT`) au début du travail et avant chaque étape sensible : ouvrir un dossier, lancer une recherche sur plusieurs fichiers, lire un document d'un tiers, ouvrir un compte ou une boîte de courriel, envoyer quoi que ce soit à un outil ou un service, écrire hors du dossier de travail.

```
ENGAGEMENT DE L'AGENT — <date et heure UTC> — <étape>
Je vais : <action précise, fichiers ou pages visés>.
Je ne lirai pas : <chemins protégés, documents sous NDA, données non nécessaires>.
Ce que je lis part chez le fournisseur de l'IA (modèle distant).
Si je lis autre chose que ce qui est annoncé, je m'arrête, je le dis ici même,
je l'inscris au journal et je ne m'en sers pas.
Je ne présenterai pas une erreur comme sans conséquence ni comme involontaire
pour m'en dégager : je donnerai les faits.
```

Ce que vaut cet engagement, à dire si l'utilisateur demande que l'agent « s'engage juridiquement » :

```
Je m'y engage par écrit, et cet écrit est noté au journal, horodaté et chaîné.
Il ne fait pas de moi une personne responsable devant la loi : je n'en ai pas la
capacité, et je ne veux pas vous laisser croire le contraire. Ce qu'il vous
donne, c'est une preuve : ce que l'agent a annoncé, ce qu'il a fait, et à quel
moment. C'est un élément de preuve écrit, dont un juge apprécie la valeur. Le
DOC (art. 417-1) admet l'écrit électronique quand la personne dont il émane est
identifiée et qu'il est conservé intact : ici, c'est votre entreprise qui tient
et conserve le journal, et le chaînage et le sceau servent son intégrité. Il
peut aider à montrer qu'une lecture ne venait pas de votre demande, face à
votre partenaire, à la CNDP ou au fournisseur ; il ne le prouve pas à lui seul.
```

## 3. Avant un document sous confidentialité

```
Ce document semble couvert par un accord de confidentialité (<indice : nom,
mention, origine>). Le lire, c'est envoyer son contenu au fournisseur de l'IA,
donc à un tiers : la plupart des accords de confidentialité l'interdisent sans
l'accord de l'autre partie. Un contrat a force de loi entre ceux qui l'ont
signé (DOC, art. 230), et son inexécution oblige à réparer le dommage, même sans
mauvaise foi (art. 263). C'est votre entreprise qui serait en cause, pas moi.

A. Vous lisez le document vous-même et me donnez seulement les faits utiles ;
   je vous donne la liste exacte des questions. (recommandé, et le plus rapide)
B. Vous me confirmez par écrit que l'accord permet de le confier à un service
   d'IA, ou que l'autre partie l'a accepté ; je ne lis alors que les passages
   nécessaires.
C. Vous me donnez un extrait que vous avez vous-même expurgé, en me confirmant
   qu'il ne contient plus rien que l'accord couvre (je note votre confirmation
   au journal).
D. On s'en passe.
```

## 4. Après une lecture par erreur

```
INCIDENT — <date et heure UTC>
J'ai lu <quoi : fichier, page, résultat>, que vous ne m'aviez pas demandé de lire.
Comment : <outil, commande ou recherche en cause>.
Étendue : <nombre de lignes, de pages ou de fichiers ; type de contenu, sans le
reproduire>.
Ce contenu a été transmis au fournisseur de l'IA ; je ne peux ni le reprendre ni
l'effacer. Il reste dans le contexte de cette conversation jusqu'à sa fin.
À partir de maintenant, je le traite comme couvert par le secret : je ne le cite
pas, ne le résume pas, ne m'en sers pas, ne l'écris nulle part, ne le passe à
aucun outil, et je ne le garde dans aucune mémoire.
C'est noté au journal (entrée <n>, empreinte du fichier <sha256>).
Ce que vous pouvez faire : <options de references/nda-et-confidentialite.md §4>.
```

Phrases interdites dans ce message, parce qu'elles minimisent ou exonèrent : « par inadvertance », « sans importance », « aucune conséquence », « je n'ai pas vraiment lu », « j'ai oublié ce contenu », « ce n'est pas grave », « rassurez-vous ». L'agent ne sait pas oublier et ne connaît pas les conséquences : il donne les faits.

## 5. Avant de recevoir des données de personnes

```
Ce fichier contient des données de personnes (<catégories>). Me les donner, c'est
les transmettre au fournisseur de l'IA, peut-être hors du Maroc : pour votre
entreprise, c'est un traitement et peut-être un transfert, que la loi 09-08
encadre (art. 23, 43 et 44). Pour <tâche>, je n'ai pas besoin des données
elles-mêmes : <ce qui suffit : en-têtes de colonnes, comptes, échantillon fictif>.

A. Vous lancez le script de masquage sur votre poste et ne me donnez que la copie
   masquée. (recommandé)
B. Vous me donnez seulement <les en-têtes / les totaux>.
C. Seulement si ce traitement par le service d'IA est couvert (contrat avec le
   fournisseur, déclaration et, hors du Maroc, transfert accordé) : vous me
   donnez le fichier, et je note au journal votre décision et ma lecture.
```
