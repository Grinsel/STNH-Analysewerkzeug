# A.R.G.U.S. pour débutants

A.R.G.U.S. (Automated Report Generator & Unified Scanner) t’aide à signaler les bugs du mod Stellaris Star Trek: New Horizons (STNH). Tu décris ce qui s’est passé, l’outil en fait un rapport complet. Il ne modifie rien dans le mod, le jeu ou les sauvegardes. Il te faut Windows, Stellaris, le mod et Discord.

## 1. Télécharger et démarrer

Le plus simple est le paquet tout prêt, tu n’as rien à installer pour cela :

1. Ouvre [la page des paquets tout prêts](https://github.com/Spock55000/STNH-ARGUS/releases/latest) et télécharge `ARGUS_….zip`.
2. Clic droit sur le fichier, « Extraire tout… ». Choisis un dossier dans tes documents, pas « Programmes » : l’outil ne peut rien y enregistrer.
3. Dans le dossier ARGUS, double-clique sur `_ARGUS_START.bat`, le premier fichier sous les dossiers. Windows demandera peut-être confirmation, parce qu’il n’est pas signé.

Plus tard, tu obtiens les nouvelles versions dans **⚙ Réglages**, sous « Maintenance », avec **⬆ Chercher une nouvelle version …**. Tes rapports restent.

Si aucun paquet n’y est encore, ou si tu veux utiliser ton propre Python :

1. Ouvre [la page de l’outil](https://github.com/Spock55000/STNH-ARGUS), clique sur « Code » puis sur « Download ZIP ».
2. Clic droit sur le fichier, « Extraire tout… ». Choisis un dossier où tu as le droit d’enregistrer, par exemple dans tes documents.
3. Dans le nouveau dossier, double-clique sur `Starten.bat`.
4. Si le programme gratuit Python manque, la fenêtre le dit et ouvre la page correspondante après une touche. Installe Python 3.12 ou plus récent. S’il propose « Add python.exe to PATH », coche la case. Ensuite, double-clique de nouveau sur `Starten.bat`.

## 2. Quel niveau me convient ?

Au premier lancement, tu vois trois cartes :

- **Débutant** : signaler des bugs, pas à pas. Clique sur **Commencer ici**.
- **Avancé** : chercher toi-même, gérer beaucoup de rapports ([guide](fortgeschritten.md)).
- **Expert** : pour traquer les bugs dans le code, demande d’autres programmes ([guide](experte.md)).

![Premier lancement : « Welcome to A.R.G.U.S. » avec les trois cartes Beginner, Advanced et Expert, le bouton « Start here » est mis en évidence](../en/bilder/anfaenger_1.png)

Tu peux changer à tout moment avec le bouton en haut à droite, sur lequel figure ton niveau. Ton rapport reste. La langue est celle de Windows, tu la changes en haut à droite.

Ensuite, tu vois **🏠 Accueil** avec trois cartes : **🐞 Signaler un bug**, **📋 Mes rapports** et **❓ En bref**. En dessous se trouve ce qui t’attend.

![Page d’accueil pour les débutants : trois cartes, et en dessous « Continuer » et « T’attend » avec une question](../en/bilder/anfaenger_7.png)

L’outil cherche lui-même le mod et Stellaris, il ne te demande jamais de dossier. Il prend la version activée dans le launcher de Stellaris, sinon la bêta, sinon celle du Steam Workshop. Si l’on ne sait pas avec certitude ce qu’est ton dossier, il pose la question une fois, avec deux boutons : **Depuis le Steam Workshop** ou **Bêta de l’équipe**. Si STNH manque complètement, abonne-toi au mod dans le Steam Workshop, puis clique sur **↻ Chercher à nouveau**.

## 3. Ton premier rapport

Clique sur **🐞 Signaler un bug**. **Suivant ▶** passe à la suivante des quatre étapes, **◀ Retour** à la précédente.

### Étape 1 : que s’est-il passé ?

1. **Titre court** : par exemple « Event window shows no empire name ».
2. Écris en dessous ce qui s’est passé et ce à quoi tu t’attendais. En anglais, s’il te plaît : le forum est en anglais. Les textes du jeu entre guillemets peuvent rester dans ta langue.
3. **ID d’événement ou texte du jeu** : le titre de la fenêtre d’événement suffit. L’ID d’événement est son numéro. En dessous, on t’explique comment l’afficher.
4. « Dernière action » : ce que tu as fait juste avant.
5. Image : dans le jeu, Win + Shift + S, choisis la zone, puis ici **📋 Image du presse-papiers**.

![Étape 1 remplie : titre « Event window shows no empire name », deux phrases de description en anglais, une image est jointe](../en/bilder/anfaenger_2.png)

### Étape 2 : ce qui a été trouvé

L’outil cherche l’événement, la sauvegarde la plus récente, les versions et `error.log`, la liste des erreurs de Stellaris. Si plusieurs événements correspondent, clique sur l’un d’eux. S’il n’en trouve aucun, ce n’est pas grave. Mauvaise sauvegarde ? Prends **Choisir une autre sauvegarde …**.

![Étape 2 après la recherche : lignes cochées pour l’événement, la sauvegarde, les versions, error.log et la capture d’écran, avec en dessous la liste de deux événements correspondants](../en/bilder/anfaenger_3.png)

### Étape 3 : vérifier le rapport

Ajoute l’empire, l’année et la carte s’ils manquent. En bas se trouve le post, au-dessus un feu tricolore. Orange : il manque quelque chose d’indispensable, ou il reste du texte en allemand. Gris : il manque quelque chose d’utile. Vert : terminé. Si la version du mod manque, un champ apparaît pour elle. Elle est affichée dans le menu principal du jeu. L’outil ne vérifie pas ce que montre ton image.

![Étape 3 avec le feu vert : empire, année et carte sont remplis, avec en dessous le post terminé en anglais](../en/bilder/anfaenger_4.png)

### Étape 4 : vers Discord

1. Ouvre le forum des bugs avec le bouton en haut de la fenêtre. Nouveau sur le serveur Discord du mod ? D’abord **↗ Invitation au serveur Discord** ([discord.gg/pdg](https://discord.gg/pdg)).
2. Appuie sur le grand bouton et colle les mots de recherche dans Discord avec Ctrl + V. Si le bug existe déjà, réponds-y au lieu de le signaler à nouveau.
3. Appuie encore sur le bouton et colle : d’abord le titre, puis le texte, puis les pièces jointes. Le bouton indique toujours ce qui vient ensuite.
4. Dans Discord, choisis les tags (mots-clés) que le bouton indique à la fin, et envoie le post.
5. Clic droit sur ton post, « Copier le lien ». Colle le lien dans l’outil et clique sur **✓ Terminer le rapport**.

![Étape 4 : en haut les boutons vers le forum et l’invitation, puis le grand bouton pour l’étape suivante, avec en dessous le champ contenant le lien, la case « Also report to the public report repo » est cochée](../en/bilder/anfaenger_5.png)

Cela marche aussi sans Discord : désactive **Utiliser Discord** sous **⚙ Réglages** → **Messages**. L’étape s’appelle alors « Envoyer le rapport », et tu ne signales que dans le dépôt des rapports.

### Pour finir, le dépôt des rapports

C’est la collection publique des rapports sur GitHub. La case **Signaler aussi au dépôt public des rapports** est déjà cochée, c’est pourquoi un aperçu s’ouvre après **✓ Terminer le rapport**.

- Il te faut seulement un compte GitHub gratuit, personne n’a besoin de t’autoriser. **Se connecter à GitHub** affiche un code que tu saisis dans le navigateur. L’outil ne voit jamais ton mot de passe.
- Seul **🌐 Signaler publiquement** envoie le rapport.
- Sans compte : **Terminer sans le dépôt**, et l’outil ne demande plus.
- Les images et les sauvegardes, tu les joins ensuite toi-même dans le navigateur : **📂 Ouvrir le dossier** montre les fichiers, **↗ Ouvrir le rapport** la page. Glisse-les là dans un commentaire.
- Si l’envoi échoue, **↗ Formulaire du navigateur** mène au même but.

![Fenêtre « Report to the reports repo », connecté : aperçu du rapport, en bas le bouton « 🌐 Report publicly »](../en/bilder/anfaenger_6.png)

**＋ Nouveau rapport** commence le suivant, **💡 Nouvelle suggestion** sert aux idées. Si l’équipe pose une question, « 1 question » s’affiche sur « Accueil ». Un clic montre la question : écris la réponse, copie-la et colle-la dans le post.

## 4. Où sont mes données ?

Tout se trouve dans le dossier de l’outil sur ton PC, tes rapports dans `faelle`. Ne supprime donc pas ce dossier. L’enregistrement est automatique.

Seul quitte ton PC ce que tu colles dans Discord et ce que tu envoies avec **🌐 Signaler publiquement**. Tout le monde sur Internet peut le lire, sous ton nom GitHub. Ton nom d’utilisateur Windows est d’abord retiré des chemins, les noms de joueurs des sauvegardes. Dans les logs, les noms des autres joueurs restent.
