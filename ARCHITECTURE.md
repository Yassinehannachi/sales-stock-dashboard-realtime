# Vue d'ensemble de l'architecture

## Nom recommandé de l'architecture

Pour le rapport, tu peux présenter ce projet comme une :

**Architecture en couches avec les patterns Repository, Observer et Injection de dépendances**

Ce nom est correct parce que :

1. Le projet est séparé en couches claires.
2. Les accès à la base sont isolés dans des composants dédiés.
3. Les mises à jour en temps réel passent par des événements.
4. Les dépendances principales sont préparées au démarrage dans `backend/app.py`.

## Les couches du projet

### 1. Couche présentation
- Dossier : `frontend/`
- Contenu : `index.html`, `css/style.css`, `js/main.js`
- Rôle : afficher le tableau de bord, gérer les actions de l'utilisateur, envoyer les requêtes au backend et recevoir les mises à jour en direct.

### 2. Couche API
- Fichier principal : `backend/app.py`
- Rôle : recevoir les requêtes HTTP, appeler les traitements nécessaires et renvoyer les réponses JSON.

### 3. Couche métier
- Dossier : `backend/services/`
- Fichiers : `stock_service.py`, `sales_service.py`, `kpi_service.py`
- Rôle : appliquer les règles métier, valider les données et coordonner les opérations.

### 4. Couche accès aux données
- Dossier : `backend/repositories/`
- Fichiers : `stock_repository.py`, `sale_repository.py`
- Rôle : lire, ajouter, modifier et supprimer les données dans la base.

### 5. Couche infrastructure
- Fichiers : `backend/models/database.py`, `backend/events/event_bus.py`, `backend/sockets/realtime.py`
- Rôle : gérer la connexion SQLite, distribuer les événements et envoyer les notifications temps réel.

Dans les diagrammes UML du rapport, on peut supposer que la base de données est distante sur un serveur séparé. Cela rend le schéma de déploiement plus professionnel et plus proche d'une architecture réelle en production.

## Les patterns intégrés

### 1. Repository
- Rôle : séparer les requêtes SQL du reste de l'application.
- Où : `backend/repositories/stock_repository.py` et `backend/repositories/sale_repository.py`
- Intérêt : le code métier reste plus propre et plus simple à tester.

### 2. Observer
- Rôle : lorsqu'une action importante se produit, le système envoie un événement que d'autres composants peuvent écouter.
- Où : `backend/events/event_bus.py` et `backend/sockets/realtime.py`
- Exemples d'événements : création d'une vente, mise à jour du stock.
- Intérêt : le code métier n'est pas mélangé avec le code de diffusion temps réel.

### 3. Injection de dépendances
- Rôle : créer les composants une seule fois au démarrage puis les transmettre aux services.
- Où : `backend/app.py`
- Intérêt : réduire le couplage entre les parties du système.

## Pourquoi cette architecture est adaptée

Cette solution est plus logique qu'un MVC strict, car :

1. L'interface utilisateur est séparée dans le frontend.
2. Le backend agit surtout comme une API.
3. Les règles métier sont regroupées dans les services.
4. Les notifications en direct fonctionnent de manière indépendante grâce aux événements.

## Explication simple des flux principaux

### Flux : enregistrer une vente
1. L'utilisateur remplit le formulaire de vente.
2. Le frontend envoie la demande au backend.
3. La couche API transmet la demande au service de vente.
4. Le service vérifie les données et la quantité disponible en stock.
5. Le système diminue le stock et enregistre la vente.
6. Un événement est envoyé.
7. Le module temps réel informe tous les clients connectés.

### Flux : mettre à jour le stock
1. L'utilisateur modifie une quantité de stock.
2. Le frontend envoie la demande au backend.
3. La couche API appelle le service de stock.
4. Le service valide les données.
5. Le dépôt de données met à jour la base.
6. Un événement de mise à jour est diffusé.
7. Les clients reçoivent l'information en direct.

## Diagrammes UML

Les diagrammes ont été simplifiés pour être plus faciles à comprendre, avec des libellés en français et des noms métiers au lieu de noms techniques compliqués.

Les fichiers prêts à rendre se trouvent dans le dossier `uml/`.

### 1. Diagramme de composants

Ce diagramme montre les grandes parties du système et leurs relations.

Fichier : `uml/component-diagram.puml`

Lecture du diagramme :

1. L'utilisateur passe par l'interface web.
2. L'interface communique avec l'API backend.
3. L'API appelle les services métier.
4. Les services utilisent les dépôts de données.
5. Les événements permettent d'informer le module temps réel.

### 2. Diagramme de cas d'utilisation

Ce diagramme montre ce que l'utilisateur peut faire dans le système.

Fichier : `uml/use-case-diagram.puml`

Lecture du diagramme :

1. Consulter le tableau de bord.
2. Voir le stock.
3. Ajouter ou modifier le stock.
4. Supprimer un produit.
5. Consulter l'historique des ventes.
6. Enregistrer une vente.
7. Recevoir les mises à jour en temps réel.

### 3. Diagramme de déploiement

Ce diagramme montre où tourne chaque partie du système.

Fichier : `uml/deployment-diagram.puml`

Lecture du diagramme :

1. Le navigateur exécute l'interface web.
2. Le serveur Flask exécute l'API et le temps réel.
3. La base de données est placée sur un serveur séparé.
4. Le serveur applicatif communique avec la base distante pour lire et enregistrer les données.

### 4. Diagramme de classes

Ce diagramme est le plus important pour prouver l'utilisation des patterns.

Fichier : `uml/class-diagram.puml`

Lecture du diagramme :

1. L'application appelle les services.
2. Les services utilisent les dépôts pour accéder aux données.
3. Les services envoient des événements.
4. Le module temps réel écoute ces événements.

## Diagrammes à rendre en priorité

Si tu dois choisir, rends dans cet ordre :

1. Diagramme de classes
2. Diagramme de composants
3. Diagramme de cas d'utilisation
4. Diagramme de déploiement

## Texte court pour le rapport

Tu peux utiliser ce texte directement :

> Ce projet utilise une architecture en couches afin de séparer l'interface, la logique métier, l'accès aux données et les aspects techniques comme la base de données et la communication en temps réel. Trois patterns ont été intégrés : Repository pour isoler l'accès aux données, Observer pour diffuser les mises à jour en direct, et Injection de dépendances pour connecter proprement les composants au démarrage de l'application. Cette organisation rend le système plus clair, plus maintenable et plus facile à expliquer.
