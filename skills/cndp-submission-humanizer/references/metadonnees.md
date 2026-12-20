# Métadonnées des fichiers joints

Un fichier en dit plus que son contenu : qui l'a créé, sur quel logiciel, à quelle heure, en combien de minutes d'édition, avec quels commentaires. Ces traces peuvent révéler un nom de salarié, un poste de travail, un outil, des versions de travail ou des remarques internes. On les **retire** ; on ne les **fabrique** jamais.

## 1. Ce que contient chaque format

| Format | Où | Ce qui s'y trouve |
|---|---|---|
| Word, Excel, PowerPoint (.docx, .xlsx, .pptx) | `docProps/core.xml` | auteur, dernier modificateur, numéro de révision, dates de création, de modification et d'impression, mots-clés, description |
| | `docProps/app.xml` | logiciel et version, société, responsable, modèle, **temps total d'édition** (en minutes) |
| | `docProps/custom.xml` | propriétés personnalisées (chemins, identifiants internes) |
| | `word/*.xml` | identifiants de sessions d'édition (rsid), **modifications suivies**, **commentaires** et leurs auteurs (`comments.xml`, `people.xml`) |
| | l'archive ZIP | date et heure d'écriture de chaque élément, à la minute près |
| PDF | dictionnaire Info | titre, auteur, sujet, mots-clés, logiciel créateur, producteur, dates de création et de modification |
| | bloc XMP | les mêmes informations, souvent en double, et l'historique de l'outil |
| | en-tête du fichier | une ligne de commentaire écrite par certaines bibliothèques (« Written by… ») |
| | anciennes révisions | un PDF modifié par ajouts successifs garde les versions précédentes, métadonnées comprises |
| | annotations | commentaires, surlignages, notes |
| Images JPEG | EXIF, XMP, IPTC | appareil, logiciel, auteur, date de prise de vue, **position GPS** |
| Images PNG | blocs tEXt, iTXt, zTXt, eXIf, tIME | logiciel, auteur, commentaire, date |
| Images (tous formats) | manifeste C2PA | provenance du fichier, signée : outil qui l'a produit ou modifié |

## 2. Le script

```
python <dossier-du-skill>/scripts/nettoyer_metadonnees.py inspecter <fichiers…>
python <dossier-du-skill>/scripts/nettoyer_metadonnees.py nettoyer --entree <fichier> --sortie <copie> [--auteur "<raison sociale>"]
```

Ce qu'il fait :
- Office : propriétés réduites au titre (et, avec `--auteur`, la raison sociale comme auteur, dernier modificateur et société) ; logiciel, version, temps d'édition, modèle, révision, dates et propriétés personnalisées retirés ; identifiants rsid retirés ; dates internes de l'archive mises à la valeur neutre 1980-01-01 00:00 (plancher du format ZIP, utilisé par les outils de construction reproductible, qui ne se présente pas comme une date réelle).
- PDF : dictionnaire Info vidé (titre gardé, auteur = raison sociale avec `--auteur`), XMP retiré, réécriture complète sans les anciennes révisions, ligne « Written by… » de l'en-tête effacée ; puis balayage des octets pour signaler toute trace restante.
- JPEG et PNG : EXIF, XMP, IPTC, commentaires et blocs de texte retirés sans recompresser l'image ; profil de couleur gardé.
- Les propriétés XML personnalisées liées au contenu (`customXml`) sont gardées et signalées ; l'orientation EXIF d'une image est conservée.
- Il inspecte l'original avant tout : un blocage n'écrit aucune copie. La copie est un fichier neuf, de même extension, inspecté après écriture : c'est ce contrôle qui compte, pas l'annonce du nettoyage.
- Codes de sortie : 0 = rien à signaler ; 1 = bloqué ; 2 = impossible ; 3 = traces restantes.

Ce qu'il bloque (code de sortie 1), parce qu'un script ne doit pas trancher à la place de l'auteur :
- **commentaires** et **modifications suivies** : les accepter ou les supprimer dans le logiciel (Word : Révision > Accepter toutes les modifications ; Révision > Supprimer tous les commentaires), puis relancer ;
- **annotations** d'un PDF : les retirer à la source et réexporter ;
- **document signé** (PDF ou Office) et **provenance C2PA** : le joindre tel quel, ou partir de la source non signée ;
- **pièces jointes** et **contenu actif** (JavaScript, lancement de programme) : les retirer à la source ;
- **PDF protégé par mot de passe** : la CNDP doit pouvoir l'ouvrir.

Ce qu'il ne fait jamais :
- inscrire une date, un temps d'édition, un auteur ou un logiciel qui ne sont pas vrais (seule exception, assumée : la date technique des entrées de l'archive Office, ci-dessus, que le format ZIP ne permet pas de laisser vide ; c'est le zéro du format, pas une date du document) ;
- modifier la date du fichier sur le disque ;
- retirer un manifeste C2PA : il le signale. Un tel manifeste certifie l'origine d'une image ; pour un dossier, joindre une vraie capture ou un vrai document plutôt qu'une image produite par un outil.

## 3. À faire à la main

- **Word**, sur une copie d'un document de l'entreprise : Fichier > Informations > Vérifier l'absence de problèmes > Inspecter le document, puis supprimer rubrique par rubrique ce qui est inutile, en relisant qu'aucun fait du document n'a disparu (en-têtes, pieds de page, texte masqué).
- **Exporter en PDF depuis Word** : dans les options d'enregistrement, décocher « Propriétés du document ».
- **Noms de fichiers** : ceux du bordereau, sans version de travail (« v3 », « final-final », « brouillon »), sans nom de personne ni d'outil.
- **Signature électronique** : nettoyer **avant** de signer ; toute modification après la signature l'invalide.
- **Courriel** : les en-têtes techniques du webmail ou du logiciel de messagerie ne se modifient pas ; ne pas chercher à le faire.

Une pièce d'un tiers, signée ou probante ne se nettoie pas : la joindre intacte et, si le contrôle du dossier y trouve une chaîne interdite, l'inscrire dans ses `tolerances` avec le motif. Quand un texte ou le destinataire exige une indication de provenance, la garder.

## 4. Pourquoi ne jamais antidater

Un dossier CNDP est une déclaration de faits signée par le représentant légal. Une date de création reculée ou un temps d'édition gonflé sont des faits faux sur les pièces de ce dossier : s'ils sont découverts, ils jettent le doute sur tout le reste. `cndp-submission` refuse toute antidate (`references/protection-utilisateur.md` §4). Un document fait vite et bien n'a rien à cacher : ce qui compte pour la CNDP, c'est qu'il soit complet, exact et signé.

Retirer les dates de création et de modification, le logiciel et le temps d'édition est permis : un fichier sans ces champs est courant (exports, documents nettoyés) et n'affirme rien de faux. Les remplacer par d'autres valeurs ne l'est pas.
