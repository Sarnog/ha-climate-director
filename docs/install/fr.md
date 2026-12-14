# Climate Director — Guide d'installation (Français)

[![Offrez-moi un café sur Ko-fi](https://img.shields.io/badge/Ko--fi-Offrez--moi%20un%20café-FF5E5B?style=for-the-badge&logo=kofi&logoColor=white)](https://ko-fi.com/sarnog)
[![Sponsoriser via GitHub](https://img.shields.io/github/sponsors/sarnog?style=for-the-badge&logo=github&label=Sponsors&color=EA4AAA)](https://github.com/sponsors/sarnog)

Ce guide explique pas à pas comment installer et configurer Climate Director.
Suivez simplement les étapes de haut en bas ; chaque étape s'appuie sur la
précédente.

## Sommaire

- [Qu'est-ce que Climate Director](#quest-ce-que-climate-director)
- [Ce dont vous avez besoin](#ce-dont-vous-avez-besoin)
- [Étape 1 — Installation](#étape-1--installation)
- [Étape 2 — Ajouter l'intégration](#étape-2--ajouter-lintégration)
- [Le menu principal](#le-menu-principal)
- [Étape 3 — Réglages généraux](#étape-3--réglages-généraux)
- [Étape 4 — Zones](#étape-4--zones)
- [Étape 5 — Sources](#étape-5--sources)
- [Étape 6 — Circuits de climatisation](#étape-6--circuits-de-climatisation)
- [Étape 7 — Sources de chaleur partagées](#étape-7--sources-de-chaleur-partagées)
- [Étape 8 — Groupes exclusifs](#étape-8--groupes-exclusifs)
- [Étape 9 — Plages de silence](#étape-9--plages-de-silence)
- [Étape 10 — Occupants](#étape-10--occupants)
- [Étape 11 — Portes et fenêtres](#étape-11--portes-et-fenêtres)
- [Étape 12 — Enregistrer et fermer](#étape-12--enregistrer-et-fermer)
- [Ce que vous obtenez dans Home Assistant](#ce-que-vous-obtenez-dans-home-assistant)
- [Les interrupteurs et boutons](#les-interrupteurs-et-boutons)
- [Actions](#actions)
- [Régler la température souhaitée](#régler-la-température-souhaitée)
- [Préparation et pré-refroidissement](#préparation-et-pré-refroidissement)
- [Une dérogation avec une durée](#une-dérogation-avec-une-durée)
- [Suivre une dérogation à durée sur le tableau de bord](#suivre-une-dérogation-à-durée-sur-le-tableau-de-bord)
- [Prendre la main](#prendre-la-main)
- [Évaluer une période en mode ombre](#évaluer-une-période-en-mode-ombre)
- [Blueprints et notifications](#blueprints-et-notifications)
- [Résoudre les problèmes](#résoudre-les-problèmes)
- [Limites connues](#limites-connues)
- [Cas d'utilisation](#cas-dutilisation)
- [Glossaire de l'interface](#glossaire-de-linterface)
- [Langues](#langues)
## Qu'est-ce que Climate Director

Climate Director est une intégration Home Assistant qui pilote des appareils de
climatisation existants. Elle ne possède aucun matériel : elle dirige les
entités `climate` que vous avez déjà — une chaudière à gaz, une pompe à
chaleur, des climatiseurs. À chaque instant, elle calcule un état final
cohérent pour toute la maison et le traduit en appels de service.

**Le mode ombre est activé par défaut.** L'intégration calcule alors chaque
décision et montre ce qu'elle aurait fait, mais ne pilote rien. Vous pouvez
ainsi la laisser tourner pendant des semaines à côté de vos automatisations
existantes et ne basculer qu'une fois votre confiance établie.

Trois concepts forment la base :

| Concept | Signification |
|---|---|
| **Zone** | Une pièce. Décrit *ce que vous voulez* : température cible, quand le chauffage ou le refroidissement peut démarrer, et en quelle saison. |
| **Source** | Un appareil capable de desservir une zone, avec une fonction (chauffer, refroidir ou les deux), un ordre de préférence et une plage de température extérieure. |
| **Circuit de climatisation** | Une unité extérieure et les unités intérieures qui y sont raccordées. Décrit *ce qui est techniquement possible en même temps*. |

La règle d'or pour une unité extérieure partagée : toutes les unités
intérieures d'un circuit portent la même fonction — chauffer, refroidir, arrêt
ou simple ventilation. Deux unités intérieures sur une même unité extérieure ne
peuvent donc pas avoir l'une qui chauffe pendant que l'autre refroidit.
Climate Director sait quelles unités vont ensemble et résout ce conflit pour vous.

## Ce dont vous avez besoin

| Entité | Requis | Pour quoi |
|---|---|---|
| Une `climate.*` par zone | **oui** | sans appareil, il n'y a rien à piloter |
| Un capteur de température par zone | **oui** | sans mesure, l'intégration ne peut pas distinguer trop froid de trop chaud ; une `climate.*` avec `current_temperature` convient |
| `sensor.*` ou `weather.*` température extérieure | non | seulement pour borner par température extérieure — gaz sous 3 °C, pompe à chaleur au-dessus, par exemple |
| `weather.*` ou `sensor.*` précipitations | non | seulement si les précipitations peuvent lever la limite « ouvrir une fenêtre » |
| `person.*` ou `device_tracker.*` par occupant | oui, dès que vous configurez des occupants | sinon cet occupant ne peut jamais être présent |
| Un capteur de sommeil par occupant | non | sans lui, personne ne compte jamais comme endormi |
| `binary_sensor.*` présence par zone | seulement si une zone fonctionne sur *la pièce elle-même* | c'est alors la seule barrière de la zone |
| `binary_sensor.*`, `cover.*` ou `sensor.*` porte, fenêtre ou velux | non | suspend les zones liées tant qu'il est ouvert |
| `calendar.*` | non | active le programme vacances tout seul ; ne fonctionne qu'avec un mot-clé |
| Une entité de saison | non | seulement si vous ne voulez pas déduire la saison du mois |

Vous n'avez aucun helper à créer. L'intégration fabrique elle-même tous ses
interrupteurs et réglages.

**Unité :** l'intégration suit le système d'unités de Home Assistant. Vous
n'avez rien à convertir : les mesures et les consignes s'affichent dans l'unité
que vous avez configurée dans Home Assistant.

Une entité qui annonce sa propre unité est lue dans cette unité — un capteur via
`unit_of_measurement`, une source météo via `temperature_unit`. C'est exactement
ce qu'il faut pour un capteur sans `device_class: temperature` : celui-là, Home
Assistant ne le convertit pas lui-même.

## Étape 1 — Installation

**Version minimale :** Home Assistant **2025.3** ou plus récent. L'intégration
ajoute ses entités via `AddConfigEntryEntitiesCallback`, une API disponible
depuis 2025.3.

**Via le Marketplace** (Home Assistant 2026.11 ou plus récent, recommandé) :

1. Allez dans **Paramètres → Marketplace**.
2. Choisissez **Add from link** en haut à droite.
3. Saisissez `Sarnog/ha-climate-director` et choisissez **Add**. La première
   fois, le Marketplace demande de connecter GitHub ; c'est nécessaire pour les
   dépôts personnalisés. S'il demande le type, choisissez **Integration**.
4. Ouvrez le dépôt, installez **Climate Director**, puis redémarrez Home Assistant.

**Via HACS** (Home Assistant antérieur à 2026.11) :

1. Ouvrez HACS.
2. Allez sur les trois points en haut à droite et choisissez **Dépôts
   personnalisés**.
3. Ajoutez cette URL, avec la catégorie **Intégration** :

   ```
   https://github.com/Sarnog/ha-climate-director
   ```

4. Cherchez **Climate Director** dans HACS, installez, puis redémarrez Home
   Assistant.

**Manuellement :**

1. Téléchargez ou clonez ce dépôt.
2. Copiez le dossier `custom_components/climate_director` dans le dossier
   `custom_components` de votre configuration Home Assistant.
3. Redémarrez Home Assistant.

## Étape 2 — Ajouter l'intégration

1. Allez dans **Réglages → Appareils et services → Ajouter une intégration**.
2. Cherchez **Climate Director** et choisissez-le.
3. Donnez un **nom** à l'installation. Ce nom devient le titre et précède le
   nom de chaque entité créée par l'intégration.
4. Laissez le **Mode ombre** activé. Vous observez ainsi d'abord avant que
   quoi que ce soit soit réellement piloté.
5. Enregistrez. L'installation apparaît dans l'onglet **Intégrations**.

Tout le reste se construit sous **Configurer** sur cette intégration.

## Le menu principal

Sous **Configurer** se trouve le menu principal, dans cet ordre :

| Menu | Pour quoi |
|---|---|
| **Réglages généraux** | température extérieure, saison, barrières, plages, calendriers, mode ombre |
| **Zones et sources** | par pièce : température, points de démarrage et d'arrêt, et les appareils associés |
| **Circuits de climatisation** | quelles unités intérieures partagent une unité extérieure |
| **Sources de chaleur partagées** | une chaudière ou pompe à chaleur desservant plusieurs pièces |
| **Groupes exclusifs** | des appareils qui ne doivent jamais tourner ensemble |
| **Plages de silence** | heures où le directeur ne démarre rien de lui-même |
| **Occupants** | qui est présent, qui dort, et le planning de chacun |
| **Portes et fenêtres** | quelles ouvertures mettent quelles zones en pause |
| **✅ Enregistrer et fermer** | rien n'est réellement enregistré avant cet endroit |

Deux choses rendent le menu agréable :

- Chaque écran se termine par **Quand vous avez terminé ici**, avec le choix
  *Conserver ces modifications et revenir* ou *Abandonner et revenir*.
- Chaque liste comporte une ligne **← Retour au menu principal**.

Rien ne vous piège donc. Revenir en arrière fonctionne toujours, même avec un
écran à moitié rempli — ce que vous avez tapé est alors perdu. Et **rien**
n'est enregistré tant que vous n'avez pas choisi **Enregistrer et fermer** dans
le menu principal.

## Étape 3 — Réglages généraux

| Réglage | Ce qu'il fait |
|---|---|
| **Capteur de température extérieure** | alimente chaque limite extérieure. Sans capteur, toute limite compte comme non atteinte et l'installation reste immobile |
| **Bande morte de température extérieure** | de combien de degrés une tâche en marche peut dépasser sa limite extérieure avant de basculer ; 0,5 par défaut, zéro la désactive |
| **Système de chauffage** | *Central* ou *Par zone*, voir ci-dessous |
| **Origine de la saison** | d'où vient la saison : le mois, une entité, ou fixée été/hiver |
| **Entité de saison** | seulement si la source est réglée sur *entité* ; l’entité intégrée `season.*` est aussi sélectionnable. Si la source est sur *entité* sans entité choisie, l’écran refuse d’enregistrer : la saison reste alors inconnue et chaque tâche avec une restriction de saison ne fait rien |
| **Hémisphère** | quels mois comptent comme été lorsque la saison vient du mois : nord avril–septembre, sud octobre–mars |
| **Une personne présente doit être éveillée** | activé = la maison attend quelqu'un à la maison *et* réveillé ; désactivé = le sommeil ne compte pas |
| **Le planning d'un occupant doit être ouvert** | activé = la maison attend la première plage de planning ; désactivé = la présence seule décide |
| **Agendas de vacances** | quels calendriers peuvent annoncer des vacances ; plusieurs autorisés |
| **Mot qui signale des vacances** | le mot-clé que doit porter un événement ; vide = calendriers ignorés |
| **Durée maximale de la préparation (minutes)** | le plafond d'une seule demande ; par défaut 120 minutes |
| **Mode invités à partir de** | début de la plage où le mode invités s'applique ; vide = toute la journée |
| **Mode invités jusqu'à** | fin de cette plage ; les deux vides = toute la journée |
| **Jours du mode invités** | les jours de la semaine où cette plage s'applique ; vide = tous les jours |
| **Zone considérée bloquée après (minutes)** | après combien de minutes d'attente une zone compte comme bloquée ; 0 éteint le capteur |
| **Source de précipitations** | une entité `weather.*` ou `sensor.*` qui dit s'il y a des précipitations ; vide = la règle de précipitations ne participe pas |
| **États comptant comme précipitations** | quels états de cette entité signifient des précipitations ; pluie, neige et grêle par défaut |
| **Combien de temps les précipitations continuent de compter (minutes)** | délai de grâce après l'arrêt des précipitations ; 15 minutes par défaut |
| **Mode ombre** | activé = tout calculer, ne rien piloter |

### Énergie et coûts

Comparez ce que coûte un kWh de chaleur issu du gaz et des climatiseurs. Donnez à l'électricité et au gaz chacun un
prix fixe ou un capteur, et renseignez la courbe de COP pour activer la comparaison. Avec Basculer selon le coût, la
source la moins chère choisit vraiment quel appareil chauffe ; sans cela, le capteur *Source de chauffage la moins
chère* ne fait qu'observer.

| Réglage | Ce qu'il fait |
|---|---|
| **Entité du prix de l'électricité** | le prix actuel d'un kWh d'électricité, par exemple d'un contrat dynamique ; l'emporte sur le prix fixe tant que le capteur donne un nombre |
| **Prix fixe de l'électricité (par kWh)** | prix fixe par kWh d'électricité ; compte sans capteur ou quand le capteur ne donne rien ; 0 = non réglé |
| **Entité du prix de rachat** | le prix que vous recevez pour un kWh réinjecté ; compte comme prix de l'électricité en cas de surplus solaire ; avec le prix fixe de rachat vide aussi = toujours le prix de l'électricité |
| **Prix fixe de rachat (par kWh)** | rémunération fixe par kWh réinjecté ; compte sans capteur ou quand le capteur ne donne rien ; 0 = non réglé |
| **Capteur du surplus solaire** | surplus solaire en kW (positif = surplus) ; vide = jamais de surplus |
| **Entité du prix du gaz** | le prix actuel d'un m³ de gaz, par exemple d'un contrat dynamique ; l'emporte sur le prix fixe du gaz tant que le capteur donne un nombre |
| **Prix fixe du gaz (par m³)** | prix fixe par m³ de gaz, tout compris ; compte sans capteur ou quand le capteur ne donne rien ; sans les deux, le capteur n'est pas créé |
| **Pouvoir calorifique du gaz (kWh par m³)** | chaleur par m³ de gaz ; 9,77 par défaut |
| **Rendement de la chaudière (0 à 1,2)** | part de cette chaleur qui atteint les radiateurs ; 0,9 par défaut |
| **Courbe de COP des climatiseurs** | des points `température extérieure:COP` séparés par des virgules, par exemple `-5:2.8, 7:3.8, 15:4.5` ; vide = le capteur n'est pas créé |
| **Basculer selon le coût** | activé = la source la moins chère choisit si le gaz ou le climatiseur chauffe, dans chaque zone qui a une source au gaz et une électrique ; désactivé = simple observation |
| **Verrou de saison** | activé = en été, le directeur choisit toujours le climatiseur pour chauffer, le gaz reste en secours ; désactivé = coût et limite de froid décident toute l'année |
| **Limite de froid** | sous cette température extérieure, le gaz chauffe toujours ; vide = aucune limite de froid ; 2 °C par défaut |
| **Marge avant de basculer (%)** | de combien de pourcents l'autre source doit être moins chère avant de basculer ; 10 par défaut |

### Les précipitations mettent la limite extérieure de côté

La limite extérieure par zone est une règle d'économie avec un postulat : s'il
fait meilleur dehors que dedans, vous avez intérêt à ouvrir une fenêtre plutôt
que d'allumer le climatiseur. Quand il y a des précipitations, cette fenêtre
reste fermée, donc rien ne se passe, alors que la pièce reste trop chaude ou
trop froide.

Configurez donc une **source de précipitations**. Tant qu'elle signale des
précipitations, Climate Director ignore la **limite extérieure par zone** —
exactement
comme le fait une demande de préparation. La bande morte, la saison et la
limite extérieure **par source** continuent de s'appliquer ; ce sont elles qui
choisissent l'appareil. Le délai de grâce fait qu'une averse de cinq minutes ne
fait pas osciller la régulation. Sans source, la règle de précipitations ne
participe pas.

Une pièce sans fenêtres n'y gagne rien. Là, activez dans la zone **Les
précipitations ne lèvent pas la règle « ouvrir une fenêtre »**, et la limite
extérieure continue de s'appliquer même lorsqu'il y a des précipitations.

### Système de chauffage : centralisé ou par zone

| Choix | Ce qu'il signifie | Comment le remplir |
|---|---|---|
| **Central** | Une source de chaleur pour toute la maison. Allumer pour une pièce réchauffe le reste avec. Pensez à un seul thermostat intelligent, avec ou sans robinets de radiateur. | Mettez le **même** thermostat comme source sous chaque zone |
| **Par zone** | Chaque partie de la maison peut recevoir sa chaleur séparément, via une vanne de zone ou une source propre. | Donnez à chaque zone sa **propre** vanne ou son appareil comme source ; s'il y a une chaudière partagée, ajoutez-la comme source de chaleur partagée |

Des robinets de radiateur intelligents seuls ne sont pas un zonage : la maison
a encore un circuit et une source de chaleur qui s'allume ou s'éteint pour tout
le monde en même temps. Choisissez alors **Central**. Une chaudière avec
trois vannes de zone est en revanche **Par zone**.

Ce réglage ne change rien à qui peut tourner. Il consigne ce qu'est votre
installation, pour que le contrôle de configuration puisse vous avertir si
votre montage ne correspond pas.

## Étape 4 — Zones

Une zone est une pièce. Par zone, vous réglez :

| Réglage | Ce qu'il fait |
|---|---|
| **Nom** | le libellé qui apparaît partout |
| **Capteur de température intérieure** | ce sur quoi la bande morte calcule ; une `climate.*` qui mesure elle-même convient |
| **Priorité sur une unité extérieure partagée** | avec quelle force cette zone revendique une unité extérieure partagée ; **le plus petit gagne**. Sur un circuit, aucun numéro ne peut apparaître deux fois |
| **Ce qui décide si cette zone fonctionne** | *le foyer* (planning, sommeil, quelqu'un à la maison) ou *la pièce elle-même* (seul le capteur de présence) |
| **Capteur de présence de cette zone** | le capteur qui signale que la pièce est occupée |
| **État signifiant occupée** | l'état que ce capteur renvoie comme occupé |
| **Continuer à compter comme occupée pendant (secondes)** | le délai qui absorbe les détecteurs qui clignotent |
| **Les précipitations ne lèvent pas la règle « ouvrir une fenêtre »** | activé pour une pièce où aucune fenêtre ne s'ouvre ; là, la limite extérieure continue de s'appliquer même lorsqu'il y a des précipitations |
| **Suit la régulation au coût** | désactivé = cette zone ne fait rien du coût et les plages extérieures de ses sources décident ; activé par défaut |
| **Limite de froid propre** | sous cette température extérieure, le gaz chauffe toujours dans cette zone ; vide = la limite de froid des réglages d'énergie |
| **Cette zone peut chauffer** | désactivé = cette pièce n'est jamais chauffée |
| **Température cible en chauffage** | la consigne donnée à l'appareil quand le chauffage tourne — pas le point de démarrage |
| **Commencer à chauffer à** | le chauffage commence à cette température intérieure ou en dessous |
| **Bande morte de chauffage** | à quelle distance au-dessus du point de démarrage le chauffage s'arrête |
| **Chauffer uniquement sous cette température extérieure** | au-dessus, le chauffage reste éteint ; vide = aucune limite |
| **Cette zone peut refroidir** | désactivé = cette pièce n'est jamais refroidie |
| **Température cible en refroidissement** | la consigne donnée à l'appareil quand le refroidissement tourne |
| **Commencer à refroidir à** | le refroidissement commence à cette température intérieure ou au-dessus |
| **Bande morte de refroidissement** | à quelle distance sous le point de démarrage le refroidissement s'arrête |
| **Refroidir uniquement au-dessus de cette température extérieure** | en dessous, le refroidissement reste éteint ; vide = aucune limite |
| **Refroidir uniquement en été** | lie le refroidissement à la saison des réglages généraux |

### Comment fonctionne la bande morte

L'allumage et l'extinction se font à deux températures différentes, pour qu'un
appareil ne cliquette pas sur un dixième de degré :

- le chauffage démarre à `intérieur ≤ point de démarrage` et s'arrête à `intérieur ≥ point de démarrage + bande` ;
- le refroidissement démarre à `intérieur ≥ point de démarrage` et s'arrête à `intérieur ≤ point de démarrage − bande`.

Le point de démarrage compte comme atteint, le point d'arrêt comme dépassé. Un
degré de bande est un bon début.

Si une tâche s'arrête parce que la pièce est à température, la notification de
**Ce qui a été décidé** le dit tel quel. Si une limite extérieure retient une
tâche, la notification nomme cette tâche : *il fait trop chaud dehors pour
chauffer* avec **Chauffer uniquement sous cette température extérieure**, et
*il fait trop froid dehors pour refroidir* avec **Refroidir uniquement au-dessus
de cette température extérieure**.

### Ce que l'écran refuse

Quatre choses sont refusées à l'enregistrement, car chacune produit une zone
qui existe mais ne fait jamais rien :

- un **nom vide** — le nom détermine l'identifiant interne d'une nouvelle zone ;
- une **cible du mauvais côté du point de démarrage** — l'appareil reçoit alors
  une température pour laquelle il n'a rien à faire ;
- des **bandes qui se touchent ou se chevauchent** : le point d'arrêt du chauffage
  se trouve au niveau ou au-dessus du point de démarrage du refroidissement, ou le
  point d'arrêt du refroidissement au niveau ou en dessous du point de démarrage
  du chauffage — la pièce chaufferait et refroidirait alors tour à tour ;
- la zone réglée sur **la pièce elle-même sans capteur de présence**, ou une
  zone qui **ne peut ni chauffer ni refroidir**.

### Le foyer ou la pièce elle-même

- **Le foyer** (par défaut) : planning, sommeil et quelqu'un-à-la-maison
  comptent. Ajoutez un capteur de présence et il agit comme condition
  supplémentaire : le foyer doit l'autoriser **et** la pièce doit être occupée.
- **La pièce elle-même** : planning, sommeil et quelqu'un-à-la-maison
  sont ignorés. Seul le capteur de présence décide. Cela exige donc un capteur
  de présence, sinon la zone ne peut jamais tourner.

Ainsi, une pièce peut suivre le planning et une autre la présence.

## Étape 5 — Sources

Une source est un appareil capable de desservir la zone. Après avoir enregistré
une zone, vous choisissez immédiatement ses sources.

| Réglage | Ce qu'il fait |
|---|---|
| **Nom** | un nom à vous pour cette source ; vide = le sélecteur nomme l'appareil lui-même |
| **Entité climate** | l'appareil lui-même |
| **Ce que cet appareil sait faire** | chauffer seulement, refroidir seulement, ou les deux. Une chaudière est *chauffage seulement* |
| **Source d'énergie de cet appareil** | gaz ou électrique, pour la comparaison des coûts ; vide = la plage extérieure décide, comme toujours |
| **Démarrer cet appareil automatiquement** | désactivé le laisse tranquille, voir ci-dessous |
| **Ordre au sein de cette zone** | quelle source est préférée ; **le plus petit gagne** |
| **Utiliser à partir de cette température extérieure** | la borne inférieure ; incluse dans la plage |
| **Utiliser jusqu'à cette température extérieure** | la borne supérieure ; exclue de la plage |
| **Zones que cet appareil dessert aussi** | les pièces qu'il chauffe ou refroidit en même temps dès qu'il fonctionne ; vide = cette zone seulement |
| **Attendre ce délai avant de prendre le relais (minutes)** | depuis combien de temps une source de ce périmètre doit être injoignable ; cinq minutes par défaut, zéro tout de suite |

### Bornes extérieures : à moitié ouvertes

La borne inférieure appartient à la plage, la supérieure non. Deux sources
adjacentes couvrent ainsi toute l'échelle, sans trou ni chevauchement.

Vous voulez le gaz sous 3 °C et le climatiseur au-dessus ? Ne mettez alors
**pas** la frontière à 3,0 :

| Frontière | 2,9 °C | 3,0 °C | 3,1 °C |
|---|---|---|---|
| les deux à `3.0` | gaz | **climatiseur** | climatiseur |
| les deux à `3.1` | gaz | **gaz** | climatiseur |

Réglez la frontière de la même façon sur **chaque** source, et jamais
différemment — sinon un chevauchement apparaît où les deux sont autorisés.

### Quand une source disparaît : le périmètre est repris

Renseignez **Zones que cet appareil dessert aussi** pour un appareil qui chauffe
ou refroidit plus d'une pièce — une chaudière avec des radiateurs dans toute la
maison est le cas ordinaire. Laisser vide signifie *cette zone seulement*, ce qui
est exactement ce qui se passait avant ce réglage ; une installation qui laisse
le champ vide ne remarque rien.

Avec un périmètre renseigné, voici ce qui se produit dès qu'une source de ce
périmètre devient injoignable :

- **cet appareil reprend la tâche**, et sa plage extérieure ne l'en empêche
  pas. La séparation gaz/climatisation reste, mais elle n'est plus une raison de
  laisser une maison froide ;
- **plus rien d'autre dans ce périmètre ne chauffe ni ne refroidit** tant que cet
  appareil fonctionne. Les appareils ainsi arrêtés signalent
  `shared_source_took_over`. Un appareil que vous avez allumé vous-même s'arrête
  aussi — ici il gêne la physique et non une unité extérieure ;
- **aucune pièce du périmètre ne passe à sa source suivante.** Sinon un
  radiateur électrique chaufferait dans une pièce que la chaudière réchauffe
  déjà.

La pièce dont la source a disparu continue de signaler ce qui se passe vraiment :
le capteur *sur relais* s'allume et la raison nomme l'appareil injoignable. Un
thermostat cassé reste donc visible au lieu d'être masqué.

**Attendre ce délai avant de prendre le relais** se compte à partir du moment où
l'appareil est devenu injoignable, pour qu'une intégration instable n'allume pas
le brûleur toutes les quelques minutes. Cinq minutes par défaut, zéro prend le
relais tout de suite — et un moment illisible, juste après un redémarrage par
exemple, également.

Un appareil dont **Démarrer cet appareil automatiquement** est désactivé ne
compte pas ici comme déclencheur : le directeur ne l'aurait jamais démarré
lui-même, donc s'il devient injoignable rien n'est perdu et personne ne prend
le relais. Un climatiseur de chambre manœuvré à la main que l'on débranche ne
met donc pas toute la maison au gaz.

### Un appareil que vous allumez vous-même

Désactivez **Démarrer cet appareil automatiquement** pour un appareil que vous
manœuvrez à la main (un climatiseur dans une chambre sans capteur de présence,
par exemple). Le directeur :

- **ne l'allume jamais**, quelle que soit la température de la pièce ;
- **le laisse** tel que vous l'avez réglé ;
- **ne l'éteint que** lorsqu'il exécute une fonction que l'unité extérieure
  partagée ne peut pas admettre.

Si une fonction ne peut être assurée que par un tel appareil, l'intégration le
signale une fois sous *Réparations*. Confirmez l'avis et il ne reviendra pas —
même après un redémarrage. Si la zone gagne plus tard une nouvelle fonction
manuelle, un nouvel avis suivra.

## Étape 6 — Circuits de climatisation

Nécessaire seulement quand des unités intérieures partagent une unité
extérieure. Si chaque unité a la sienne, laissez vide.

| Réglage | Ce qu'il fait |
|---|---|
| **Nom** | un libellé pour distinguer les circuits |
| **Unités intérieures** | quelles entités `climate.*` sont raccordées à cette unité extérieure. Incluez aussi les unités que le directeur ne gère pas : elles réclament le compresseur également |
| **Peut chauffer et refroidir en même temps** | désactivé pour un multi-split ordinaire ; activé pour un split simple ou un VRF trois tubes à récupération de chaleur |
| **Règle de conflit** | qui gagne quand deux pièces veulent des fonctions opposées |
| **Une zone perdante peut brasser l'air** | activé = la perdante passe en `fan_only` au lieu de s'éteindre, mais seulement si l'unité connaît ce mode ; sinon elle s'éteint |
| **Pause lors du changement de tâche (secondes)** | combien de temps tout reste éteint avant le basculement |
| **Durée minimale avant un changement de tâche (secondes)** | combien de temps une fonction doit avoir tourné avant que l'autre puisse prendre le relais |
| **Repos avant qu'une unité puisse redémarrer (secondes)** | ne retarde que les démarrages, jamais les arrêts ; par défaut 180 secondes |
| **Nombre maximal d'unités en marche simultanément** | la limite de capacité de l'unité extérieure ; vide = pas de plafond |

### Règles de conflit

| Règle | Comportement |
|---|---|
| **Priorité** (par défaut) | la zone au numéro de priorité le plus petit gagne |
| **Premier arrivé** | la fonction déjà en cours garde le circuit ; une nouvelle demande attend |
| **Demande** | l'écart le plus grand à la consigne gagne |
| **Saison** | la saison dicte la fonction ; tout ce qui va dans l'autre sens s'efface |

### La priorité, depuis le circuit

Enregistrez un circuit et vous arrivez sur **Priorités sur ce circuit** : les
zones présentes sur cette unité extérieure, dans l'ordre où elles gagnent
actuellement, avec leur numéro derrière. Choisissez-en une pour changer sa
priorité. Le champ s'appelle **Priorité sur ce circuit**.

C'est le **même champ** que *Priorité sur une unité extérieure partagée* sur
l'écran de zone — deux entrées, un seul réglage, les deux ne peuvent donc jamais
se contredire. Ici, vous voyez simplement tout de suite qui s'oppose à qui. Deux
zones d'un même circuit ne peuvent pas partager un numéro ; l'écran le refuse.

## Étape 7 — Sources de chaleur partagées

Une chaudière ou pompe à chaleur sur laquelle plusieurs pièces tirent via leurs
propres vannes. Laissez vide si le système allume son propre brûleur dès qu'une
vanne le demande.

| Réglage | Ce qu'il fait |
|---|---|
| **Nom** | un libellé pour distinguer les sources de chaleur |
| **Entité climate** | la chaudière ou pompe à chaleur elle-même ; ne doit pas aussi être source d'une zone, sinon elle recevrait deux ordres |
| **Zones qu'il dessert** | vide = toutes les pièces |
| **Température cible fixe** | vide = elle suit la cible la plus chaude parmi les pièces qui demandent |

La source de chaleur tourne tant qu'une pièce qu'elle dessert est chauffée, et
s'arrête dès qu'il n'y en a plus.

## Étape 8 — Groupes exclusifs

Vous voulez que deux appareils ne tournent **jamais** en même temps — une
chaudière à gaz et une pompe à chaleur, par exemple ? Ne confiez pas cela aux
seules bornes extérieures. Une valeur laissée en arrière suffit à les faire
s'allumer ensemble. Mettez-les plutôt dans un groupe exclusif : des appareils
d'un groupe, un seul tourne à la fois. Le champ **Appareils de ce groupe** les énumère.

Attention à ce qu'un groupe signifie : **un** appareil du groupe à la fois. Si
vous voulez que la chaudière à gaz ne gêne aucun climatiseur, tandis que deux
climatiseurs du même circuit peuvent refroidir ensemble, faites un groupe par
paire — le gaz avec l'un, le gaz avec l'autre.

Un groupe porte sur l'**appareil**, pas sur la pièce. Si la même chaudière
se trouve sous trois pièces, il suffit de la cocher une fois - d'où que vous la
choisissiez, elle compte partout. Et deux pièces qui demandent cette même
chaudière ne se gênent pas : c'est un seul appareil qui tourne.

Un groupe lie aussi les appareils que vous allumez vous-même : quand un autre
membre du groupe vient à son tour, l'appareil manuel s'éteint. Et dans
l'autre sens : quand un tel appareil tourne déjà, il occupe le groupe et un
autre membre attend.

## Étape 9 — Plages de silence

Des heures où le directeur **ne démarre rien de lui-même**. Rentrer à onze
heures du soir alors que vous allez vous coucher ne doit pas lancer la
chaudière.

C'est un frein au **démarrage**, pas à la poursuite :

- ce qui tourne déjà reste régulé ;
- allumez quelque chose vous-même et c'est repris ;
- un occupant déjà présent au début de la plage n'est pas mis au silence : il
  fait tourner la maison, même avec un appareil éteint. Celui qui rentre dans une
  maison vide après le début reste silencieux jusqu'à la fin de la plage.

Les plages peuvent franchir minuit et portent des jours de semaine. Un foyer
qui se couche à neuf heures en semaine et à onze heures le week-end en règle
deux :

| Silence à partir de | Silence jusqu'à | Jours concernés |
|---|---|---|
| 21:00 | 09:00 | lun mar mer jeu dim |
| 23:00 | 09:00 | ven sam |

Sans plage réglée, le frein n'agit pas.

Chaque plage porte en outre une case **Ceci est une plage de vacances**. Une
telle plage ne s'applique que lorsque le planning de vacances est actif, et
remplace alors les plages ordinaires ; ses jours de la semaine sont ignorés.
N'en définissez aucune et un jour de vacances compte comme un samedi.

## Étape 10 — Occupants

Laissez vide pour un bâtiment où personne n'est suivi ; les barrières de présence
sont alors ignorées au lieu de tout bloquer pour toujours.

| Réglage | Ce qu'il fait |
|---|---|
| **Nom** | un libellé pour distinguer les occupants |
| **Capteur de présence** | en général une `person.*` ; dit si cet occupant est à la maison |
| **Capteur de sommeil** | quand cet occupant dort ; vide = sommeil non suivi |
| **État signifiant endormi** | l'état que le capteur de sommeil rapporte pendant le sommeil |
| **Le capteur de sommeil compte à partir de** | à partir de quand ce capteur compte ; vide = toute la journée |
| **Le capteur de sommeil compte jusqu'à** | jusqu'à quand ce capteur compte ; les deux vides = toute la journée |
| **Jours de la plage de sommeil** | les jours où cette plage s'applique ; vide = tous les jours |
| **Faire la grasse matinée jusqu'à** | jusqu'à quelle heure le capteur de sommeil compte encore le matin ; vide = la plage de sommeil dit tout |
| **Matins où vous faites la grasse matinée** | les matins eux-mêmes, pas les soirs précédents ; vide = tous les jours |
| **Faire la grasse matinée aussi les jours de vacances** | coché = s'applique tous les jours marqués par votre calendrier de vacances |
| **Attendre ce dormeur jusqu'à** | jusqu'à quelle heure cet occupant retient la maison pendant son sommeil ; vide = il ne retient personne |
| **Jours où l'attente s'applique** | les jours où cette heure s'applique ; vide = tous les jours |
| **Attendre ce dormeur aussi les jours de vacances** | décoché = les jours ci-dessus se lisent littéralement ; coché = l'heure s'applique tous les jours de vacances |
| **Le lever ne démarre la maison qu'à partir de** | avant cette heure, cet occupant ne compte pas comme réveillé et son lever ne démarre pas la maison ; jamais les jours de vacances ; vide = le lever la démarre toujours |
| **Jours où le lever ne démarre pas la maison** | les jours où cette heure s'applique ; vide = tous les jours |

### La grasse matinée, et pourquoi ce n'est pas une plage de sommeil plus longue

La plage de sommeil fait deux choses à la fois : elle dit quand « téléphone sur
le chargeur » signifie que quelqu'un est au lit, et elle éteint ainsi la maison
le soir dès que tous les présents sont couchés.

Étendez cette plage jusqu'à treize heures et le chargeur compte aussi comme du
sommeil un mercredi ordinaire : qui rentre à dix heures, ou travaille depuis chez
lui, trouve une maison froide. Réduisez la plage au seul week-end et plus rien
n'éteint la maison la nuit en semaine : elle chauffe jusqu'à ce que quelqu'un
parte.

C'est pourquoi la grasse matinée est à part. La plage de sommeil reste la nuit -
chez la plupart, quelque chose comme 21:00-08:00, tous les jours. *Faire la
grasse matinée jusqu'à* n'étend que le matin, les matins que vous cochez. Notez
la différence : une plage de sommeil traverse minuit et dépend donc du jour où
elle commence, tandis que la grasse matinée dépend du matin lui-même. La grasse
matinée du samedi, c'est samedi.

Avec la case **Faire la grasse matinée aussi les jours de vacances**, elle s'applique
tous les jours marqués par votre calendrier de vacances. Vous inscrivez
*vacances* dans l'agenda et la grasse matinée suit d'elle-même.

La grasse matinée et l'*heure limite de lever* font un travail différent et se
complètent : la première dit combien de temps le capteur est cru, la seconde
combien de temps la maison attend un dormeur. Si vous dormez tous les deux, la
maison reste éteinte jusqu'à ce que le premier se lève vraiment - l'heure limite
ne fait alors rien, puisqu'il n'y a personne à attendre.

### Rentrer n'est pas dormir

Le capteur de sommeil connaît le lever, pas le retour. Si vous entrez avec votre
téléphone encore sur le chargeur de la voiture, cette information est antérieure
à votre arrivée et ne dit rien du moment présent. L'intégration ne compte donc
une information de sommeil que si elle est postérieure à l'arrivée : qui rentre
est éveillé, jusqu'à ce qu'il repose son téléphone sur le chargeur chez lui.

### Attendre le dernier dormeur

Sans heure limite, la maison démarre dès que le premier occupant est levé. Avec
une heure, la maison attend : si quelqu'un est levé alors que cet occupant dort
encore à la maison, rien ne se passe. Passé l'heure indiquée, l'attente cesse et
la maison suit celles et ceux qui sont levés.

Deux occupants qui indiquent tous deux 11:00 le samedi et le dimanche obtiennent
donc : l'un est levé à 10:00 et rien ne se passe ; si l'autre se réveille à
10:30, cela démarre à 10:30 ; s'il dort encore, cela démarre à 11:00. Cela
fonctionne dans les deux sens - peu importe lequel des deux fait la grasse
matinée.

L'attente appartient au matin, pas à la veille au soir. Elle ne commence que
lorsque toutes les personnes à la maison sont allées se coucher : si l'un se
couche à onze heures alors que l'autre est encore levé, la maison continue
simplement pour celui qui est levé, même après minuit. Si ce moment est inconnu,
par exemple après un redémarrage alors que quelqu'un était levé, la maison
n'attend personne ce matin-là. **Attendre ce dormeur jusqu'à** le fait de
lui-même ; il n'y a rien de plus à régler.

Un occupant à la maison sans capteur de sommeil ne dort jamais, et une maison avec un
tel occupant ne s'endort jamais : elle n'attend personne le matin, et le frein
**Le lever ne démarre la maison qu'à partir de** ne fait alors rien.

C'est indépendant du planning. Un planning dit aussi quand la maison doit se
*couper* ; cette heure dit seulement quand il n'est plus nécessaire d'attendre
quelqu'un. Tant que tous les présents dorment, la maison reste éteinte - c'est
la barrière du sommeil, pas cette heure, et la maison ne démarre donc qu'au moment
où la première personne se lève vraiment.

**Un jour de vacances ne compte pas ici comme un samedi**, contrairement aux plannings.
Le congé de l'un est la journée de travail de l'autre : si des vacances
scolaires comptaient comme un samedi, le lève-tard retiendrait la maison pendant
que l'autre travaille chez lui. Les jours signifient donc littéralement ce qui
est écrit. Si vous voulez qu'on vous attende aussi un jour de congé en semaine,
cochez *Attendre ce dormeur aussi les jours de vacances* ; l'heure s'applique alors
tous les jours de vacances, quel que soit le jour de la semaine. Un jour de vacances tombant
un samedi reste de toute façon un samedi.

Attention à la plage de sommeil : si l'heure limite tombe en dehors, cet
occupant n'est de toute façon plus considéré comme endormi à ce moment-là et ne
retient personne. Faites donc courir la plage de sommeil au-delà de l'heure
limite.

### Se lever tôt sans démarrer la maison

Qui se lève à six heures moins le quart un jour de travail et part à six heures et
demie n'a pas besoin de démarrer la maison. Renseignez pour cet occupant **Le lever
ne démarre la maison qu'à partir de**, par exemple 07:00, et du lundi au vendredi
dans **Jours où le lever ne démarre pas la maison**. S'il se lève avant, il ne
compte pas encore comme réveillé. Si personne d'autre n'est levé, la maison reste
éteinte, avec la raison *qui se lève tôt ne démarre pas encore la maison*. Si
quelqu'un d'autre sans ce frein se lève, la maison démarre normalement.

C'est un frein au **démarrage**, comme la plage de silence : une zone qui tourne
déjà continue de tourner. Les jours de vacances, le frein ne s'applique jamais ; il
n'y a donc pas de case pour cela. Qui est encore debout tard le soir ne se lève pas
tant que cet occupant a une plage de sommeil : le frein ne s'applique alors qu'après
une nuit où toutes les personnes à la maison sont allées se coucher. Sans plage de
sommeil, le capteur de sommeil compte jour et nuit, et le frein s'applique alors aussi
à qui est encore debout après minuit. Pendant les heures du mode invités, le frein ne
s'applique pas non plus, et une demande de préparation fait toujours démarrer la
maison.

### Démarrer manuellement

Si vous allumez vous-même un appareil alors que sa zone attend encore le dernier
dormeur, le frein de lever ou la plage de silence, le directeur prend cette pièce
en main : il la régule selon la température intérieure et extérieure, en
éteignant et rallumant, jusqu'à la fin naturelle de l'attente. Cela fonctionne
sur l'appareil lui-même et avec le bouton *Démarrer {zone} manuellement*.

Seuls ces trois freins s'effacent. L'interrupteur principal, une ouverture, les
bornes extérieures, la saison, la protection contre les cycles courts et les
circuits continuent de s'appliquer. Une chaudière partagée démarre chaque zone
qu'elle dessert ; un appareil dont *Démarrer cet appareil automatiquement* est
désactivé ne compte pas, car le directeur n'y règle jamais l'allumage. Dans une
zone qui n'attend rien, le bouton ne fait rien. Le démarrage manuel expire aussi
au coucher, dans une maison vide ou le jour suivant. Si le capteur de sommeil ou
de présence disparaît un instant, le démarrage manuel reste en place jusqu'à une nouvelle
lecture ; la première passe lisible applique à nouveau la règle habituelle. Si le
calendrier de vacances disparaît, le démarrage manuel reste également en place
jusqu'à une nouvelle lecture ; le calendrier ne compte que si *Mot qui signale des vacances* est rempli. La
décision nomme la zone dans l'attribut `hand_starts`.

### Plannings

Après avoir enregistré un occupant, vous réglez ses plannings :

| Réglage | Ce qu'il fait |
|---|---|
| **Ceci est une plage de vacances** | ne s'applique que pendant le programme vacances, en remplaçant alors les plages ordinaires |
| **De** | le début de la plage ; peut franchir minuit |
| **À** | la fin de la plage |
| **Jours** | vide = chaque jour |

Un occupant sans planning ne participe pas à la barrière de planning.
Quelqu'un sans plage un jour donné ne retient pas la maison ce jour-là.

### Capteur de sommeil : pas de capteur, mais un bouton ?

Un bouton (`button` ou `input_button`) ne peut pas dire si vous dormez — son
état est l'instant du dernier appui. Ce qui fonctionne est un `input_boolean`
que vous basculez avec un bouton : créez l'interrupteur, choisissez-le comme
capteur de sommeil avec `on` comme état endormi, et laissez un bouton
le basculer. Qui possède un vrai capteur de sommeil (un capteur de lit, un
chargeur sans fil) utilise celui-ci : c'est plus précis.

Laissez le capteur de sommeil vide et cet occupant ne compte jamais comme
endormi.

## Étape 11 — Portes et fenêtres

Une ouverture restée ouverte assez longtemps suspend les zones concernées.

| Réglage | Ce qu'il fait |
|---|---|
| **Nom** | un libellé pour distinguer les ouvertures |
| **Capteur** | le contact de porte, de fenêtre ou de velux ; un `binary_sensor.*`, `cover.*` ou `sensor.*` |
| **État qui signifie ouvert** | en général `on` pour un contact de fenêtre, `open` pour un velux ou un volet ; `on` par défaut |
| **Zones concernées** | vide = toute l'installation |
| **Délai avant suspension (secondes)** | vide ou 0 = dès l'ouverture |

Choisissez `open` comme état ouvert et `opening` et `closing` comptent eux aussi
comme ouverts : un volet en mouvement n'est pas fermé.

**Un appareil partagé suit la demande, pas le silence.** Lorsque la même
chaudière figure comme source sous plusieurs zones, elle ne s'arrête pas dès
qu'une de ces zones est suspendue : si une autre zone demande de la chaleur à ce
moment-là, cette demande l'emporte et la chaudière continue de fonctionner. Un
système fermé n'a tout simplement aucun moyen de chauffer une pièce et pas
l'autre.

Pour cela, l'écran de liste des ouvertures propose un second champ :

| Champ | Signification |
| --- | --- |
| **Appareils qui s'arrêtent à toute ouverture** | vide = tout reste réglé par zone |

Ce que vous y cochez s'arrête dès qu'une ouverture de l'installation reste
ouverte, où qu'elle soit et avec son propre délai — tandis que tout le reste
continue d'être réglé par zone. Prévu précisément pour la chaudière : lier cette
ouverture à **toutes** les zones arrête aussi les climatiseurs de ces pièces,
toute l'année, alors qu'ils relèvent du réglage par pièce. Laissez le champ vide
et rien ne change au comportement actuel de votre installation.

La pièce indique alors `opening_open_elsewhere` comme motif, pour que vous
voyiez pourquoi rien ne se passe. Deux choses restent comme toujours : une zone
sous dérogation et une source manuelle ne sont pas pilotées, pas davantage par
cette liste.

Chaque ouverture a son propre identifiant, stocké de façon invisible, et c'est à
lui que s'accroche l'interrupteur de contournement. Il survit au remplacement du
capteur ; le **Nom** n'est que l'étiquette que vous voyez. Si une ouverture
n'avait pas encore d'identifiant, cet identifiant est le capteur et
l'interrupteur porte le nom que le capteur affiche lui-même — s'il apparaît plus
tard ou si vous le renommez, le nom de l'interrupteur suit sans rechargement.

L'interrupteur s'appelle `switch.*_contournement_<opening>`. Activé = le
directeur fait comme si cette ouverture n'existait pas : ses propres zones et
l'arrêt global l'ignorent tous deux. Il n'y a pas de durée, il reste actif
jusqu'à ce que vous l'éteigniez vous-même. Tant qu'il est actif alors que
l'ouverture est réellement ouverte, le directeur le signale sous *Réparations*.

## Étape 12 — Enregistrer et fermer

Choisissez **✅ Enregistrer et fermer** dans le menu principal. C'est seulement
là que l'installation est écrite.

Si quelque chose est structurellement faux — une zone sans source utilisable,
deux sources sur la même entité, une plage extérieure qui n'admet rien —
vous arrivez sur l'écran **Quelque chose ressort** : le champ **Et maintenant**
propose deux choix. *Conserver ces modifications et revenir* écrit quand même
l'installation et revient au menu principal ; *← Abandonner et revenir* laisse
tomber votre modification et vous ramène pour l'ajuster.

C'est un **avertissement, pas un refus** : une installation peut délibérément
être inhabituelle, et vous seul savez si c'est le cas. La même liste apparaît
aussi sous **Réparations** tant qu'elle s'applique.

## Ce que vous obtenez dans Home Assistant

Un appareil par installation, avec en dessous :

| Entité | Pour quoi |
|---|---|
| `sensor.*_derniere_decision` | combien de zones sont desservies, avec le plan complet en attributs |
| `sensor.*_commanderait_<entity>` | le mode dans lequel le directeur mettrait cet appareil — un capteur par appareil |
| `sensor.*_ecarts` | combien d'appareils se trouvent ailleurs que là où le plan les veut ; 0 = directeur et maison d'accord |
| `sensor.*_source_de_chauffage_la_moins_chere` | quelle source fournit un kWh de chaleur au meilleur prix en ce moment (gaz ou électricité), avec les deux coûts en attributs ; présent seulement si le prix du gaz, le prix de l'électricité et la courbe de COP sont réglés. Simple observation : rien n'est piloté dessus |
| `sensor.*_temperature_de_basculement_gaz_et_climatiseur` | la température extérieure sous laquelle le gaz est moins cher que le climatiseur aux prix d'aujourd'hui (l'attribut `verdict` indique : basculement, électrique partout ou gaz partout) ; présent seulement si le prix du gaz, le prix de l'électricité et la courbe de COP sont réglés. Simple observation |
| `sensor.*_heures_de_chauffage_au_gaz` | un compteur des heures pendant lesquelles le gaz a chauffé (gaz : la chaudière ; électrique : un climatiseur) ; présent seulement si le prix du gaz, le prix de l'électricité et la courbe COP sont réglés ; il ne fait que monter, donc Home Assistant le garde en statistique par heure, à utiliser avec le compteur de gaz et la consommation des climatiseurs pour calculer la courbe COP. Lecture seule |
| `sensor.*_heures_de_chauffage_electrique` | un compteur des heures pendant lesquelles l'électricité a chauffé (gaz : la chaudière ; électrique : un climatiseur) ; présent seulement si le prix du gaz, le prix de l'électricité et la courbe COP sont réglés ; il ne fait que monter, donc Home Assistant le garde en statistique par heure, à utiliser avec le compteur de gaz et la consommation des climatiseurs pour calculer la courbe COP. Lecture seule |
| `sensor.*_source_<zone>` | quelle source dessert cette zone, avec ce que la zone voulait, a obtenu et pourquoi |
| `binary_sensor.*_<zone>_bloquee` | activé quand une zone a reçu moins que demandé, ou voulait tourner mais qu'une circonstance l'a retenue ; les barrières fermées sont dans les attributs |
| `binary_sensor.*_<zone>_sur_appareil_de_secours` | activé quand une zone tourne sur un appareil de secours parce que le premier choix est injoignable |
| `binary_sensor.*_bloque` | activé quand une zone reste trop longtemps sur le même motif d'attente |
| `switch.*_director` | l'interrupteur principal ; éteint = rien n'est régulé |
| `switch.*_planning_de_vacances` | fait compter chaque jour comme un samedi, ou comme son propre programme vacances |
| `switch.*_mode_invites` | continue de réguler pendant que les occupants sont absents |
| `switch.*_derogation_<zone>` | rend une zone entièrement à vous |
| `sensor.*_fin_de_derogation_<zone>` | quand la dérogation de cette zone se termine ; une carte minuteur compte à rebours |
| `switch.*_contournement_<opening>` | activé = cette ouverture ne compte plus nulle part ; ni pour ses propres zones, ni pour l'arrêt global |
| `number.*_priorite_<zone>` | la préséance de cette zone ; réglable aussi depuis une automatisation |
| `number.*_duree_de_la_preparation` | combien de temps dure un appui sur un bouton de préparation |
| `number.*_souhaite_chauffage` | jusqu'à quelle température cette zone chauffe ; son point de départ et sa consigne suivent |
| `number.*_souhaite_refroidissement` | jusqu'à quelle température cette zone refroidit ; son point de départ et sa consigne suivent |
| `number.*_bande_morte_chauffage` | de combien la pièce peut descendre avant que le chauffage reprenne (sous *Configuration*) |
| `number.*_bande_morte_refroid` | de combien la pièce peut monter avant que le refroidissement reprenne (sous *Configuration*) |
| `number.*_decalage_chauffage` | degrés ajoutés à la température souhaitée en chauffage de toutes les zones à la fois ; +2 pour des invités |
| `number.*_decalage_refroid` | degrés ajoutés à la température souhaitée en refroidissement de toutes les zones à la fois |
| `number.*_reinit_apres_heures` | après ce nombre d'heures tout ce qui est demandé ici revient à ce que dit le menu ; 0 = jamais |
| `switch.*_reinit_au_coucher` | laisse tout ce qui est demandé ici expirer dès que la maison s'endort |
| `switch.*_reinit_si_absents` | laisse tout ce qui est demandé ici expirer dès que tout le monde est parti |
| `button.*_reinitialiser` | remet d'un coup toutes les températures souhaitées sur ce que dit le menu |
| `button.*_preparer_<zone>` | prépare ou pré-refroidit cette zone |
| `button.*_demarrer_<zone>_manuellement` | démarre cette zone à la main à travers l'attente d'un dormeur, le frein de lever ou la plage de silence |
| `select.*_saison` | règle la saison à la main sur Automatique, Été ou Hiver ; le choix survit à un redémarrage |

Les entités de zone sont rattachées à l'appareil de la zone (par exemple *Grenier*), celles de toute la maison à
l'appareil de l'installation. Ci-dessus figurent les motifs d'identifiant ; l'identifiant d'entité suit le nom,
donc pour une zone le nom de la zone vient d'abord (par exemple `number.grenier_souhaite_refroidissement`). Les
installations existantes gardent leurs anciens identifiants.

Les noms de ces entités sont traduits, et Home Assistant déduit l'identifiant
d'entité du nom. Si votre Home Assistant est dans une autre langue, elles s'y
appellent autrement ; cherchez alors le nom tel qu'il apparaît dans
l'interface.

Il existe aussi un export de diagnostic téléchargeable avec la configuration,
le dernier instantané lu et le dernier plan.

Le directeur redécide à **chaque changement d'état** qui compte pour lui — une
température, une ouverture, une présence, un contournement — et en plus selon
l'**horloge** : une réévaluation fixe comme filet de sécurité, et exactement aux
moments qu'il attend lui-même dans le futur (la fin d'un délai, d'un temps de
repos ou d'une demande). Ainsi, une zone où rien ne change reste tranquille, et
il intervient malgré tout dès qu'une limite de temps expire.

## Les interrupteurs et boutons

- **Interrupteur principal** (`switch.*_director`) : éteint = le directeur ne
  fait rien du tout. Il lâche tout et n'envoie plus rien — pas même un arrêt. Ce
  qui tourne à ce moment-là continue donc simplement ; si vous voulez tout
  éteindre, éteignez-le vous-même.
- **Mode invités** (`switch.*_mode_invites`) : quelqu'un de non suivi loge là,
  donc « maison vide » ne dit rien. Dans sa plage, le mode invités lève aussi la
  plage de silence. Le sommeil des présents s'applique toujours, et hors de cette
  plage, les barrières ordinaires reprennent le relais.
- **Programme vacances** (`switch.*_planning_de_vacances`) : chaque jour compte
  comme un samedi, ou comme sa propre plage de vacances. S'active aussi tout
  seul dès qu'un calendrier configuré a un événement en cours portant le
  mot-clé. Sans mot-clé, les calendriers sont ignorés.
- **Dérogation** (`switch.*_derogation_<zone>`) : rend une zone entièrement à vous.
  Le directeur n'envoie plus rien à cette zone — pas même un arrêt. Les règles
  de circuit s'appliquent toujours aux autres pièces. Il tient jusqu'à ce que
  vous l'éteigniez vous-même, y compris à travers la nuit et une maison vide :
  c'est une décision que vous défaites, pas la décision d'un soir. C'est ce qui
  permet de laisser une zone à vos propres automatisations pendant des jours.
  Éteindre un appareil sur l'appareil *lui-même* expire bel et bien au coucher
  ou sur une maison vide ; c'est plus bas.
- **Contournement** (`switch.*_contournement_<opening>`) : activé = cette ouverture
  n'existe pas pour le directeur. Il reste actif jusqu'à ce que vous l'éteigniez
  vous-même ; tant qu'il est actif alors que l'ouverture est réellement ouverte, le
  directeur le signale sous *Réparations*.
- **Bouton de préparation** (`button.*_preparer_<zone>`) et **durée**
  (`number.*_duree_de_la_preparation`) : voir ci-dessous.
- **Démarrer manuellement** (`button.*_demarrer_<zone>_manuellement`) : démarre
  cette zone vous-même pendant que la maison attend encore ; voir
  *Démarrer manuellement* à l'étape 10.

## Actions

| Action | Pour quoi |
|---|---|
| `climate_director.evaluate` | décider à nouveau tout de suite, sans attendre un changement d'état |
| `climate_director.precondition` | démarrer la préparation ou le pré-refroidissement |
| `climate_director.cancel_precondition` | annuler une demande de préparation en cours |
| `climate_director.set_override` | rendre une zone pour une durée, régler son appareil et exécuter le choix à l'échéance (`turn_off` / `leave`) |
| `climate_director.clear_override` | terminer la dérogation d'une zone comme le fait l'interrupteur : en silence |

`climate_director.evaluate` est pratique pendant la mise en place. En mode
ombre, il n'exécute toujours rien — il recalcule seulement.

## Régler la température souhaitée

Les réglages d'une zone comptent trois nombres par tâche : la consigne, le point de départ et la bande morte. Les
changer un par un dans le menu est fastidieux quand des invités arrivent, alors le director les propose aussi comme
entités à mettre sur un tableau de bord. Ce que vous réglez dans le menu reste la valeur par défaut ; ce que vous
demandez ici s'y ajoute.

- **Par zone et par tâche** : `number.*_souhaite_chauffage` et
  `number.*_souhaite_refroidissement` sont la température jusqu'à laquelle la zone chauffe ou
  refroidit. Le point de départ et la consigne suivent, si bien que les nombres restent cohérents.
  `number.*_bande_morte_chauffage` et `number.*_bande_morte_refroid` disent de combien la
  pièce peut dériver avant que la tâche reprenne.
- **Pour toute la maison** : `number.*_decalage_chauffage` et
  `number.*_decalage_refroid` ajoutent des degrés à toutes les zones à la fois, en plus de
  la température souhaitée de chaque zone.
- **Par zone** : chaque zone a aussi son propre décalage chauffage et refroidissement, qui s'ajoute. Avec celui de
  toute la maison, le total est de ±5 °C au plus : maison +5 et zone +5 donne +5, pas +10.
- **Chauffage et refroidissement restent séparés** : si vous demandez un chauffage plus haut que le point où le
  refroidissement commence, le director le plafonne juste en dessous, avec au moins un demi-degré d'écart. L'entité
  montre alors `capped_to_celsius` en attribut et le journal contient un avertissement. Une zone aux valeurs
  inutilisables revient au menu.
- **Revenir en arrière** : `number.*_reinit_apres_heures` compte depuis le
  dernier changement, et 0 veut dire jamais.
  `switch.*_reinit_au_coucher` et
  `switch.*_reinit_si_absents` sont facultatifs, et
  `button.*_reinitialiser` le fait à la main. Sans eux les valeurs restent jusqu'à ce que
  vous les changiez vous-même ; elles survivent aussi à un redémarrage.

Un exemple de tableau de bord se trouve dans [`docs/gewenste-temperatuur.md`](../gewenste-temperatuur.md).

## Préparation et pré-refroidissement

La seule façon de faire tourner une maison vide, et délibérément la seule que
vous devez activer à la main.

- **Avec un bouton** : chaque zone a `button.*_preparer_<zone>`. La durée
  d'un tel appui se règle dans `number.*_duree_de_la_preparation` (60 minutes
  par défaut, d'un quart d'heure à deux heures).
- **Avec l'action** :

  ```yaml
  action: climate_director.precondition
  data:
    zone_ids: [<zone>]
    minutes: 45
  ```

**Important :** vous ne dites pas ce qui doit se passer. La demande ouvre
seulement la porte ; ensuite l'intégration décide exactement comme d'habitude —
la bande morte vérifie s'il fait trop froid ou trop chaud, la saison et la
plage extérieure par source choisissent l'appareil. Si la pièce est déjà
bien, l'appareil reste éteint.

Pendant une demande de préparation, l'interrupteur principal, une dérogation, la
bande morte, la saison, la plage extérieure par source, les fenêtres et
portes, le circuit et les groupes exclusifs continuent de s'appliquer. Sont
ignorés : *quelqu'un à la maison*, *réveillé*, *planning*, *présence dans
la pièce*, la plage extérieure par zone et la plage de silence.

Une fenêtre ou une porte ouverte **refuse** une demande. Celui qui a ouvert la
fenêtre peut dire : faites-le quand même.

```yaml
action: climate_director.precondition
data:
  zone_ids: [<zone>]
  minutes: 90
  ignore_openings: true
```

Une seule limite impossible à oublier : **cela expire tout seul.** Demandez plus
long que le maximum configuré et votre demande est raccourcie. Ne donner aucune
durée donne le maximum ; zéro ou moins est refusé, car ce n'est pas une demande
mais une faute de frappe.

Une demande passe toujours en premier, à n'importe quelle heure. Seule une porte
ouverte demande confirmation : sans *Faites-le quand même*, la porte refuse la
demande.

Annulez avec `climate_director.cancel_precondition`.

## Une dérogation avec une durée

L'interrupteur de dérogation ci-dessus vous rend une zone jusqu'à ce que vous
l'éteigniez vous-même. Si vous voulez régler une zone vous-même pendant une
heure — « climatiseur de la chambre, une heure à 18 °C » — c'est une seule
action, pas un script avec une minuterie à côté :

```yaml
action: climate_director.set_override
data:
  zone_id: chambre
  hvac_mode: cool
  temperature: 18
  minutes: 60
  when_done: turn_off
```

L'action fait trois choses dans le même tour de décision : elle vous rend la
zone (l'interrupteur de dérogation s'allume), règle l'appareil sur le **Mode** et
la **Température** demandés, et retient la **Durée**. Comme la remise et le
mode vont ensemble, le directeur ne peut pas éteindre votre demande entre-temps.
La durée survit à un redémarrage.

| Champ | Signification |
|---|---|
| **Zone** (`zone_id`) | l'identifiant de la zone, comme dans les réglages |
| **Mode** (`hvac_mode`) | `heat`, `cool`, `fan_only` ou `off` ; la zone prend sa source la plus prioritaire capable de fournir ce mode |
| **Température** (`temperature`) | la consigne, dans l'unité de votre Home Assistant ; omise = le mode seul |
| **Durée** (`minutes`) | combien de temps ; omise = la dérogation n'expire jamais d'elle-même, comme l'interrupteur |
| **À l'échéance** (`when_done`) | `turn_off` (par défaut) : l'appareil s'éteint ; `leave` : il reste tel quel |

À l'échéance, le directeur envoie exactement une commande selon *À l'échéance*
puis décide de nouveau normalement pour la zone. Si vous éteignez
l'interrupteur de dérogation à la main entre-temps, ou si vous appelez
`climate_director.clear_override`, la durée expire en silence : aucune commande
ne part vers l'appareil, le directeur reprend la zone et n'éteint l'appareil que
si sa propre décision l'exige. Une source avec *Démarrer cet appareil
automatiquement* désactivé continue donc de tourner jusqu'à ce qu'elle gêne.

Cela remplace un bouton de tableau de bord avec un script minuteur : un bouton,
un appel à `set_override`. Deux choses à savoir : si la zone n'a aucune source
capable de fournir le mode demandé, l'appel échoue avec une erreur qui nomme la
zone et le mode ; et en mode ombre l'interrupteur bascule mais pas l'appareil —
rien n'y est exécuté, ceci compris.

Et une **Température** que l'appareil n'accepte pas est ramenée à la borne la
plus proche : le directeur ne refuse rien, il demande ce que l'appareil
accepte.

## Suivre une dérogation à durée sur le tableau de bord

**Ce qu'il vous faut.** Les exemples ci-dessous utilisent la carte personnalisée
**Simple Timer Card** (<https://github.com/eyalgal/simple-timer-card>), qui se
trouve dans le Marketplace : Paramètres → Marketplace → cherchez « Simple
Timer Card » → Installer → puis rafraîchissez la page (avant 2026.11 : HACS →
Frontend → chercher → Télécharger). À la main aussi :
placez `simple-timer-card.js` de la dernière version dans `config/www` et ajoutez
`/local/simple-timer-card.js` comme ressource du tableau de bord de type
`module`. L'intégration fonctionne aussi sans cette carte — le capteur d'heure de
fin est là dans tous les cas ; la carte ne sert qu'au tableau de bord.

Le capteur `sensor.*_fin_de_derogation_<zone>` porte le moment où la dérogation
d'une zone se termine. C'est tout ce qu'il faut à une carte minuteur : avec
`mode: timestamp`, la carte lit l'état comme heure de fin, et `unknown` signifie
qu'il n'y a rien à décompter — pas de dérogation, une dérogation sans durée, ou une qui
vient d'expirer. L'attribut `start_time` porte le moment où la dérogation a été
posée ; c'est la valeur par défaut de `start_time_attr`, et la carte l'utilise pour
son anneau de progression.

Voici ce tableau de bord : d'abord un bouton qui lance la dérogation, en dessous la
carte avec le bouton d'annulation. Un bouton, un appel — c'est le bouton qui
remplace les anciens scripts minuteur, et vous en faites un par durée voulue :

```yaml
type: vertical-stack
cards:
  - type: button
    name: Chambre 1 heure de froid
    icon: mdi:snowflake
    tap_action:
      action: perform-action
      perform_action: climate_director.set_override
      data:
        zone_id: slaapkamer
        hvac_mode: cool
        temperature: 21
        minutes: 60
        when_done: turn_off
  - type: custom:simple-timer-card
    entities:
      - entity: sensor.<device>_fin_de_derogation_slaapkamer
        mode: timestamp
        name: Chambre
        icon: mdi:timer
        buttons:
          - action:
              action: perform-action
              perform_action: climate_director.clear_override
            icon: mdi:close
            name: Annuler
            show_when: [running, finished]
    show_timer_presets: false
    show_active_header: false
    expire_action: remove
    visibility:
      - condition: state
        entity: sensor.<device>_fin_de_derogation_slaapkamer
        state_not: unknown
      - condition: state
        entity: sensor.<device>_fin_de_derogation_slaapkamer
        state_not: unavailable
```

Les presets de la carte (`timer_presets`) ne fonctionnent pas ici : la carte ne
peut pas démarrer elle-même un capteur timestamp — cela figure dans la
documentation de configuration de la carte — et c'est pourquoi le bouton de
départ se trouve à côté, comme carte séparée.

Le bouton ne porte pas de `data` : `simple-timer-card` envoie le capteur
lui-même comme cible, et `climate_director.clear_override` l'accepte. C'est la
seconde façon de nommer une zone : à côté de **Zone** (`zone_id`), les deux
actions acceptent aussi **Entité** (`entity_id`) — l'interrupteur de dérogation
(`switch.*_derogation_<zone>`) ou le capteur de fin d'une zone. Une
automatisation peut donc viser ce qu'elle a déjà, sans nommer la zone. Seule une
entité de dérogation de cette intégration compte ; toute autre entité est refusée
avec un message.

Une dérogation qui tournait déjà avant l'installation de cette version n'a pas
d'heure de début dans le fichier d'état : le capteur montre toujours son heure de
fin, et seul l'anneau de progression reste au début jusqu'à l'expiration.

## Prendre la main

- **Éteindre un appareil vous-même** (sur l'appareil ou la télécommande) met la
  zone en silence. Le directeur ne le rallume pas deux secondes plus tard. La
  zone reprend dès que vous la rallumez, dès que quelqu'un rentre dans une
  maison vide, dès que tous les présents vont se coucher, ou dès le lendemain
  (après minuit).
- **Allumer un appareil à la main pour quelques heures** se fait avec
  `climate_director.set_override` (voir plus haut) : un seul appel rend la zone
  et règle l'appareil, et après la durée le directeur range lui-même. Un script
  à côté qui règle l'appareil directement ne fonctionne qu'à condition de vous
  rendre la zone avec la dérogation pendant la durée ; sans dérogation, le directeur
  recalcule son propre plan à la prochaine évaluation et éteint votre appareil.
  Un appareil avec *Démarrer cet appareil automatiquement* désactivé n'a pas
  besoin de dérogation.
- **Une pièce que vous manœuvrez toujours vous-même** : faites-en tout de même
  une zone (sinon l'intégration ignore cet appareil), choisissez l'entité
  `climate.*` de l'appareil comme capteur intérieur, et désactivez *Démarrer
  cet appareil automatiquement* sur la source.

## Évaluer une période en mode ombre

Trois capteurs rendent une période en mode ombre évaluable après coup :

- **`sensor.*_ecarts`** est le chiffre clé. Zéro signifie que le directeur est
  d'accord avec ce qui tourne à ce moment. Un pic bref est normal ; une valeur
  qui persiste est un vrai désaccord. Mettez ce capteur dans un graphique
  d'historique.
- **`sensor.*_commanderait_<entity>`** se place à côté de l'historique de
  l'entité `climate` du même nom. Deux lignes qui se suivent = le directeur a
  décidé la même chose que vos automatisations.
- **`sensor.*_source_<zone>`** et **`binary_sensor.*_<zone>_bloquee`** disent
  ensuite *pourquoi* : quelle source a été choisie, et quelle barrière a retenu une
  zone.

## Blueprints et notifications

Climate Director n'envoie aucun message lui-même. Où va une notification,
comment elle sonne et si elle peut arriver la nuit diffère d'un foyer à
l'autre. L'intégration met plutôt en place des événements et des capteurs
auxquels accrocher votre propre automatisation. Trois d'entre eux sont à ne pas
sauter :

| Blueprint | Pourquoi vous ne pouvez pas vous en passer | Lien d'import |
|---|---|---|
| **Surveillance** | signale une panne silencieuse : une zone bloquée, ou une zone tournant sur un appareil de secours plus coûteux | `https://github.com/Sarnog/ha-climate-director/blob/main/blueprints/automation/climate_director/monitoring.yaml` |
| **Préparation refusée** | vous avez appuyé sur un bouton et rien ne s'est passé ; celui-ci le signale, avec un bouton *Faites-le quand même* | `https://github.com/Sarnog/ha-climate-director/blob/main/blueprints/automation/climate_director/precondition_refused.yaml` |
| **Ce qui a été décidé** | l'outil le plus pratique pendant la configuration et en mode ombre | `https://github.com/Sarnog/ha-climate-director/blob/main/blueprints/automation/climate_director/decisions.yaml` |

L'import passe par **Réglages → Automatismes et scènes → Blueprints → Importer
un blueprint**, avec le lien ci-dessus.

> **Importer seul ne suffit pas.** Un blueprint est un modèle ; rien n'écoute
> tant que vous n'en avez pas fait une automatisation. Faites-le tout de suite
> après l'import.

Tant que personne n'écoute une demande de préparation refusée, Home Assistant
affiche un avis de réparation à ce sujet. Il disparaît de lui-même dès qu'une
automatisation repose sur cet événement.

La notification de **Ce qui a été décidé** parle par défaut en langage courant :
l'intégration construit la phrase elle-même, dans la langue de votre interface,
avec la pièce, ce qui se passe, l'appareil sous le nom que vous lui avez donné
et la raison sous forme de phrase ordinaire — par exemple *Salon : va chauffer
avec Chaudière à 23.0 °C — la pièce le demande.* Le champ *Bericht / Message*
reste un modèle : laissez-le tel quel et vous obtenez cette phrase, et si vous
écrivez votre propre texte, il est conservé. La raison elle-même reste dans les
deux cas une valeur stable pour filtrer. L'événement
`climate_director_decision` porte ces quatre champs déjà prêts — `reason_text`,
`action_text`, `source_name` et `message` — pour qu'une automatisation compose
un message lisible sans modèle ; `reason` reste le mot de filtrage et
`reason_text` est cette même raison en phrase ordinaire.

Pour n'être prévenu que lorsque quelque chose change vraiment, remplissez
*Alleen deze acties / Only these actions* dans le blueprint. L'événement porte
pour cela le champ fixe `action`, avec l'une des cinq valeurs suivantes : `heat`
(*va chauffer*), `cool` (*va refroidir*), `off` (*va s'éteindre*), `stays_off`
(*reste à l'arrêt*) ou `left_alone` (*garde son réglage*). Si vous ne choisissez
que `off`, vous recevez une notification dès qu'un appareil s'éteint, avec la
raison, et non chaque fois qu'une pièce reste à l'arrêt. Laissez ce champ vide
pour recevoir toutes les actions.

## Résoudre les problèmes

- **`binary_sensor.*_bloque`** s'allume quand une zone reste trop longtemps sur
  le même motif d'attente (15 minutes par défaut) — et rien que pour cela. Une
  unité extérieure pleine ne compte pas : elle ne se libère que lorsqu'une autre
  pièce cesse de demander, et cela peut durer des heures. Cette pièce est bel et
  bien enregistrée comme bloquée. L'attribut `unusable_entities` indique en
  outre quelles entités configurées sont illisibles — mal tapées, supprimées ou
  temporairement `unavailable`, ainsi qu'un capteur lisible qui ne donne aucun
  nombre (`no number`). Cela n'allume pas le capteur ; un avis de réparation
  arrive pour cela après cinq minutes.
- **`binary_sensor.*_<zone>_sur_appareil_de_secours`** s'allume quand une zone tourne sur
  une source qui n'était pas le premier choix, parce que le premier choix est
  injoignable. La pièce devient simplement chaude — et c'est exactement
  pourquoi, sans capteur, vous ne remarquez rien avant la facture d'énergie.
- **Les avis de réparation** sous *Réparations* montrent les erreurs
  structurelles de la configuration. Les zones saines continuent d'être
  régulées ; une zone cassée n'arrête pas l'installation.
- **Une entité illisible pendant cinq minutes** y figure également, avec la
  liste. Ce n'est pas une erreur de configuration mais de la réalité : un
  capteur à pile vide, un appareil hors réseau, ou une entité renommée. Le délai
  écarte un bref hoquet lors d'un redémarrage. Cela compte surtout pour une
  température intérieure illisible, car le directeur laisse alors un appareil en
  marche tranquille et cet appareil retient son unité extérieure sur sa tâche.
- **Un rôle demandant un mode que l'appareil ne peut exécuter** y apparaît
  aussi, après cinq minutes. Par exemple une source au rôle *chauffage et
  refroidissement* sur une unité ne signalant que `heat` et `off` : le directeur
  la saute pour le refroidissement, et de l'extérieur cela ressemble à une pièce
  sans besoin. Vérifiez le rôle sous *Configurer*, ou les `hvac_modes` de
  l'appareil sous *Outils de développement*.
- **Un appareil qui n'exécute pas sa commande** se signale au bout d'une dizaine
  de minutes. Le directeur demande la même chose depuis tout ce temps et
  l'appareil continue de signaler autre chose : l'appel est accepté et rien ne
  se passe, ou l'appareil se remet aussitôt comme avant. Vérifiez s'il est
  joignable, s'il accepte le mode, et si autre chose le remet en place — un
  programme de thermostat ou une autre automatisation. En mode ombre cet avis
  n'apparaît jamais : rien n'y est exécuté, volontairement.
- **Un état sauvegardé mis de côté** se signale lui aussi sous *Réparations*.
  Le fichier de stockage contient les demandes de préparation en cours et les appareils que
  vous avez éteints à la main. S'il est illisible, il est renommé et le
  directeur repart d'un état vide : ces demandes et extinctions sont perdues, le
  reste de votre installation non. Pour les récupérer, restaurez le fichier
  depuis une sauvegarde et rechargez l'intégration.
- **Réglages de sommeil sans capteur de sommeil** — une plage de sommeil, un réveil tardif ou une échéance sans
  capteur de sommeil ne peut jamais agir ; la notice nomme les réglages morts. Ajoutez un capteur de sommeil ou
  retirez ces réglages.
- **Une plage qui ne s'ouvre jamais** — le début et la fin coïncident ; la notice nomme la plage. Choisissez une
  autre heure de début ou de fin.
- **Une plage d'invités à moitié remplie** — une seule extrémité est remplie, donc le mode invité s'applique
  toute la journée. Remplissez les deux extrémités ou laissez la plage vide.
- **Un cover avec le mauvais état ouvert** — un cover signale `open` ; avec un autre état, il ne compte jamais
  comme ouvert. Mettez l'état d'ouverture sur `open`.
- **Un temps de détection de blocage sous le repos configuré** — la notice de blocage arrive pendant qu'un
  circuit ou une source prend son repos. Augmentez le temps de blocage ou diminuez le repos.
- **Le verrou de planning sans planning un jour de semaine** — rien ne peut démarrer ce jour-là ; la notice
  nomme les jours. Ajoutez un planning ordinaire ou désactivez le verrou de planning.
- **Une source sans démarrage automatique dans le périmètre d'une chaudière** — si *Démarrer cet appareil
  automatiquement* est désactivé et que la source se trouve dans les *Zones que cet appareil dessert aussi* d'une
  chaudière, sans que les deux soient dans un même groupe exclusif, rien ne retient la source tant que la
  chaudière tourne ; la notice nomme la source et la chaudière. Mettez-les dans un même groupe exclusif.
- **Une chaudière sous plus d'une zone sans périmètre** — une source avec *Chauffage seulement* qui figure sous deux
  zones ou plus alors que *Zones que cet appareil dessert aussi* n'est renseigné nulle part : sans périmètre, rien
  n'empêche un autre appareil de tourner à côté de la chaudière. La notice nomme l'appareil. Renseignez les zones que la
  chaudière dessert aussi.
- **Le diagnostic** (téléchargeable sur l'intégration) contient la
  configuration, le dernier instantané lu et le dernier plan. Avec ces trois
  éléments, toute décision est exactement reproductible.

Sous **Réparations**, vous pouvez rencontrer ces messages, avec ce qu'ils signifient et ce qu'il faut faire :

- **Climate Director : <count> ouverture(s) de <name> sont contournées alors qu'elles sont ouvertes**
  — vous avez contourné une ouverture alors qu'elle est réellement ouverte ;
  fermez l'ouverture ou désactivez le contournement.
- **Climate Director : <count> appareil(s) de <name> n'exécutent pas leur commande**
  — un appareil accepte l'appel mais ne change pas ; vérifiez qu'il est joignable
  et que rien ne le remet en place.
- **Climate Director : <name> a dû mettre son état sauvegardé de côté**
  — le fichier d'état était illisible et a été renommé ; les demandes et les
  reprises manuelles d'avant le redémarrage sont perdues, restaurez le fichier
  depuis une sauvegarde si vous en avez besoin.
- **Climate Director : <name> a un problème de configuration**
  — l'installation est incorrecte ; les zones correctes continuent d'être régulées,
  donc vérifiez la configuration.
- **Climate Director : <name> a des tâches manuelles**
  — une zone n'a que des sources qui ne démarrent jamais seules ; activez
  *Démarrer cet appareil automatiquement* ou confirmez le message.
- **Personne n'entend une demande de préparation refusée**
  — aucune automatisation n'écoute l'événement de refus ; importez le blueprint
  *Préparation refusée* (`precondition_refused.yaml`) et créez une automatisation.
- **Climate Director : <name> règle une saison qui exclut <count> tâche(s)**
  — la saison est réglée sur une saison où une tâche installée ne peut jamais
  tourner ; changez la saison ou la tâche.
- **Climate Director : <name> ne peut pas lire <count> entité(s)**
  — une entité configurée n'existe pas, a disparu ou ne donne pas de nombre ;
  corrigez l'entité ou remettez le capteur en place.
- **Climate Director : <name> demande un mode que <count> appareil(s) ne peuvent exécuter**
  — un rôle demande un mode que l'appareil ne déclare pas ; changez le rôle ou
  choisissez un autre appareil.

## Limites connues

- Le mode ombre existe pour que le directeur observe d'abord votre
  installation pendant quelques semaines avant d'avoir le droit de commuter
  quoi que ce soit. Jugez chaque tour d'après la période ombre : ce qui est
  prouvé dans une maison ne l'est pas encore dans la vôtre.
- Un appareil **sans circuit** peut avoir son propre temps de repos
  : le champ **Repos avant que cet appareil puisse redémarrer (secondes)**
  (`min_cycle_time` par source). Il ne se remplit pas tout seul :
  réglez-le à la main sur chaque source sans circuit.
- Un capteur intérieur par zone : toute la zone suit cette seule mesure.
- La déshumidification n'est pas une tâche propre du directeur.
- La pluie compte en oui/non : il n'y a pas de seuil.

## Cas d'utilisation

L'intégration connaît trois formes :

1. **Gaz par zone.** Chaque zone a sa propre chaudière ou son poêle à gaz comme
   source.
2. **Un multi-split.** Plusieurs zones sont reliées au même circuit de
   climatisation, avec une priorité par zone.
3. **La combinaison.** Des circuits de climatisation pour les pièces, une
   source de chaleur partagée (une chaudière, par exemple) pour le reste.

## Glossaire de l'interface

Les écrans et les boutons utilisent les mots ci-dessous. Ils sont
rassemblés ici parce que le texte ci-dessus ne les nomme pas tous
littéralement.

| Mot | Écran |
|---|---|
| Supprimer ce circuit | Circuit de climatisation |
| Supprimer ce groupe | Groupe exclusif |
| Supprimer cette source de chaleur | Source de chaleur partagée |
| Source de chaleur | Sources de chaleur partagées |
| Supprimer cette ouverture | Ouverture |
| Ouverture | Portes et fenêtres |
| Supprimer cette plage | Plage de silence |
| Supprimer cet occupant | Occupant |
| Supprimer cette source | Source |
| Supprimer ce planning | Planning |
| Supprimer cette zone | Zone |

## Langues

L'explication sous chaque champ suit la langue de votre Home Assistant.
Fournies : néerlandais, anglais, allemand, français, espagnol et arabe.

[![Offrez-moi un café sur Ko-fi](https://img.shields.io/badge/Ko--fi-Offrez--moi%20un%20café-FF5E5B?style=for-the-badge&logo=kofi&logoColor=white)](https://ko-fi.com/sarnog)
[![Sponsoriser via GitHub](https://img.shields.io/github/sponsors/sarnog?style=for-the-badge&logo=github&label=Sponsors&color=EA4AAA)](https://github.com/sponsors/sarnog)
