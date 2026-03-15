# Sales & Stock Dashboard (Real-Time)

## 1. Vue d'ensemble
Ce projet est un tableau de bord de gestion des ventes et du stock avec mise a jour en temps reel.

Objectif principal:
- Centraliser le suivi des produits en stock
- Enregistrer les ventes
- Calculer des indicateurs (KPI)
- Afficher automatiquement les changements sans recharger la page

Le systeme est compose de:
- Un frontend web (interface utilisateur)
- Un backend API (logique metier)
- Une base de donnees relationnelle
- Un canal temps reel (WebSocket)

## 2. Comment le projet fonctionne (sans detail de code)
Le flux metier est le suivant:
1. L'utilisateur interagit avec l'interface web.
2. L'interface envoie des requetes au backend (operations stock, ventes, KPI).
3. Le backend valide la demande et applique les regles metier.
4. Le backend lit/ecrit dans la base de donnees via une couche dediee.
5. Apres une action importante (ex: vente ajoutee, stock modifie), un evenement interne est publie.
6. Le module temps reel diffuse la mise a jour a tous les clients connectes.
7. Le tableau de bord se met a jour automatiquement.

Resultat: une experience "live" avec une architecture claire et maintenable.

## 3. Architecture choisie
Le projet utilise principalement une **architecture en couches (Layered Architecture)**.

Couches logiques:
- Presentation: interface web
- API/Application: points d'entree REST et WebSocket
- Metier: regles de gestion (stock, ventes, KPI)
- Acces aux donnees: communication avec la BD
- Evenements/Temps reel: diffusion des changements

### Architecture combinee
Ce n'est pas seulement une architecture en couches pure. Le projet combine:
- **Layered Architecture** pour la clarte et la separation des responsabilites
- **Evenementiel (Event-Driven) local** pour les notifications temps reel
- **Style client-serveur** (frontend separé du backend)

Donc, on a une architecture **hybride**: couchee + evenementielle.

## 4. Patron architectural: MVC, MVP ou autre?
Le patron architectural dominant ici est:
- **Layered Architecture (N-tiers)**, et non MVC/MVP strict

Pourquoi ce n'est pas un MVC strict:
- La vue est une application frontend separee
- Le backend expose surtout des API et des evenements
- Le "Controller" MVC classique est remplace par des routes API et des services metier

Pourquoi ce n'est pas un MVP strict:
- Il n'y a pas de Presenter central dans le frontend pour toute l'orchestration
- La structure globale est orientee API + services + diffusion realtime

Conclusion:
- On peut dire que le projet est **API-centric, couche, et temps reel**, plutot que MVC/MVP pur.

## 5. Patterns de conception utilises
### 5.1 Repository
Role:
- Isoler l'acces a la base de donnees dans des composants dedies

Pourquoi l'utiliser:
- Evite de melanger SQL et regles metier
- Facilite les tests et les evolutions de persistence
- Rend la logique metier plus lisible

### 5.2 Service Layer
Role:
- Regrouper la logique metier (validations, regles, enchainements)

Pourquoi l'utiliser:
- Point unique pour les regles de gestion
- Meilleure cohesion fonctionnelle
- Evite de surcharger la couche API

### 5.3 Observer (Event Bus)
Role:
- Decoupler l'emission d'un evenement et ses reactions

Pourquoi l'utiliser:
- Le metier publie des evenements sans connaitre les consommateurs
- Le temps reel peut evoluer sans casser le metier
- Bon support du comportement reactif

### 5.4 Dependency Injection (au niveau assemblage)
Role:
- Fournir explicitement les dependances entre composants

Pourquoi l'utiliser:
- Reduction du couplage
- Composants plus testables
- Composition plus propre et explicite

### 5.5 Singleton (Event Bus)
Role:
- Avoir un point unique de diffusion des evenements internes

Pourquoi l'utiliser:
- Coordination simple des publications/abonnements
- Etat partage controle pour la messagerie interne

## 6. Pourquoi cette architecture est adaptee a ce projet
Cette architecture est pertinente parce que le projet doit:
- Gerer des operations CRUD (stock/ventes)
- Produire des KPI metier
- Pousser des mises a jour en direct
- Rester simple a maintenir dans un contexte academique/projet equipe

Points forts concrets:
- Lisibilite: chaque couche a un role clair
- Evolutivite: nouvelles fonctionnalites ajoutees sans tout casser
- Testabilite: logique metier separee de la persistence et du transport
- Reutilisabilite: la logique metier est independante de l'UI

## 7. Comparaison rapide avec d'autres architectures
### 7.1 VS MVC classique
- MVC est excellent pour applications server-rendered
- Ici, frontend et backend sont separes, donc architecture API + couches est plus naturelle
- Le modele couche convient mieux a un backend orienté services

### 7.2 VS MVP
- MVP est surtout centré UI/Presenter
- Le besoin principal ici est backend metier + temps reel + persistance
- MVP apporte moins de valeur structurelle sur ce type de backend

### 7.3 VS Pipe-and-Filter
- Pipe-and-Filter est ideal pour traitements sequentiels (ETL, data pipeline)
- Moins adapte a une application transactionnelle interactive (CRUD + realtime)

### 7.4 VS Microservices
- Microservices apportent scalabilite organisationnelle, mais complexite importante
- Pour ce scope, un monolithe structure en couches est plus efficace et plus rapide a maintenir

### 7.5 VS Architecture Hexagonale (Ports/Adapters)
- Hexagonale offre une excellente isolation domaine/infrastructure
- Plus exigeante en abstraction pour un projet de taille moderee
- L'architecture actuelle est un bon compromis simplicite/qualite

## 8. Techniques et pratiques utilisees
- API REST pour les operations metier
- WebSocket pour le temps reel
- Separation des responsabilites par couches
- Evenements internes pour decouplage
- Injection de dependances pour modularite
- Structuration orientee maintenance et extension

## 9. Resume final (pour rapport)
Ce projet repose sur une architecture en couches combinee a un mecanisme evenementiel interne pour supporter le temps reel. Le choix n'est pas un MVC/MVP strict, mais une approche API-centrique orientee services metier. Les patterns Repository, Service Layer, Observer, Dependency Injection et Singleton ont ete utilises pour reduire le couplage, clarifier les responsabilites, faciliter l'evolution et garder une base propre pour les futures extensions.
