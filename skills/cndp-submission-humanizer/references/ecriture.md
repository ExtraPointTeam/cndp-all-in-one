# Écrire comme une entreprise qui s'adresse à une administration

Le lecteur est un agent de la CNDP, ou le service d'un prestataire, qui traite des dizaines de dossiers. Ce qui gagne son esprit : un message qu'il comprend en trente secondes, qui lui épargne une question et qui le traite avec égard. La chaleur vient de la courtoisie et du soin, pas des compliments.

## 1. La recette d'un courriel

Dans cet ordre, en texte simple (pas de gras, pas de titres, pas d'émoji) :

1. **Objet** précis et complet : quoi, pour qui, quels formulaires. « Dépôt d'une déclaration F211 et d'une demande F118 – <raison sociale> – Gestion des clients ».
2. **Appel** : « Madame, Monsieur, ».
3. **Première phrase = la demande** : « Nous vous adressons la déclaration… ». Pas de préambule.
4. **Contexte en deux ou trois phrases** : ce que fait l'entreprise, ce que couvre le dépôt, ce qui est joint. Des faits, des chiffres, des noms de traitement repris à l'identique des formulaires.
5. **Pièces jointes** numérotées comme au bordereau.
6. **Ce que vous attendez** : un accusé de réception, un récépissé, une réponse à une question fermée.
7. **Disponibilité concrète** : une personne nommée, sa fonction, un numéro, des horaires. Une offre précise vaut mieux que « n'hésitez pas ».
8. **Remerciement sobre**, une fois : « Nous vous remercions de l'attention portée à ce dossier. »
9. **Formule de politesse** : « Veuillez agréer, Madame, Monsieur, l'expression de nos salutations distinguées. »
10. **Signature** : nom et fonction du signataire, raison sociale, téléphone, adresse électronique de l'entreprise.

En arabe : « تحية طيبة وبعد، » en ouverture ; « وتفضلوا بقبول فائق عبارات التقدير والاحترام. » en clôture. En anglais : « Dear Sir or Madam, » et « Yours faithfully, ».

## 2. Ce qui rend un texte humain

- **Le « nous » de l'entreprise**, qui parle de ce qu'elle fait, avec ses mots à elle : le nom réel des traitements, des outils, des services.
- **Des détails vrais et précis** : une date, un nombre de clients, le nom d'une page du site. Un texte générique sonne faux parce qu'il pourrait concerner n'importe qui.
- **Des phrases de longueur variée**, la plupart courtes. Une idée par phrase, un sujet par paragraphe.
- **Des liaisons simples** : « Par ailleurs », « Enfin », « C'est pourquoi », sans en mettre partout.
- **Un aveu honnête vaut mieux qu'une assurance** : « La réponse de notre hébergeur sur la durée de conservation est attendue ; nous vous la transmettrons dès réception » inspire confiance.
- **La retenue** : pas de superlatif, pas d'adjectif qui ne porte pas un fait, pas de promesse de conformité totale.

## 3. Tournures à éviter

Elles alourdissent un courrier et sonnent apprêtées :

- les entrées en matière vides : « Dans un monde en constante évolution », « À l'ère du numérique », « J'espère que ce message vous trouve en bonne santé » ;
- les annonces : « Il est important de noter que », « Il convient de souligner », « Force est de constater » ;
- les conclusions plaquées : « En somme », « En définitive », « En résumé », dans un message de dix lignes ;
- le vocabulaire de présentation commerciale : véritable, incontournable, robuste, fluide, holistique, synergie, levier, écosystème, paysage, pierre angulaire, au cœur de, sans précédent, tirer parti, mettre en lumière ;
- les enthousiasmes : « Absolument », « Excellente question », « Avec plaisir ! », les points d'exclamation ;
- les listes de trois adjectifs, les tirets cadratins en série, le gras, les titres dans un courriel ;
- « Voici », « Ci-dessous vous trouverez » en tête de message.

`scripts/verifier_texte.py` les signale (avertissements de style).

## 4. Réécrire un texte existant sans changer un fait

1. Garder l'original tel quel (`original.txt`).
2. Réécrire selon la recette.
3. Contrôler : `python <dossier-du-skill>/scripts/verifier_texte.py <texte réécrit> --reference original.txt --interdits "<noms à exclure>"`.
4. Tout fait manquant ou ajouté est bloquant : le remettre ou le retirer, jamais l'arrondir. Un nombre, une date, un article, un formulaire, une référence et une adresse restent identiques.
5. Le signataire relit la version finale avant l'envoi : c'est sa parole, pas celle de l'agent.

## 5. Messages aux prestataires

Même recette, ton de collaboration : une demande précise, des questions fermées (« confirmez-vous que les données sont hébergées en Irlande ? »), une date de réponse souhaitée et sa raison (« notre dépôt est prévu le… »), un remerciement. `cndp-submission`, `references/ecrire-aux-prestataires.md`, donne le contenu ; ce skill donne la forme.
