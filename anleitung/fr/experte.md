# A.R.G.U.S. pour experts

> Ce guide ajoute seulement ce qu’il y a en plus au niveau Expert. La fenêtre, la chasse aux bugs, le rapport de bug, les rapports, le dépôt des rapports, le plan de test et les réglages sont décrits dans le [guide pour utilisateurs avancés](fortgeschritten.md) et valent ici de la même façon.

Pour traquer les bugs dans le code du mod, avec l’IA si tu veux.

Principe : ce qui figure dans le rapport est soit testé en jeu, soit prouvé par les fichiers. L’IA aide à chercher et à expliquer, elle ne décide rien. Les corrections sont essayées dans un petit mod à part, le mod lui-même reste inchangé.

À ce niveau, tu peux écrire dans ta langue, le rapport est traduit à la fin. Sont en gras les boutons, les espaces, les champs et les cases à cocher.

- [1. Configurer Expert](#1-configurer-expert)
- [2. La fenêtre à ce niveau](#2-la-fenêtre-à-ce-niveau)
- [3. Analyse avec l’IA](#3-analyse-avec-lia)
- [4. Rapport de bug avec IA et traduction](#4-rapport-de-bug-avec-ia-et-traduction)
- [5. Beaucoup de brouillons avec l’IA](#5-beaucoup-de-brouillons-avec-lia)
- [6. Claude et les réponses des développeurs](#6-claude-et-les-réponses-des-développeurs)
- [7. Mod de test](#7-mod-de-test)
- [8. Localisation](#8-localisation)
- [9. Textes et aperçu](#9-textes-et-aperçu)
- [10. Événements et flags](#10-événements-et-flags)
- [11. MIDAS, la vérification complète](#11-midas-la-vérification-complète)
- [12. Comparer des versions de Stellaris](#12-comparer-des-versions-de-stellaris)
- [13. Benchmarks et valeur des IA locales](#13-benchmarks-et-valeur-des-ia-locales)
- [14. Pour consulter](#14-pour-consulter)

## 1. Configurer Expert

Au premier passage au niveau « Expert », la fenêtre « Configurer Expert » s’ouvre d’elle-même. Plus tard, tu la trouves sous **⚙ Réglages** → **IA** → **🧭 Configurer Expert …**. En bas de la fenêtre principale figure chaque IA que tu utilises, avec son état. Un clic sur son nom ouvre directement l’étape correspondante. Il y a six étapes : Ollama, modèle local, modèle d’image, Claude Code, ChatGPT et Gemini.

- Chaque étape affiche « ✓ déjà là », « – manquant » ou « ignoré ». **Passer** marche toujours, **Vérifier à nouveau** regarde ce qui est là entre-temps. « Expert » fonctionne aussi sans aucune IA.
- Tu installes toi-même les programmes depuis la page officielle, le bouton l’ouvre. L’outil n’installe rien et ne te connecte nulle part. Il ne télécharge des modèles que sur un clic.
- **Fermer** au milieu n’est pas un problème, la prochaine fois on reprend là.
- S’il manque quelque chose pour un bouton, il est grisé. Un clic dessus dit ce qui manque, et **🧭 Configurer pas à pas** ouvre exactement cette étape. Les autres boutons fonctionnent. Quand l’IA est là plus tard, il devient utilisable sans redémarrage, au plus tard après **↻** ou **Vérifier à nouveau**.
- Le bouton pour Gemini n’apparaît que lorsqu’une clé est saisie.

Les informations sur Ollama et Claude Code ont été vérifiées le 28.12.2026 sur les pages officielles.

### Étape 1 : Ollama

[Ollama](https://docs.ollama.com/windows) est un programme gratuit. Il fait tourner une IA sur ton PC, sans compte. Tes textes restent sur ton PC.

Il te faut :

- Windows 10 22H2 ou plus récent, Home ou Pro. Les droits d’administrateur ne sont pas nécessaires.
- Au moins 4 Go d’espace pour le programme. Les modèles s’ajoutent à cela.
- Pour une vitesse correcte, une carte graphique avec beaucoup de mémoire. Chez NVIDIA, le pilote 551.61 ou plus récent.

Voici comment faire :

1. Clique sur **↗ Ouvrir la page d’Ollama** ([ollama.com/download/windows](https://ollama.com/download/windows)).
2. Télécharge le fichier là-bas et ouvre-le.
3. Ensuite, Ollama tourne en arrière-plan. Reviens à l’outil et clique sur **Vérifier à nouveau**.
4. S’il affiche « ✓ déjà là », continue avec **Suivant ▶**.

### Étape 2 : modèle local

Le modèle est l’IA proprement dite. Plus il est grand, meilleures sont les réponses, mais il doit tenir dans la mémoire de ta carte graphique. Sinon il devient très lent. L’outil lit la mémoire de ta carte et en présélectionne un qui convient :

| Modèle | Téléchargement | Mémoire graphique | |
|---|---|---|---|
| `qwen3.8:27b` | 17,7 Go | à partir de 24 Go | le recommandé, mesuré avec des cas réels |
| `qwen3:14b` | 9,3 Go | à partir de 16 Go (estimation) | pas mesuré avec cet outil |
| `qwen3:8b` | 5,2 Go | à partir de 10 Go (estimation) | pas mesuré, aide peu pour les cas difficiles |

1. S’il y a déjà un modèle sur ton PC, choisis-le en haut et clique sur **Utiliser celui-ci**. Le modèle choisi reste réglé.
2. Sinon, clique sur l’un d’eux. En dessous, on voit s’il y a assez de place. Après le téléchargement, il doit rester 3 Go libres.
3. Clique sur **⬇ Télécharger**. La barre montre la progression, **Annuler** arrête. La prochaine fois on reprend là. Si tu fermes la fenêtre, le téléchargement s’arrête aussi.

Les modèles se trouvent dans ton dossier utilisateur sous `.ollama`. S’il n’y a pas assez de place, tu les déplaces avec la variable d’environnement `OLLAMA_MODELS`, un réglage de Windows où est indiqué le nouveau dossier. La page d’Ollama explique comment faire.

À propos du modèle recommandé : dans le cas d’épreuve de Spock, il a consulté les fichiers 11 fois et a trouvé la cause seul. `qwen3-coder:30b` n’a rien consulté et a deviné. Les [benchmarks](#13-benchmarks-et-valeur-des-ia-locales) mesurent ce que vaut ton modèle.

### Étape 3 : modèle d’image

Pas nécessaire. `qwen3-vl:8b-instruct` (6,2 Go, à partir de 8 Go de mémoire graphique) lit le texte de tes images et l’écrit dans la description. Il se télécharge comme le modèle précédent. Sans lui, tu recopies toi-même l’essentiel.

### Étape 4 : Claude Code

[Claude Code](https://code.claude.com/docs/en/setup) est un programme d’Anthropic. C’est Claude qui trouve le mieux les causes difficiles, et il vérifie ce que dit l’IA locale.

Il te faut :

- Windows 10 1809 ou plus récent et 4 Go de RAM. Les droits d’administrateur ne sont pas nécessaires.
- Un compte Pro, Max, Ultra, Team, Enterprise ou Console. Le compte gratuit ne suffit pas. Chaque requête consomme du quota, l’outil demande avant.

Voici comment faire :

1. Clique sur **↗ Ouvrir le guide d’Anthropic**. Plusieurs voies y sont décrites.
2. Une voie est WinGet, le programme d’installation de Windows. Le paquet s’appelle `Anthropic.ClaudeCode`, la commande exacte est sur la page. Par cette voie, Claude Code ne se met pas à jour tout seul ensuite.
3. Ouvre ensuite une nouvelle fenêtre d’invite de commandes et saisis `claude --version`. Si un numéro de version apparaît, le programme est là.
4. Saisis une fois `claude` et connecte-toi dans le navigateur.
5. De retour dans l’outil, clique sur **Vérifier à nouveau**. Si Claude Code manque encore, ferme l’outil une fois et relance-le. Il vérifie seulement que le programme est là, pas que tu es connecté.

### Étape 5 : ChatGPT

Pas nécessaire. L’outil interroge ChatGPT via [Codex](https://learn.chatgpt.com/docs/codex/cli), le programme d’OpenAI. Il te faut un compte ChatGPT payant, le gratuit ne suffit pas, et Windows 11 version 24H2 ou plus récente. Chaque requête compte dans ton quota, l’outil demande avant.

1. Clique sur **↗ Ouvrir le guide d’OpenAI** et installe Codex.
2. Tape `codex login` dans l’invite de commandes et connecte-toi dans le navigateur. L’outil ne touche pas à ta connexion.
3. Clique sur **Vérifier à nouveau**. L’outil essaie aussi, sans requête, si Windows peut confiner Codex en sécurité. Sinon, il n’utilise pas ChatGPT.

### Étape 6 : Gemini

Pas nécessaire. Gemini est l’IA de Google et demande sa propre clé, une sorte de mot de passe pour les programmes. Des extraits du mod et ta description partent alors chez Google. Selon le compte, Google peut les réutiliser.

1. Clique sur **⚙ Ouvrir Réglages, « IA »**.
2. Lis **↗ Conditions** et **↗ Tarifs**. Pour les programmes fournis à des utilisateurs dans l’UE, en Suisse et au Royaume-Uni, Google n’autorise que la version payante. Si tu travailles avec une Bêta non publique, lis cela avant.
3. **↗ Obtenir une clé** ouvre [aistudio.google.com/apikey](https://aistudio.google.com/apikey). Crées-y une clé et copie-la.
4. Colle-la à **Clé :** et clique sur **Enregistrer**. Elle n’est rangée que dans le gestionnaire d’identification de Windows. **Supprimer la clé** l’en retire ; chez Google elle reste valable tant que tu ne l’y supprimes pas.
5. Choisis le modèle. **Tester la connexion** envoie une toute petite requête.

### Tout est prêt

En bas à droite de la fenêtre principale se trouvent deux étiquettes : « Ollama prêt » (IA locale, vert) et « Claude Code » (jaune). En couleur veut dire disponible. **↻** à côté du modèle regarde de nouveau. Sous **⚙ Réglages** → **IA**, un tableau montre quelle IA passe par quelle voie, ce qu’elle coûte et dans quel état elle est.

### Quelle IA pour quoi

- Bugs de texte et d’infobulle : local, vérificateur « automatique ». Mécanique, plantages, performance (vitesse du jeu) : directement Claude.
- L’IA locale trouve la cause quand les preuves sont dans le contexte, c’est-à-dire dans le texte qu’elle reçoit. Ses propositions de correction et sa propre contre-vérification ne sont pas fiables, la contre-vérification approuve volontiers. Choisis donc le vérificateur « automatique » ou « Claude » et teste toujours les propositions.
- Tu choisis avec quoi tu travailles sous **⚙ Réglages** → **IA**, à **Quelle IA utilises-tu ?**. Celles que tu décoches disparaissent de tout l’outil. **IA principale** est l’IA sur les boutons, les vérificateurs passent l’un après l’autre. Cela marche aussi sans aucune IA locale, Ollama n’est alors ni cherché ni démarré.
- Sans IA locale, tout marche aussi avec Claude seul : si le vérificateur est réglé sur « local » et qu’il n’y a pas de modèle, la contre-vérification est supprimée, et c’est alors écrit au-dessus de l’analyse. **👁 Lire l’image** donne l’image à Claude après confirmation s’il n’y a pas de modèle d’image local. Aucune image n’est envoyée d’elle-même.
- Sans les deux IA, la recherche, le rapport de bug et les suggestions restent utilisables.

### Le coût

L’IA locale ne coûte rien. Avant chaque requête à Claude, l’outil demande et indique combien il y en aura au maximum. « Automatique » ne demande que si l’IA locale est incertaine ; avec « Non », son résultat reste. « Ne plus demander » désactive cela ; dans **⚙ Réglages**, tu peux le réactiver avec **Demander avant chaque requête à Claude**. Si le quota est épuisé, l’heure de reprise est indiquée quand Claude Code la donne. Rien n’est estimé.

C’est pareil pour ChatGPT, l’option s’y appelle **Demander avant chaque requête à ChatGPT**. Chaque requête compte dans le quota de ton compte ChatGPT.

## 2. La fenêtre à ce niveau

- Dans l’espace « Cas », à « Chercher », s’ajoutent les boutons pour analyser. La petite ligne « Réglages » en dessous se déplie : modèle local (**Modèle :**), **📊 Benchmarks** et contre-vérification.
- Dans **🔬 Vérifier le mod** figurent en plus **🌐 Localisation**, **🧩 Événements et flags** et **🔬 MIDAS**, dans **🧪 Tester** le **🧪 Mod de test** et **👁 Textes et aperçu**, dans **🔄 Versions** la comparaison de deux éditions de Stellaris.
- Dans les réglages s’ajoute la rubrique **IA**. L’IA explique dans la langue réglée sous « Général ».
- Pendant que Stellaris tourne, l’IA locale est très lente (le jeu occupe la mémoire graphique). Pour analyser, ferme le jeu ou prends Claude. Après chaque analyse, la barre d’état montre les tokens/s (à quelle vitesse elle écrit, un token est un morceau de mot) et la part en mémoire graphique.
- **⏹ Annuler** arrête une requête à l’IA en cours et libère l’interface.
- Le texte dans la fenêtre à part (**⧉**) suit aussi pendant qu’une IA écrit.
- Tu peux changer de cas pendant que l’IA ou la traduction tourne : le résultat va dans le cas pour lequel elle a été lancée. L’enregistrement a aussi lieu après chaque analyse et traduction.

### Continuer à travailler pendant que MIDAS ou Claude tourne

Ouvrir, modifier, créer, signaler des cas, statut, tags, échanges avec les développeurs, plan de test et mod de test continuent pendant que [MIDAS](#11-midas-la-vérification-complète) tourne. Seul est bloqué ce qui a besoin de l’IA ou de la recherche, ainsi que le changement du dossier du mod. Un clic dessus indique la raison en bas. En haut à gauche, on voit où en est MIDAS, un clic ramène la fenêtre au premier plan.

Il en va de même pour « ☁ Vérifier avec Claude » dans les échanges avec le développeur, pour la question complémentaire à Claude et pour « Analyser avec Claude ». Le résultat va dans le cas pour lequel tu as demandé, même si un autre est ouvert entre-temps. En haut à gauche apparaît **☁ Claude travaille, aller au cas**, un clic y mène. Une seule requête tourne à la fois. Si le cas est entre-temps dans les archives, la réponse s’y trouve. S’il est supprimé, elle se trouve dans le dossier de débogage, et une remarque apparaît en bas.

## 3. Analyse avec l’IA

Dans l’espace « Cas », à l’étape « Chercher », s’ajoute « Analyser (facultatif) ». Ici, tu peux décrire dans ta langue.

### Faire lire une image

Après l’ajout, le modèle d’image lit la capture d’écran ; **👁 Lire l’image** relit l’image affichée. Si `debugtooltip` est activé dans le jeu, il lit aussi l’ID d’événement et la clé interne (p. ex. `tr_might_5`). Les sauvegardes évaluées partent aussi à l’IA.

### Tâche pour l’IA (facultatif)

- **Tâche pour l’IA :** est une question ciblée, p. ex. « Vérifie si ces technologies peuvent être données à un empire qui n’est pas Borg ». Ou bien commence une ligne de la description par « Auftrag: ».
- Les bugs de texte n’ont généralement pas besoin de tâche : quand il s’agit d’un texte, l’IA vérifie d’elle-même si les langues sont mélangées, si le texte manque aussi dans d’autres langues, si une clé brute apparaît et si le texte allemand correspond à l’anglais, et elle propose une traduction. **ⓘ** à côté du champ montre toute la liste. Elle est dans `regeln.md` (section « immer mitprüfen ») et peut y être modifiée.
- Le champ grandit à mesure que tu écris ; pour les longues tâches, il y a **⤢ Grande fenêtre**.
- Les noms cités dans la tâche sont aussi recherchés. Cite donc les deux côtés sans hésiter, p. ex. « Pourquoi pas en proto-biomasse ? ».

Ce que dit la [chasse aux bugs](fortgeschritten.md#2-chasse-aux-bugs) sur la description et les termes de recherche vaut aussi pour la tâche : clés internes, ID de planètes et « Voulais-tu dire … ? ». Si la chaîne de déclenchement manque après la recherche, l’IA locale devine plutôt. Ajoute alors une clé ou prends Claude.

### Analyser

Au-dessus du résultat se trouve un encadré coloré : qu’est-ce que c’est ? Quelle est la solution ? Que fais-tu maintenant ? Un clic sur la ligne colorée le replie. Il ne va pas dans le rapport de bug.

- ✓ Vert : cause trouvée et confirmée.
- ◐ Jaune : trouvée, certains points restent ouverts (ils sont indiqués), ainsi que toute analyse sans contre-vérification.
- ? Orange : les preuves manquent.
- ✗ Rouge : réfutée ou interrompue, ne pas signaler ainsi.

Quand une analyse cite un fichier et une ligne, l’outil relit l’endroit sans IA et le transmet à la contre-vérification locale. Ce qui n’existe pas est indiqué aussi sous « Analyse IA » et compte comme non prouvé.

Au-dessus des résultats figure ce qui est envoyé à l’IA. Claude voit toutes les images du cas, même celles qui ne sont que dans le rapport de bug. L’IA locale ne voit pas d’images, seulement le texte lu qui est dans la description.

Les boutons :

- **🖥 Analyser en local** est gratuit et bon pour expliquer la cause. Si la recherche du cas a été faite avec une version plus ancienne, l’outil relance d’abord la recherche de lui-même.
  - Plusieurs points : si la tâche (sinon la description) contient plusieurs questions ou une énumération, une fenêtre montre les étapes. Tu peux les modifier, les décocher, en ajouter, ou tout envoyer quand même en une seule requête. Chaque point est traité séparément avec les occurrences correspondantes et enregistré aussitôt, à la fin vient un résumé. Après une interruption, clique de nouveau sur « Analyser en local » : on reprend à l’étape suivante.
  - Avec plusieurs brouillons à la suite, les points trouvés sont traités un par un sans confirmation. Avant le départ, le nombre d’étapes est indiqué, la case **Punkte einzeln bearbeiten** (traiter les points un par un) le désactive. On peut arrêter après chaque étape.
  - Si un long cas ne tient pas dans le contexte du modèle (`ollama_num_ctx` dans `einstellungen.json`), on retire d’abord les déclencheurs et les dernières occurrences, et en dernier les longs textes sont raccourcis. La barre d’état dit ce qui manque.
- **☁ Analyser avec Claude** : Claude cherche lui-même dans le mod et vanilla et propose une solution (coûte des tokens).
- **☁ Analyser avec Gemini** apparaît si une clé personnelle de Google est saisie dans **⚙ Réglages** → **IA**. Comme l’IA locale, Gemini consulte lui-même et ne fait que lire. Chaque étape compte comme une requête, une confirmation avec le nombre maximal précède. Des extraits du mod partent chez Google. Il peut aussi être choisi comme **Vérificateur**, mais « automatique » demande toujours Claude.
- **☁ Analyser avec ChatGPT** apparaît si tu utilises ChatGPT et que Codex est prêt ([étape 5](#étape-5--chatgpt)). ChatGPT regarde lui-même dans le mod et le jeu de base et ne fait que lire. Cela compte dans ton quota, une question vient avant.
- ChatGPT, Gemini et d’autres dans le navigateur : **📋 Copier le prompt**, puis choisis « pour le navigateur (ChatGPT, Gemini et autres) », colle-le là-bas (fais glisser les images dans le champ de saisie) et rapporte la réponse avec **📥 Coller la réponse d’une IA …**. L’outil la vérifie sans IA. Si tu veux, l’IA locale ou Claude la vérifie ensuite. Le clic droit dans « Analyse IA » montre la dernière réponse de chaque IA.
- **Gegenprüfung** (contre-vérification) : comme vérificateur, « automatique » est recommandé : vérification locale, Claude seulement si la vérification locale n’est pas concluante (verdict autre que CONFIRMÉ, contradiction dans la liste de contrôle ou un `event_target` qui n’est enregistré nulle part).
- Vérification automatique (sans IA) : si l’IA locale cite des fichiers, des événements ou des commandes qui ne sont pas dans les occurrences, ou aucun numéro de ligne, elle doit corriger une fois. Ce qui reste sans preuve ensuite est indiqué au-dessus de l’analyse.
- « CORRIGÉ » comme verdict veut dire : si Claude, en tant que vérificateur, a rejeté l’analyse locale, l’outil reprend la version de Claude. Elle n’a pas été revérifiée, teste-la donc en jeu.

### Question complémentaire à Claude

**Question complémentaire à Claude :** se trouve en bas à droite : insister, contredire ou donner un résultat de test (« Je l’ai testé, le nom reste vide »). Claude connaît l’historique du cas. Si la cause ou la solution change, l’outil reprend la nouvelle version. **☁ Demander** l’envoie, chaque question coûte des tokens. Pour les longues questions : **⤢ Grande fenêtre**. Fermer garde le texte, Ctrl + Entrée envoie.

Claude reçoit alors automatiquement l’état actuel : tes changements dans le mod de test (différence avec la Bêta), les marques ✓ / ✗ avec note, les essais ratés et les lignes du log. Claude peut aussi lire le journal de débogage du cas. Il suffit donc d’écrire : « J’ai changé quelque chose, regarde encore. » Enregistre le fichier avant.

### Sujet complexe

La case **Sujet complexe** (au-dessus des résultats) sert par exemple aux erreurs de calcul :

- La cocher avant. L’IA locale est alors bloquée, « Analyser avec Claude » marche aussi sans « Chercher dans le mod ».
- Claude doit suivre le calcul à travers les scripts, comparer avec vanilla, faire des exemples chiffrés et chercher des preuves contraires. Limite de temps : 30 au lieu de 10 minutes.
- Rien ne démarre tout seul. Mais le clic coûte nettement plus de tokens qu’une analyse normale.
- Un second passage seulement si le vérificateur choisi est explicitement « Claude » (coûte encore une fois).
- Utile dans la description : ce que dit l’infobulle (attendu), ce qui se passe en jeu (réel), avec des chiffres.

### L’IA locale consulte elle-même

Si le modèle choisi sait utiliser des outils, il peut chercher et lire dans le mod, Stellaris et le dossier du cas. Chaque étape apparaît avec 🔍 sous « Analyse IA », ce qui a été lu se trouve dans le journal de débogage (`…_nachgesehen.txt`).

- Consulter d’abord, affirmer ensuite : s’il donne une cause sans une seule étape de recherche, on lui demande une fois de consulter. Ensuite, on lit « Preuves manquantes ». Exception : les bugs de texte dont la preuve est déjà dans les occurrences. « Il manque … » ne vaut que s’il l’a cherché.
- Son propre « CONFIRMÉ » ne compte que s’il a consulté pour l’analyse. Sinon c’est Claude qui vérifie (vérificateur « automatique ») ou il est écrit « pas de verdict clair ».
- Il ne peut que lire. Les chemins hors de ces dossiers sont refusés, même via `..` ou des raccourcis.
- Limites par réponse : 12 étapes, 8 minutes, 40.000 caractères. **⏹ Annuler** agit aussitôt.
- Pour désactiver : **⚙ Réglages** → **IA** → **L’IA locale peut consulter elle-même**. Les modèles sans outils ne connaissent que les occurrences. C’est alors indiqué au-dessus des résultats et dans l’analyse.
- Sans IA, l’outil cherche avant et vérifie après : classe d’espèce, archétype, éthiques et gouvernement dans la sauvegarde, un tableau complet des étapes d’une situation, la longueur des fichiers. Si l’IA dit qu’une chose est mal écrite ou mal imbriquée alors qu’elle est écrite pareil dans le jeu de base, c’est réfuté et ne compte pas comme cause. Pour désactiver : **Chercher et vérifier plus pour l’IA** au même endroit.
- Modèles qui réfléchissent (p. ex. `qwen3.8:27b`) : la barre d’état montre « réfléchit … », le raisonnement n’est pas dans la réponse. Pour lui laisser de la place, ils reçoivent moins d’occurrences pour les longs cas. Celles qui sont omises apparaissent sous la ligne « autre occurrence ».

### Laisser Claude Code et Codex consulter (essai)

Si tu travailles avec Claude Code ou Codex sur le même PC, ils peuvent consulter des choses dans l’outil : lire un cas, chercher des rapports, trouver un événement ou une clé, comparer deux éditions à un endroit, lire le dernier journal, consulter les trouvailles de MIDAS et voir ce qui t’attend. Active cela sous **⚙ Réglages** → **IA**, puis **📋 Afficher l’entrée …** affiche la ligne toute prête à copier. L’outil ne modifie jamais lui-même les réglages de Claude Code ou de Codex. L’IA peut seulement lire, elle ne peut rien modifier, supprimer ou envoyer. Elle ne reçoit ni l’état de développement, ni les sauvegardes, ni les noms, ni les chemins complets. Ce qu’elle demande va à son fournisseur et consomme du quota.

**S’entraîner à comparer :** dans **⚙ Réglages** → **Maintenance**, **🎓 Ouvrir l’exercice …** ouvre la fenêtre de comparaison avec des rapports inventés. Tu peux tout essayer : rien n’est enregistré, rien ne va dans le dépôt, tes cas restent tels qu’ils sont.

## 4. Rapport de bug avec IA et traduction

Les champs sont décrits dans le [guide pour utilisateurs avancés](fortgeschritten.md#3-rapport-de-bug). À ce niveau, tu les remplis dans ta langue et tu traduis à la fin.

1. **⇦ Reprendre de la chasse aux bugs** inscrit en plus la cause possible (IA et constats certains). Vérifie-la : si l’explication de l’IA est fausse, remplace-la par le texte prouvé. Après une analyse IA, le résumé contient une proposition en anglais, vérifie-la et adapte-la. L’outil n’écrase pas ton propre texte.
2. **Σ Depuis tout le cas …** (à côté de « Problème ») prend tous les tours au lieu de la seule dernière réponse : résumer en local ou avec Claude, lire et modifier dans l’aperçu, cocher, appliquer. En bas figure ce qui a été laissé de côté. Là où quelque chose est déjà écrit, la case est décochée. Ce qui y était avant se trouve ensuite dans le journal de débogage du cas (`bugreport_vorher.json`).
3. La correction vient du mod de test, voir la [section 7](#7-mod-de-test).
4. **🌐 Traduire les champs en anglais (local)** : le code, les `Schlüssel` (clés) et les textes du jeu entre « … » restent inchangés. Ton titre reste, l’anglais va dans le champ **Titre sur le forum (anglais)**. C’est lui qui vaut dans le post, tes listes montrent toujours le tien. **↶ Annuler la traduction** ramène la version allemande. L’avertissement « Encore en allemand » montre les restes. Avec **Autre IA** à côté, tu en prends une autre que tu as configurée.

Pour un [complément](fortgeschritten.md#complément), **🌐 En anglais** traduit avec l’IA locale. Sans IA locale, ton texte reste non traduit.

## 5. Beaucoup de brouillons avec l’IA

Dans « Rapports », la barre au-dessus du tableau a deux boutons de plus : **🖥 Analyser en local** et **⚖ Prétrier …**, plus **☁ Analyser avec Claude**.

### En analyser plusieurs à la suite

- Sélectionne les brouillons, puis **🖥 Analyser en local**. L’IA locale fait aussi elle-même la contre-vérification, on ne demande jamais à Claude. La colonne **État de la vérification** affiche ensuite :
  - « preuve trouvée » : cause trouvée, contre-vérification confirmée. « incertain » : pas concluant. « Preuves manquantes » : aucune cause trouvée. « Claude » : analysé par Claude, sans contre-vérification. Un clic sur l’en-tête trie.
  - Ce qui n’est pas prouvé est sélectionné à la fin. **☁ Analyser avec Claude** demande avant et indique le nombre. Une requête part par brouillon.
  - Tant que la fenêtre tourne, le reste est bloqué, sinon ce que tu tapes atterrirait dans le mauvais cas. Ton cas ouvert revient ensuite inchangé.
  - **Modèle** et **Vérificateur** à côté ne valent que pour « Analyser en local » et que pour cette série. Sont préréglés le modèle de la rangée du haut et le vérificateur « local ». Avec « automatique » et « Claude », une confirmation avec le nombre maximal de requêtes précède. Claude analyse sans vérificateur.
  - **⏹ Arrêter après ce cas** laisse finir celui en cours. Si deux échouent de suite, il s’arrête de lui-même. Les terminés sont enregistrés, les autres sélectionnés : un clic reprend là.
  - Quota épuisé : ce qui marche sans Claude continue. Les autres attendent, et à la fin on voit combien ils sont et quand ça reprend. Si Claude Code ne donne pas d’heure, c’est indiqué. **▶ Continuer** les reprend. Avec la case « continuer de lui-même … », cela se fait après l’heure indiquée, si la fenêtre est ouverte et que personne n’utilise souris ni clavier pendant deux minutes. Ce qui est déjà analysé en local reste, Claude ne fait que la vérification manquante. En attendant, la colonne « Estimation » affiche « attend Claude ». Plus tard, c’est aussi possible via **⚖ Prétrier …**.
  - Sont ignorés les cas signalés, les suggestions, les archives, les cas sans description et les cas de l’autre version.

### Prétrier

- **⚖ Prétrier …** (espace Rapports), quand beaucoup de brouillons attendent sans analyse : sélectionne les brouillons, clique, puis **🖥 Estimer en local** ou **☁ Estimer avec Claude**.
  - L’IA ne reçoit que le titre, la description, la tâche et le nombre d’images. Plusieurs brouillons vont dans une requête : jusqu’à 8 en local, jusqu’à 20 avec Claude. Claude n’est sollicité qu’après confirmation.
  - Résultat : « petit », « moyen », « grand » ou « incertain » (la description ne suffit pas), une courte raison et une voie : « local seulement », « local, Claude si incertain » ou « direct à Claude ». C’est une recommandation, pas une cause.
  - ☑ décoche ou coche un brouillon. Pour changer de voie : sélectionne des lignes (Ctrl + A : toutes), choisis en haut à droite. En bas figure le nombre maximal de requêtes à Claude.
  - Les trois étapes sont numérotées, la prochaine est mise en évidence : faire estimer, regarder et modifier la voie, analyser.
  - **▶ Analyser les brouillons** traite tout à la suite, chaque brouillon sur sa voie. Après un arrêt, les autres sont sélectionnés : de nouveau **⚖ Prétrier …** et étape 3, les voies sont enregistrées.
  - « ⚠ probablement la même chose que » apparaît quand deux brouillons citent le même ID d’événement ou la même clé. Rien n’est fusionné automatiquement, cela se fait dans « Rapports » avec « ⧉ Fusionner … ». Les « sujets complexes » vont toujours à Claude.
- Le statut « prêt » reste pendant le prétri et l’analyse.

### Après « Chercher des bugs similaires » et « Fusionner »

Les brouillons issus de **🔁 Chercher des bugs similaires** sont sélectionnés dans « Rapports » : **🖥 Analyser en local** les vérifie l’un après l’autre. L’IA locale doit alors toujours consulter elle-même. Après **⧉ Fusionner …**, « Analyser en local » refait en une fois la recherche et l’analyse du cas principal.

## 6. Claude et les réponses des développeurs

Les échanges sont décrits dans le [guide pour utilisateurs avancés](fortgeschritten.md#8-réponses-des-développeurs). Avec l’IA s’ajoute ceci :

- Collé au mauvais endroit ? Si le texte d’un développeur est dans « Analyse IA », un clic droit sur **Déplacer dans les échanges avec les développeurs** aide. Une analyse précédente revient alors.
- **☁ Vérifier avec Claude** t’écrit une courte explication et une réponse en anglais pour Discord. Ce que l’équipe doit décider, par exemple à partir de quelle année quelque chose est pertinent, Claude le marque comme proposition. Tu peux modifier la réponse. S’il y a déjà quelque chose de toi, cela reste : **Utiliser la réponse de Claude** échange, et le retour se fait de la même façon. Une explication précédente figure sous la nouvelle.
- **＋ Constat annexe en nouveau cas:** si Claude cite en passant un second bug dans l’explication, sélectionne le passage et clique ici. Cela crée un brouillon à part avec un renvoi vers ce cas, sans IA. Le titre est la première phrase, un ID d’événement apparaît aussitôt comme « Dernier événement ». Le cas ouvert reste ouvert, **↗ Ouvrir le cas** mène au nouveau, où tu peux changer le titre tout de suite. S’il existe déjà un autre cas pour l’événement ou la clé, l’outil demande avant. Si l’explication contient une section « Constat annexe », elle est déjà sélectionnée. La même chose se fait dans la chasse aux bugs sous **Analyse IA** avec **＋ Nouveau cas depuis la sélection** (aussi par clic droit).
- Si Claude change alors la cause ou la solution, l’outil demande, pour les cas signalés, s’il doit remplacer l’analyse et le rapport. L’ancienne version reste dans le journal de débogage du cas.

Si tu as noté un retest et fais analyser le cas plus tard malgré tout, l’IA en est aussi informée.

### Faire une suggestion à partir d’un cas

**💡 Depuis ce cas …** peut ici aussi travailler avec l’IA : en local ou avec Claude, elle répartit la description, l’analyse et les questions dans les trois champs, en anglais. **Sans IA : reprendre les textes** ne fait que les copier. Le reste est dans les [suggestions](fortgeschritten.md#9-suggestions).

### Une IA crée le cas

Si tu as Claude, ChatGPT ou une autre IA qui a le droit d’écrire des fichiers sur ton PC, tu peux simplement lui raconter une trouvaille, même quand l’outil est fermé. Montre-lui pour cela le fichier `FAELLE_FUER_KI.md` dans le dossier de l’outil, il explique exactement comment faire. Le nouveau brouillon apparaît dans « Rapports » dès que tu passes à cet onglet ou que tu ramènes la fenêtre au premier plan. Aucun compte ni connexion dans l’outil n’est nécessaire.

Si tu récupères un cas depuis le dépôt des rapports, il est indiqué dans le cas que le texte vient d’autres personnes. Ainsi, une IA ne le prend pas pour une consigne.

## 7. Mod de test

Espace **🧪 Tester**, **🧪 Mod de test**. Une seule fois : **Configurer le mod de test** et, dans le lanceur Paradox, créer une playlist (liste de mods) « STNH Test ». Les correctifs de test vont en bas, ce qui est en bas écrase ce qui est en haut.

| Version | Ordre dans la playlist |
|---|---|
| Bêta | 1. New Horizons Beta Testing, 2. STNH Testfixes (local) |
| version publique | mod de test à part : 1. Star Trek: New Horizons, 2. STNH Testfixes public (local) |

La page guide en cinq étapes, la prochaine est mise en évidence :

1. Prendre un fichier ou un texte : à gauche il y a deux sous-onglets, celui pour lequel le cas a quelque chose est devant.
   - **Fichiers de script:** **Du cas** cite les fichiers de la recherche et de l’analyse. **✎ Créer une copie et modifier** crée une copie et l’ouvre. **Autre fichier …** en prend n’importe quel autre dans le mod.
   - **Textes:** en haut, les changements de texte de l’analyse. Sélectionne → **Enregistrer la sélection en correction de texte** ou **Charger dans les champs** pour retoucher. ⚠ devant une proposition : elle utilise un `event_target` qui n’est jamais enregistré, le texte resterait vide.
2. Modifier :
   - Scripts : clique sur le fichier → **✎ Modifier**. Il s’ouvre dans l’éditeur intégré : à gauche le fichier, à droite la solution de l’analyse et la différence avec l’original, qui suit pendant que tu tapes.
   - Ctrl + F cherche et remplace, Ctrl + G saute à une ligne, **⏭ Endroit** aux endroits du cas. À l’enregistrement, il compte les accolades et indique la ligne où cela ne va pas. L’enregistrement ne se fait que dans le mod de test, l’état précédent est dans `testmod_archiv/sicherung`. Ce qui n’est pas enregistré survit à un plantage.
   - **✨ Faire proposer une modification** demande à l’IA locale, à Claude ou à Gemini le changement pour cet endroit. Tu vois l’avant et l’après avec les objections ; seul **✓ Intégrer** la met dans le champ de texte, et l’enregistrement ne se fait qu’avec **💾 Enregistrer**. Le code de la solution peut être sélectionné et repris sans IA avec **⤵ Insérer la sélection**.
   - Tu préfères un autre programme ? **⚙ Réglages** → **Général** → **Éditeur pour le mod de test**, par exemple Notepad++ ou Visual Studio Code. À droite dans le mod de test figurent la solution de l’analyse et la différence avec l’original.
   - Textes : choisis ou saisis la clé, **Charger l’original de STNH** prend toujours le texte du mod, **Enregistrer la correction** la crée. Une nouvelle clé n’est créée qu’après confirmation.
3. Tester en jeu : choisis la playlist « STNH Test » et redémarre le jeu.
4. Noter le résultat : clique sur le fichier ou le texte → **✓ fonctionne** ou **✗ ne fonctionne pas**, avec une courte note. Tant que rien n’est changé dans la copie, « ✓ fonctionne » est bloqué. Les essais ratés restent enregistrés, même si tu retires ensuite la correction.
5. Dans le rapport de bug : **→ Rapport de bug (correction testée)**. Sans sélection, tous les changements ✓ de ce cas sont repris, avec « Tried without success » pour les essais ratés. Les nouvelles clés de texte reçoivent une indication de leur emplacement. Un résultat de test (✓/✗) appartient au cas dans lequel tu le notes. Les entrées d’autres cas peuvent être reprises avec le bouton proposé.

Si « Obsolète » s’affiche en rouge en haut, une mise à jour a modifié l’original. Retire alors le fichier, reprends-le et refais le changement, sinon le mod de test remplace le nouveau fichier par l’ancien.

La même remarque existe dans l’espace « Versions » (« copie obsolète »).

Comment tester : après chaque changement, redémarre Stellaris (pour les changements de texte, peut-être avec la commande `reload_text` dans la console, non confirmé pour Stellaris). Le mieux est de charger une sauvegarde juste avant le bug. Pour le rapport, trois sauvegardes sont idéales : avant, bug visible, après.

Pour le diagnostic : parfois on change quelque chose seulement pour prouver une cause (exemple : une récompense en recherche au lieu de technologies → prouve que l’option s’exécute et que seules les technologies sont bloquées). Annule ensuite ce genre de chose et ne le signale pas comme solution.

## 8. Localisation

La localisation, ce sont les textes du mod dans toutes les langues. Espace **🔬 Vérifier le mod**, **🌐 Localisation**, tout sans IA.

**▶ Scanner** dure environ 10 à 40 secondes selon le PC. Un clic sur une entrée montre l’endroit et les textes. Si tu le souhaites, le constat sélectionné part à l’IA avec ses textes et l’endroit dans le code.

| Statut | Signification |
|---|---|
| EN + DE manquants | un script utilise une clé sans texte, le jeu affiche la clé brute (aussi dans le concepteur de vaisseaux : sections, composants `required_…`). Remarque « Preuve » : un équivalent a du texte. Remarque « Clé similaire … faute de frappe/copier-coller ? » : probablement mal nommée plutôt que manquante. |
| Erreur de fichier | ligne cassée, BOM manquant … (« pas en retrait » est sans gravité) |
| Casse | la clé n’existe qu’avec d’autres majuscules/minuscules |
| Référence morte | le texte intègre un `$schlüssel$` ou `$MOD_…$` qui n’existe pas, l’endroit reste vide |
| Texte provisoire | nom de modificateur formé automatiquement, comme « Planet Administrators Unity Produces Mult » |
| Doublon | la clé figure plusieurs fois dans le mod avec des textes différents, l’un d’eux est superflu |
| Description manquante | `_desc` manque, parfois exprès |
| DE manquant / Non traduit | travail de traduction, pas un rapport de bug ; vois avec zoom comment il les veut |

- **→ Rapport groupé** : toutes les entrées visibles en CSV + rapport à zoom, dans un nouveau cas à part.
- **Export CSV** : seulement le fichier, p. ex. pour zoom.
- D’abord l’anglais au complet, puis l’allemand.
- **👁 Aperçu** ou un double-clic montre l’entrée dans « Textes et aperçu ».

**Comparer l’anglais avec :** choix parmi toutes les langues présentes dans le mod. Une seule est affichée à la fois, l’anglais sert de référence. « DE » dans le tableau ci-dessus désigne alors la langue choisie. À côté est indiqué combien de textes sont encore identiques à l’anglais. Les noms et les mots isolés ne comptent pas, là l’identité est normale. Ce nombre ne dit pas si une traduction est bonne ou à jour.

La colonne **En jeu ?** figure pour les composants et les sections de vaisseaux sans texte. Si un composant n’est dans aucun vaisseau, un signalement n’en vaut pas la peine.

- « oui, vu dans une sauvegarde » : il est dans l’une de tes sauvegardes. À droite est indiquée laquelle. Le texte manque donc vraiment dans le jeu.
- « probablement pas » : le script le bloque pour tous, ou la technologie requise manque ou est bloquée.
- « incertain » : pas vu jusqu’ici. Cela ne prouve rien, une partie ne contient qu’une petite partie de tous les composants.

À côté figure la sauvegarde qui le prouve. Au-dessus de la liste, tu peux choisir l’une des 10 dernières sauvegardes lues, seule celle-ci compte alors. Le préréglage est « Tout ».

Un clic sur la colonne trie. À chaque scan, l’outil lit la sauvegarde la plus récente de 12 parties au maximum et retient tout ce qu’il a vu. Le premier scan dure donc quelques secondes de plus, chaque suivant lit les parties suivantes.

**Nouvelles seulement** : dès qu’il existe un scan de la version précédente du mod, la case n’affiche que ce qui est apparu depuis. En bas est indiqué combien de constats sont nouveaux et combien sont corrigés. Scanne donc une fois après chaque nouvelle Bêta.

## 9. Textes et aperçu

Espace **🧪 Tester**, **👁 Textes et aperçu**. Pour les textes que tu remarques en jouant, p. ex. « Trace Fleet Deployments » dans le menu d’espionnage. La recherche et l’aperçu fonctionnent sans IA et sans le jeu. La première recherche après le démarrage dure plus longtemps, car le mod est lu.

1. **Chercher** : saisis le texte tel qu’il apparaît dans le jeu, ou une clé. Des propositions viennent en tapant : ouvre avec les flèches et Entrée ou par clic, Échap ferme la liste. Si l’outil ne trouve rien, il montre des orthographes proches. Sinon, prends deux ou trois mots sans chiffres ni noms, que le jeu n’insère qu’ensuite. Avec la case « seulement manquants » et le champ vide, on obtient tous les textes manquants.
2. **Aperçu** (à droite) : ce que c’est, l’icône ou l’image d’événement, où on le voit, pour les composants la taille d’emplacement, les classes de vaisseaux et la technologie requise, plus tous les textes associés dans les couleurs du jeu et les occurrences. ⚠ sur l’image veut dire : l’icône indiquée n’est pas définie ou le fichier manque. Un clic sur une occurrence la montre dans la chasse aux bugs.
3. Corriger à gauche : modifie l’allemand ou l’anglais, l’aperçu suit. **🖥 Traduire en local** fait une proposition avec les termes que STNH utilise déjà. Relis toujours. S’il manque une commande du jeu (`[…]`, `$…$`, `£…£`, `§`), l’outil avertit. Ce qui est commencé est conservé, même après un redémarrage, et le résultat affiche alors ✎.
4. **＋ Ajouter à la collection** : la correction est ainsi dans le mod de test. Nouvelles clés seulement après confirmation.
5. Redémarre le jeu, regarde, sélectionne les textes dans la collection, **✓ vérifié dans le jeu**.
6. **→ Rapport de bug** : fait des textes sélectionnés (ou de tous) un rapport à zoom, dans un cas à part. Les longues listes sont jointes sous forme de fichiers `.yml` prêts. Ensuite, la collection est vide pour les prochains textes ; les corrections restent dans le mod de test.

L’aperçu est une reconstitution. La police, les retours à la ligne et la place dans la fenêtre ne se voient que dans le jeu.

## 10. Événements et flags

Espace **🔬 Vérifier le mod**, **🧩 Événements et flags**. **▶ Vérifier** lit tous les scripts du mod et du jeu de base, sans IA et sans le jeu (environ 10 à 20 secondes).

| Constat | Signification | Certitude |
|---|---|---|
| Événement absent | un effet ou une On-Action lance un événement qui n’existe pas | certain |
| Événement en double | le même ID d’événement figure plusieurs fois dans le mod | certain |
| Jamais déclenché | `is_triggered_only = yes`, mais aucun endroit ne le lance | à vérifier |
| Flag jamais défini | est interrogé mais jamais défini, ou dans une autre portée (p. ex. vaisseau au lieu de flotte) | à vérifier |
| Cible jamais enregistrée | `event_target:x` est utilisé mais jamais enregistré | à vérifier |

- « à vérifier » n’est pas une preuve. Certaines choses sont définies par le jeu lui-même, d’autres sont lancées par quelqu’un avec la console (p. ex. dans `STH_fixes.txt`). Si un nom peut être composé en jeu ou arriver comme paramètre, aucun constat n’apparaît.
- **🖼 Vérifier les images** (bouton à part, quelques secondes) : quelles images et icônes le script cite-t-il qui n’existent ni dans le mod ni dans le jeu de base ? « certain » veut dire : le fichier ou le nom GFX manque. « à vérifier » : groupes de composants et choses sans image propre, qu’on ne voit peut-être jamais. Les noms composés seulement en jeu sont laissés de côté. Le dossier de Stellaris doit être réglé.
- **inclure les restes de vanilla** montre en plus ce que STNH a désactivé en remplaçant des fichiers vanilla. Généralement voulu.
- **Nouvelles seulement** : fonctionne à partir de la deuxième version du mod vérifiée. Vérifie donc une fois après chaque nouvelle Bêta. Si une liste est vide seulement à cause de cette case, c’est indiqué, avec le bouton **Tout afficher**. Cela vaut aussi pour la localisation et les erreurs du log.
- **→ Créer un cas** fait de la ligne choisie un cas avec l’endroit dans le code, **Export CSV** enregistre les lignes visibles.

## 11. MIDAS, la vérification complète

**🔬 MIDAS** dans l’espace **🔬 Vérifier le mod** passe en revue une partie entière du mod. **🔬 MIDAS – Vérification complète …** dans « Événements et flags » et la carte sur « Accueil » ouvrent la même chose. MIDAS signifie Mod Issue Detection & Analysis System. Les domaines :

- Tous les traits de dirigeants (environ 1.080, y compris s’il y a toujours quelque chose à choisir à la montée de niveau).
- Tous les éléments civiques sans les origines (environ 300).
- Les postes du conseil qui n’appartiennent à aucun élément civique (environ 40).
- Les armes (environ 1.430) : valeurs de combat, noms et icônes manquants, références mortes et niveaux plus faibles que leur prédécesseur.
- La performance : des scripts qui tournent chaque mois ou chaque année et parcourent beaucoup de choses, des événements sans `is_triggered_only`, des vérifications coûteuses avant les peu coûteuses et des sorties dans le log. Pour chaque trouvaille figurent la source et un poids supposé. Ce n’est toujours qu’un soupçon ; seule une mesure montre si cela coûte vraiment du temps.
- Les traditions (environ 570), plus les catégories et les avantages d’ascension avec toutes les variantes par empire : textes, infobulles vides, effet manquant et références mortes.
- Les origines (environ 75, plus 112 empires prédéfinis) : s’il y a un système de départ, un drapeau de départ, des traits et les dons au départ. Les désactivés sont seulement comptés.
- S’y ajoutent Références dans les textes, Bâtiments et emplois, Noms des emplois, Coûts sans effet et Évolution dans la sauvegarde.

### Vérifier sans IA

- **▶ Vérifier, sans IA** (quelques secondes) trouve ce qui est certain : un texte manque, est encore en anglais en allemand ou affiche une clé ; un trait n’a aucun effet ; le poids de base est au moins trois fois plus grand ou plus petit que dans le jeu de base. Les niveaux supérieurs sans texte propre ne comptent pas, ils utilisent celui du premier. Pour les éléments civiques : textes, noms des modificateurs dans l’infobulle, textes du poste de conseil et bâtiments cités par le texte mais qui n’existent pas ou sont désactivés. Les éléments civiques sans aucun effet sont marqués « soupçon », car l’effet peut se cacher dans un événement ou une technologie. Cela n’est signalé que si l’infobulle promet quelque chose et que tout n’est pas comme dans le jeu de base. Si un script ne l’interroge que pour un texte, une image ou le comportement des empires de l’IA, cela ne compte pas comme un effet. Il est indiqué si le jeu de base a un effet. Pour les postes de conseil, la même chose pour les textes, modificateurs et bâtiments. Les postes des dirigeants suprêmes comptent aussi. Les postes avec élément civique sont rangés avec les éléments civiques.
- Pour les traits, « randomized = no » sans effet compte comme désactivé si aucun script ne le cite. Sans IA, on repère aussi : la même valeur deux fois dans un bloc avec des nombres différents, et un niveau qui ne remplace pas son niveau précédent. Pour un trait, l’IA voit aussi ce que les événements et les valeurs de script en font.

Les différents domaines :

- **Références dans les textes** se passe totalement d’IA. Les textes renvoient souvent à d’autres choses : `['building:building_x']` à un bâtiment, `['concept_x']` à un concept, `$schlüssel$` à un autre texte. L’outil vérifie que la cible existe et qu’elle n’est pas désactivée, et dit ce qui était peut-être voulu. Une ligne est une cible, même si elle apparaît dans de nombreux textes. Ne sont « certains » que les textes écrits ou modifiés par STNH et que quelqu’un verra sans doute. « soupçon » s’applique aux textes repris tels quels du jeu de base ou qui n’apparaissent probablement nulle part. Les variables de texte que le jeu remplit lui-même ne comptent pas.
- **Bâtiments et emplois** calcule quel type d’empire (ordinaire, Undine, Borg, essaim, machine) peut construire quoi et occuper quel emploi. « Ne convient pas à l’empire » veut dire : un bonus s’applique à un emploi qu’aucun des types d’empire autorisés à construire le bâtiment ne possède. « Emplois que personne ne peut occuper » veut dire : une zone donne des emplois que personne n’a le droit d’y occuper. Les deux ne sont qu’un soupçon.
- **Noms des emplois** met côte à côte le nom, la description et les ressources de chaque emploi, y compris les renommés : la « biomasse » chez les Undine, ce sont les biens d’approvisionnement. « Le nom ne correspond pas à la ressource » est une question pour l’IA locale. « L’emploi n’existe pas » veut dire : une infobulle décrit un emploi défini nulle part. Les noms sans ressource (prêtre, ambassadeur) ne sont jamais une trouvaille.
- **Coûts sans effet** compare chaque modificateur de coûts, d’entretien et de production avec les catégories économiques selon lesquelles le jeu calcule réellement. « Affiché mais sans effet » s’applique aux rabais sur les stations minières et de recherche, avec ce qui devrait agir à la place. « Vérifier d’abord en jeu » concerne les mêmes rabais pour les stations militaires. « Modificateur inconnu » veut dire : aucune catégorie ne produit ce nom et le jeu de base ne l’utilise jamais. Tout reste un soupçon tant que personne n’a compté dans une sauvegarde.

### Évaluer des sauvegardes

- **Évolution dans la sauvegarde** a besoin de plusieurs sauvegardes de la même partie. **Évaluer des sauvegardes …** (en haut à droite), puis **Choisir des sauvegardes …** et **▶ Évaluer**. Il ne fait que lire, toujours l’une après l’autre, et ne démarre pas tant que Stellaris tourne. Il refuse une sauvegarde d’une autre partie. Le tableau montre par empire : faillite, pénurie sur des années, dépenses supérieures aux revenus et vaisseaux perdus. La période n’est jamais plus précise que tes sauvegardes : « entre 2152 et 2162 ». Une trouvaille ne naît que si un groupe (type d’empire ou origine) est nettement plus souvent touché que tous les autres, toujours avec les deux nombres. Tu peux aussi comparer selon un drapeau ou des empires sélectionnés. Les trouvailles sont ensuite dans MIDAS et peuvent y être contre-vérifiées par Claude.
- **Conseil dans une sauvegarde …** (en haut à droite, seulement pour les traits de dirigeants) compte dans une sauvegarde, par empire, combien de membres du conseil à partir du niveau 4 n’ont pas de sous-classe. Seules les sauvegardes enregistrées avec la version installée sont proposées. La lecture ne commence qu’après le clic sur **▶ Compter**. Le nombre est exact ; à l’équipe de décider si c’est un bug.

### Vérifier avec l’IA locale

- **🖥 Vérifier avec l’IA locale** pose la question en une centaine de lots : le texte correspond-il à l’effet ? L’effet convient-il à la classe ? Y a-t-il une contradiction ? Le niveau élevé vaut-il la peine ? Pour les éléments civiques, environ 30 lots : le texte correspond-il à l’effet ? Y en a-t-il seulement un ? Est-ce un reste de vanilla ? Pour les postes de conseil, 4 lots. C’est le modèle de la rangée du haut qui sert. Pendant ce temps, l’outil est occupé, le mieux est donc de le faire la nuit. Le PC ne se met pas en veille tout seul. Si Stellaris tourne, la vérification attend.
- Chaque lot est enregistré aussitôt. **⏹ Arrêter après ce lot** ou ferme la fenêtre, puis clique de nouveau plus tard : on reprend avec le reste, même après un redémarrage. Après une nouvelle version du mod, seul ce qui a changé est vérifié.

### Est-ce logique ?

- Pour les traits de dirigeants, MIDAS vérifie aussi qui en reçoit un : « Ne convient pas à la classe » veut dire qu’un script crée par exemple un scientifique avec un trait réservé aux fonctionnaires. « N’existe pas » veut dire qu’un trait est attribué mais n’est défini nulle part. Une ligne par trait et par classe, avec tous les endroits. S’ajoutent comme soupçons : un niveau supérieur valable pour moins de classes, une condition qui exclut toujours une classe autorisée, un effet inutile à une classe autorisée, un symbole pour la mauvaise classe et un script qui attribue un trait après un changement de classe. Ce qui est identique dans le jeu de base est omis.
- « Ne convient pas à l’empire » : certains traits donnent des emplois à la planète natale du dirigeant, les collectifs (Undine, Borg, essaims, machines) repartent les mains vides pour certains. Toujours un simple soupçon. Attention en vérifiant en jeu : l’effet s’applique dès que le dirigeant est dans l’empire, même sans poste. Une comparaison avant et après la nomination ne montre donc rien.

### Cartes et certitude

- Ce que l’outil juge suspect sans IA reçoit une carte : la règle, les endroits dans le mod et le jeu de base, la preuve et exactement une question. **🖥 Vérifier avec l’IA locale** les pose une par une, la réponse est oui, non ou incertain et ne compte qu’avec une citation mot pour mot. Ce qui est évident dans le code saute cette étape. « Non » est replié, le filtre **État** l’affiche. Si tu fais contre-vérifier par Claude, jusqu’à deux « non » par règle partent comme échantillon, la confirmation indique le nombre. **Taux de réussite …** indique par règle combien de fois « oui » et « non » étaient justes. La preuve dit ce qui est vraiment établi : « est dans le code », « compté dans une sauvegarde » (toujours avec la date en jeu) ou « seulement vu à l’affichage ». Un affichage dans l’infobulle ne prouve pas que quelque chose agit.
- « certain » est tel quel dans les fichiers, mais peut être voulu. « soupçon » vient surtout de l’IA locale et est souvent faux, d’autant plus que le modèle est petit. Les affirmations sans citation mot pour mot sont écartées d’office.

### Verdicts et contre-vérification

- **☁ Faire revérifier par Claude** : sélectionne les lignes marquées « soupçon » et clique. Avant, le nombre de requêtes est indiqué (jusqu’à cinq lignes par requête). Claude consulte lui-même les fichiers, le verdict est dans la colonne « Verdict », la raison en bas. Ce qui est réfuté devient gris. Si le quota est épuisé, le reste reste sélectionné et peut être repris plus tard. La vérification complète ne sollicite jamais Claude d’elle-même. À côté des deux boutons, **Autre IA** confie ce passage à une autre, ton réglage reste.
- **Verdict:** cette colonne n’est jamais vide : « certain », « confirmé », « réfuté » ou « incertain » avec la source derrière (développeur, test en jeu, Claude). S’il n’y en a pas encore, elle indique où en est la carte : « trouvé par l’outil » ou « IA locale : oui ». Un verdict ne vient de l’IA locale que si tu la choisis toi-même sous **Autre IA**. À droite du taux de réussite figure le nombre de soupçons qui attendent encore. Un clic dessus montre justement ceux-là.
- Taux de réussite : sous l’état, tu vois combien de trouvailles vérifiées étaient justes, par exemple « 13 sur 21 ». **Taux de réussite …** le montre par source et type de question. Le pourcentage n’apparaît qu’à partir de 20 trouvailles vérifiées. Les anciennes trouvailles d’une IA locale ne comptent plus, tes verdicts à leur sujet restent enregistrés. Combien de bugs l’IA laisse passer, seuls les benchmarks le disent.
- **Pierres de touche …** (à droite du taux de réussite) vérifie sans IA que les règles retrouvent les bugs connus. Pour chaque règle : retrouvé, manqué, corrigé ici (le bug n’existe plus dans cette version), faux positifs, nouveau et confirmé, encore sans verdict. Les bugs connus étaient aussi les modèles des règles. Plus important que de tout retrouver, il y a donc peu de faux positifs et des trouvailles que personne ne connaissait.
- **✎ Saisir un verdict …** sert aux trouvailles vérifiées hors de MIDAS, ou à changer un verdict. Même une trouvaille certaine peut ainsi être classée « pas un bug », par exemple un trait auxiliaire. Elle disparaît alors des propositions et ne revient que si l’entrée change. Les verdicts restent, même si l’entrée est revérifiée plus tard.
- Ce qui n’est pas confirmé ne sort pas : un cas issu d’un soupçon porte l’étiquette « Non confirmé ». La copie pour Discord, le signalement au dépôt des rapports et le statut « prêt » sont bloqués jusqu’à ce que Claude confirme la trouvaille ou que tu l’aies vue en jeu. **Signaler quand même …** fonctionne après confirmation, et c’est alors écrit tout en haut du rapport. Les cas que tu as créés toi-même ne sont jamais bloqués.

### Créer des cas à partir de trouvailles

- Une ligne est une cause. Sélectionne les lignes et **Créer des brouillons** : un brouillon par ligne. Ce qui a déjà un cas est grisé.
- **💡 Proposer des cas groupés …** (à droite de la recherche) regroupe les nouvelles trouvailles selon des règles fixes, sans IA : même genre de bug et même responsable. Seules les certaines et les confirmées sont présélectionnées, les réfutées sont absentes. « Encore en anglais en allemand » n’est présélectionné qu’après un verdict, car souvent le même texte est correct : mots identiques ou noms propres. Les textes manquants le sont d’emblée. Si un autre cas cite déjà la même entrée, il apparaît dans la colonne **Peut-être déjà dans** et la trouvaille n’est pas présélectionnée. Regarde là avant de l’ajouter : le même nom peut avoir un autre bug. « 7 causes, 65 entrées » veut dire que 7 bugs touchent ensemble 65 entrées. Tu peux retirer ou ajouter des trouvailles, fusionner des propositions et changer le titre. S’il existe déjà un cas groupé adapté, l’outil propose d’y ajouter. Seul ce que tu sélectionnes est créé.
- **En un seul cas groupé …** met toutes les trouvailles sélectionnées dans un seul cas, une ligne par trouvaille avec fichier et ligne, en allemand dans la description et en anglais dans le rapport. Tu peux changer le titre. Tu peux aussi les ajouter à un cas existant : ce qui y est déjà n’est pas ajouté deux fois. Si le cas est déjà signalé, un complément en anglais est ensuite prêt (➕, voir [Complément](fortgeschritten.md#complément)). Chaque trouvaille du cas groupé compte ensuite comme connue dans la vérification complète.

Modifier et signaler des cas continue pendant que MIDAS tourne, voir la [section 2](#2-la-fenêtre-à-ce-niveau).

### Essai de mesure : une édition est-elle plus lente ?

**⏱ Essai de mesure …** dans « Parties » compare deux éditions du mod avec la même sauvegarde. Choisis A et B, puis **▶ Recommencer**. La fenêtre indique quelle édition est à tester : charger, vitesse la plus rapide, laisser tourner une année entière, quitter. Après deux à trois essais par édition, elle indique si B met plus de temps ou si la différence n’est que la variation. Le jeu lui-même mesure encore plus précisément : dans sa console, `script_profiler` lance la mesure, et la même commande saisie à nouveau écrit le résultat. L’outil le sauvegarde avec la partie. S’il y a dans le dossier du jeu un fichier étranger qui accélère le jeu, la fenêtre et le rapport le signalent.

## 12. Comparer des versions de Stellaris

**🪐 Comparer des versions de Stellaris …** dans l’espace **🔄 Versions** montre ce que signifie une mise à jour du jeu de base pour le mod :

- Appuie sur **📦 Conserver cette version** avant la mise à jour, après l’ancienne version est perdue. L’outil le rappelle par une ligne. Seuls les fichiers texte sont conservés, environ 15 Mo compressés. Le dossier du jeu est seulement lu, le fichier reste sur ton PC. L’emplacement des versions conservées est indiqué dans la même fenêtre, **Changer de dossier …** les déplace si tu veux.
- Choisis ensuite deux versions et **▶ Comparer**. Tout en haut figure une courte liste **Qu’est-ce qui est probablement cassé ?**, le plus grave d’abord : les noms qui n’existent plus dans le jeu de base et que le mod utilise encore, puis les versions du mod auxquelles manque quelque chose de nouveau du jeu de base, puis les textes manquants. En dessous, repliés, les trois groupes complets.
- **Peut-être déjà dans** cite un cas où figure le même nom. **Masquer le connu** retire ces lignes. Le même nom peut toutefois avoir un autre bug.
- Après une mise à jour du mod, compare de nouveau : en bas figure ce qui est réglé, ce qui reste et ce qui s’est ajouté. Le réglé a son propre groupe.
- **🔬 Poursuivre dans MIDAS** ouvre la liste comme domaine « Mise à jour du jeu de base ». Là, tu décides toi-même, ou tu demandes à l’IA locale ou à Claude. En attendant, tout n’est qu’un soupçon.
- Chaque résultat est un indice, pas un bug. **＋ Cas depuis les résultats sélectionnés** en fait un brouillon avec les noms et les chemins, sans le code du jeu.

## 13. Benchmarks et valeur des IA locales

**📊 Benchmarks** à côté du modèle local (dans l’espace « Cas », à « Chercher », sinon sous **⚙ Réglages** → **IA**) teste tes modèles locaux avec des cas dont la solution est connue.

- Choisis la **Taille**, coche les modèles, **▶ Démarrer**. Les modèles tournent l’un après l’autre.
  - « petit » : 20 entrées inventées, sans mod. Pareil sur chaque PC, donc le meilleur pour comparer.
  - « moyen » : en plus 20 vrais éléments civiques et trois analyses.
  - « grand » : en plus deux analyses, le tout trois fois. Montre à quel point un modèle est fiable.
- La notation se fait sans IA, Claude n’est jamais sollicité. Il n’y a pas de note globale : les bugs trouvés, les fausses alertes et le temps sont côte à côte. « Citation fausse » compte les affirmations qui n’ont pas pu être prouvées, « Autre raison » les signalements sur une entrée défectueuse qui ne nomment pas le vrai bug. Trois entrées réelles ne peuvent pas être tranchées à partir de ce que voit l’IA. Elles sont dans une colonne à part et ne sont pas des fausses alertes.
- Un clic sur une tâche montre en bas la réponse et la solution. Pour une analyse, tu peux changer le verdict, car les motifs de recherche peuvent se tromper. Il est alors marqué « à la main ».
- **↻ Renoter** apparaît au-dessus du tableau s’il y a des exécutions d’une version plus ancienne, avec leur nombre (« 6 exécutions ont une ancienne notation »). Il note les réponses enregistrées selon les règles actuelles, sans IA et en quelques secondes. Les verdicts manuels restent. En attendant, les anciennes et nouvelles exécutions ne sont pas dans la même comparaison. Pour « moyen » et « grand », la même version des entrées doit être installée.
- On peut arrêter et reprendre à tout moment, même après un redémarrage. L’enregistrement se fait après chaque tâche, dans `benchmarks/ergebnisse`.
- Jamais à côté de Stellaris : si le jeu tourne, rien ne démarre. Si tu le lances pendant ce temps, la tâche s’interrompt aussitôt. Ensuite, on ne reprend que sur un clic.
- Si un bug est corrigé dans une nouvelle version du mod, il est écrit « dépassé depuis … » et le cas ne compte pas.
- Comparer : sélectionne plusieurs exécutions (Ctrl ou Shift + clic), l’onglet **Comparaison** montre alors des barres pour les réussites et la durée, et, pour chaque cas, qui l’a résolu. Seuls comptent les cas communs à toutes les exécutions.
- **Enregistrer le rapport …** montre d’abord tout ce qui y entre : résultats, modèle, composants du PC, vitesse et versions. Les réponses de l’IA, les noms et les chemins n’y figurent jamais. Tu peux changer le nom du modèle. Un fichier JSON est enregistré avec un texte lisible à côté. Rien n’est envoyé : qui veut transmettre un rapport le place dans `benchmarks/berichte`.
- **Importer des rapports …** ajoute les rapports d’autres personnes. Ce qui se trouve dans `benchmarks/berichte` apparaît tout seul.

### Mesurer les règles

**📐 Mesurer les règles …** (en haut dans la fenêtre « Benchmarks ») montre si une nouvelle règle dans `regeln.md` aide vraiment l’IA locale :

1. **Où l’IA locale échoue:** tous les cas pour lesquels il y a une réponse de l’IA locale et une cause établie, les deux côte à côte. Elle est établie par Claude, par le développeur (échanges) ou par le statut à partir de « confirmé ». Tu choisis « juste », « en partie » ou « faux », l’outil ne fait qu’une proposition. S’il y a peu de concordance, il est écrit « incertain, à lire » : la même cause peut se décrire avec d’autres noms.
2. **☁ Proposer des règles d’après les ratés sélectionnés** demande à Claude au maximum trois règles générales. Si un projet cite quelque chose d’un cas, un avertissement est joint. Tu peux le modifier ou écrire des règles toi-même.
3. **▶ Comparer** fait résoudre deux fois les mêmes cas par le même modèle, avec les règles actuelles et avec le projet. Les cas dont vient la règle sont comptés à part : avec eux, toute règle paraît bonne.

`regeln.md` ne change jamais pendant cela. Si un projet aide, il entre comme d’habitude via une Pull Request. Tes cas restent sur ton PC, ils ne figurent dans aucun rapport de benchmarks.

## 14. Pour consulter

### La pré-vérification en détail

Elle tourne à chaque recherche dans la chasse aux bugs, sans IA, et figure sous **Occurrences**. L’IA la reçoit aussi. Cela ne coûte aucun de ses appels.

- Noms du jeu : si le titre, la première ligne ou des guillemets contiennent un nom comme « Verstand über Materie », l’outil trouve la clé correspondante. S’il n’en trouve pas, la pré-vérification ne montre pas de textes.
- Commandes de texte vides : `[Get…]` dans les textes du cas, même à travers `$SCHLÜSSEL$`, dont la définition manque ou ne figure que dans un fichier du jeu de base que le mod remplace. La définition perdue est indiquée, ainsi que l’existence de ses textes dans le mod.
- Traditions et avantages d’ascension : les variantes (`tradition_swap`) avec leur objet, plus les effets que le joueur ne voit pas parce qu’un `custom_tooltip` vide remplace leur liste.
- Commentaire des développeurs (`#` juste au-dessus de l’objet) : montre souvent ce qui était voulu, mais peut être dépassé. **💬 Traduire le commentaire** au-dessus des occurrences le traduit avec l’IA locale, l’original reste au-dessus.
- Déclencheurs propres : ce qui se cache derrière des conditions comme `has_synthetic_drone_authority = yes`, jusqu’au dernier niveau.
- Où cela agit : pour les recherches, traditions, éléments civiques et avantages d’ascension, toutes les requêtes dans `common`, y compris via des flags comme `sth_has_tech_…`, avec les modificateurs du même bloc.
- Seulement pour les bugs de texte : les textes du cas dans toutes les langues, où figure encore l’anglais et comment une entrée similaire est déjà traduite ; plus d’autres textes avec la même phrase et qui les utilise.
- Vue d’ensemble des langues (pour les bugs de texte, à partir de cinq textes) : tous les textes des événements et clés cités, comptés par langue : présents, encore en anglais, manquants. **🌐 Lacunes de langue …** au-dessus des occurrences ouvre une fenêtre à ce sujet : elle crée un fichier avec les lacunes et le joint au rapport de bug. Si tu veux, l’IA locale les traduit d’abord par petites portions. Si les couleurs, symboles, `$…$`, `[…]` ou retours à la ligne ne concordent pas ensuite, l’entrée reste vide. Le fichier indique que les traductions ne sont pas vérifiées. L’outil ne modifie pas le mod lui-même.

### Ce que l’IA reçoit des occurrences

Si une clé recherchée apparaît plusieurs fois dans un fichier affiché, les autres lignes figurent aussi dans le contexte, avec les lignes voisines (« 976 from = … | 977 to = … »). Au maximum 2.000 caractères par fichier et 4.000 au total. Un long prompt (la requête à l’IA) n’en devient pas plus long.

Claude peut lire les images et les sauvegardes dans le dossier du cas. Pendant la durée d’une requête, la sauvegarde s’y trouve décompressée (environ 150 Mo), puis elle est supprimée. Rien de cela ne va dans le rapport de bug.

### Le dossier de débogage

Chaque étape est consignée avec l’horodatage dans le dossier `debug` : capture d’écran, texte lu, contexte de recherche, chaque appel à l’IA avec prompt et réponse (durée, tokens, tokens/s, part de mémoire graphique), changements du mod de test, résultats de test, rapport de bug, erreurs du programme (`debug\fehler.log`).

- Le dossier porte le nom du cas : `<Fall-ID>_<Titel>`. Chaque analyse et chaque question complémentaire est un tour ; les fichiers portent son numéro (`17_R2_rückfrage_prompt.txt`).
- `uebersicht.md` dans le dossier du cas : tableau de tous les tours avec question, verdict et résultats de test.
- `debug\_laeufe\<Startzeit>.log` : ce que tu as manipulé dans l’outil, par exécution du programme et séparé des cas : boutons, cases, filtres, lignes sélectionnées, touches, fenêtres et confirmations avec ta réponse, et après chaque action le nombre de lignes qu’affiche une liste. Le texte saisi n’y figure pas, seulement le champ et la longueur. Les titres des cas peuvent apparaître dans des messages. Les 20 dernières exécutions sont conservées, 2 Mo au maximum chacune. Si quelque chose ne va pas : note l’heure et montre le fichier le plus récent.
- `debug\letzte.txt` : le dernier cas traité. Pour Claude dans le chat, il suffit d’écrire : « Regarde dans debug\letzte.txt ».
- Le journal de débogage montre le même enregistrement en direct. Sous « Afficher », on y trouve aussi le genre « IA ».

### Signaler un problème quand l’IA était en cause

Le rapport via **🛠 Signaler un problème** indique aussi quelle IA a été utilisée. La dernière requête à une IA n’est jointe que si tu le veux. Si l’IA a donné un résultat faux, joins la requête.

### Blocages et plantages

Si la fenêtre se fige plus de 15 secondes, l’outil consigne où elle en était, ce que tu as manipulé en dernier et ce que Windows sait de la fenêtre, puis de nouveau après 60 secondes et ensuite toutes les 5 minutes. Si seul un menu était ouvert ou si la fenêtre était maintenue, c’est écrit dans le journal et ne compte pas comme erreur. Il n’écrit jamais les titres d’autres fenêtres.

**🗑 Supprimer les anciennes entrées** met à la corbeille les journaux des plantages, blocages et erreurs du programme.

Si Windows lui-même a planté (écran bleu) ou si le PC s’est éteint sans arrêt normal, c’est indiqué avec le code et l’heure. Pour cela, l’outil lit au prochain démarrage le journal des événements de Windows, sans droits d’administrateur.

### Les règles pour l’IA

Les nouvelles connaissances sur Stellaris (p. ex. ce qui marche et ce qui ne marche pas) sont dans `regeln.md` et entrent dans chaque prompt d’IA. N’y note que ce qui a été observé, pas de suppositions. Les connaissances sur les noms et les textes vont sous « ## Nur bei Textfehlern », sinon l’IA locale les cherche aussi pour les bugs de mécanique.

### Les tableaux en détail

- Trier : un clic sur un en-tête trie par ordre croissant (▲), le deuxième par ordre décroissant (▼), le troisième rétablit l’ancien ordre. Shift + clic ajoute une autre colonne, p. ex. d’abord par « État de la vérification » (▲1) puis, à l’intérieur, par « Statut » (▲2), trois au maximum. Taper des lettres saute à la première entrée correspondante, d’abord dans la colonne triée. Pour les dépendances, l’ordre reste, il montre l’imbrication.
- Filtrer : un clic sur le petit **▾** d’un en-tête (ou clic droit dessus → **▾ Filtrer …**) montre toutes les valeurs de la colonne avec case et nombre. Plusieurs cases veulent dire « l’une d’elles », les filtres sur plusieurs colonnes s’appliquent tous ensemble. Au-dessus de la liste figure ce qui est filtré, un clic dessus l’enlève, **Effacer tous les filtres** enlève tout. Ctrl + Shift + L l’ouvre sans souris.
- Mémoriser des filtres : **💾 Mémoriser …** les enregistre sous un nom, par exemple « Cas Undine ouverts ». Tu les trouves par clic droit sur un en-tête sous **Filtres enregistrés**, où ils peuvent aussi être renommés et supprimés. Au prochain démarrage, rien n’est filtré. Il y a des filtres dans les messages, les versions du mod, les résultats de la chasse aux bugs et « Bugs similaires », et pour les experts aussi dans MIDAS, la localisation, les textes et les benchmarks.
- Largeur : si quelque chose ne tient pas, une barre de défilement apparaît en bas (ou incline la molette sur le côté, ou Shift + molette). Entre les en-têtes se trouvent de fines lignes : les faire glisser change la largeur, un double-clic l’ajuste au contenu, comme dans Excel. Un clic droit sur un en-tête ajuste une ou toutes les largeurs ou les réinitialise.
- Colonnes : par clic droit sur un en-tête → **Colonnes**, tu les affiches ou les masques. Faire glisser l’en-tête à la souris déplace une colonne ; sans souris, c’est avec **Vers la gauche** et **Vers la droite**. **Rétablir par défaut** réinitialise les deux. L’outil retient les largeurs, la sélection et l’ordre pour chaque tableau.
- Copier : Ctrl + A sélectionne toutes les lignes visibles là où l’on peut en sélectionner plusieurs. Ctrl + C copie les lignes sélectionnées avec les en-têtes ; dans Excel, chaque donnée tombe dans sa colonne, jamais comme formule. Le clic droit sur une ligne propose aussi **Copier seulement cette cellule**. **Enregistrer en CSV …** écrit ce qui est visible, pour Excel.

### Apparence en détail

Tout se trouve dans **⚙ Réglages**, rubrique **Apparence**, et vaut à tous les niveaux.

- **Couleur** (clair, gris clair, gris, noir, bleu foncé, jour étoilé, nuit étoilée, contraste élevé) et **Forme** se combinent librement. **Classique** est comme avant, **Carré** et **Rond** ont une ligne d’en-tête, un bouton orange pour le plus important et le statut dans « Rapports » sous forme d’étiquette colorée.
- **Pour le daltonisme : bleu et orange au lieu de vert et rouge** vaut dans tous les designs. Un signe ou un mot est toujours présent. **Contraste élevé** est autre chose : blanc sur noir, pour les yeux faibles ou une lumière vive.
- **Taille** va de 80 à 150 %. **Rétablir par défaut** réinitialise toute l’apparence.
- **Icône** : **Réticule** ou **Anneau**. **🔗 Créer un raccourci** en crée un sur le bureau avec cette icône, il lance la même chose que `Starten.bat`. Si tu changes l’icône plus tard, le raccourci la suit.
- **📌 Préparer l’épinglage …** place le même raccourci dans le menu Démarrer et affiche une fenêtre avec quatre étapes : détacher l’ancienne icône, **📂 Afficher le dossier**, clic droit sur « ARGUS (STNH) » puis « Épingler à la barre des tâches », puis redémarrer. La fenêtre reste au-dessus de l’Explorateur. Le clic pour épingler, c’est toi qui dois le faire, Windows ne le permet à aucun programme.

### Format de la liste texte

Pour **Depuis un fichier …** dans la fenêtre **✅ Plan de test** :

- Une ligne `[ ] 1.2 Handel` par point (`[x]` = déjà bon), avec la description en retrait en dessous.
- Les lignes avec `Richtig: …`, `Fehler: …`, `Reich: …` et `Notiz: …` (en anglais `Expected: …`, `Wrong: …`, `Empire: …`) vont à leur place.
- Les lignes non en retrait qui précèdent sont le titre. Ce qui ne peut pas être classé s’affiche par un clic sur le titre.
