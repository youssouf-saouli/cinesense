<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/brand/logo-dark.png"><img src="docs/brand/logo-light.png" alt="Logo CineSense" height="64"></picture></p>

# CineSense — Avis de films par IA avec analyse de sentiment

[English](README.md) | **Français**

> Application full-stack de catalogue de films : les utilisateurs notent, commentent et ajoutent des films en favoris, et chaque avis est analysé automatiquement (NLP) pour en déduire le sentiment.

**[Ouvrir le site](https://cinesense-reviews.vercel.app)**, sans inscription : tapez un pseudo (ex. `demo`) en haut à droite puis cliquez sur *Connexion*.

La démo contient déjà 10 films, un par genre, avec des notes et des avis. Ce que les visiteurs ajoutent est temporaire : la démo revient automatiquement à son état d'origine et reste donc toujours propre.

![Capture d'écran](docs/screenshots/home-desktop-fr-dark.png)

## Fonctionnalités
- Interface sombre soignée, bascule de langue EN/FR, responsive
- Catalogue avec recherche et filtres par genre, page détail, formulaire d'ajout réservé au propriétaire
- Notes (1 à 5) avec historique, favoris, avis, signalement avec masquage automatique
- Analyse de sentiment des avis (positif / neutre / négatif) avec graphique par film
- Recommandations personnalisées et films les mieux notés
- Connexion JWT sans mot de passe (pseudo uniquement, pour la démo : elle dit qui agit, elle ne prouve pas qui vous êtes)
- Validation des entrées (XSS / injection), 75 tests pytest, dont chaque route d'écriture essayée par un inconnu et par un autre utilisateur

## Stack technique
Python 3, Flask, Flask-SQLAlchemy, SQLite, PyJWT, React 18, Vite, React Router, pytest. Optionnel : HuggingFace Transformers (DistilBERT).

### Le sentiment : mesuré, pas deviné

| Modèle | Anglais (300 phrases) | Français (1 000 avis) | Réponses « neutre » (EN / FR) |
|---|---|---|---|
| Toujours « positif » | 55 % | 48 % | 0 % |
| Liste de mots, première version | 40 % | 32 % | 56 % / 52 % |
| Liste de mots, réparée | 40 % | 35 % | 56 % / 49 % |
| **TF-IDF + régression logistique, avec négation (utilisé)** | **70 %** | **83 %** | 10 % / 10 % |

Part de bonnes réponses sur des avis de films jamais vus ; « neutre » compte comme une réponse non juste, car les données ne contiennent que du positif et du négatif. Les avis neutres n'ont donc jamais été vérifiés. Sur 28 phrases inventées avec une négation, le modèle a raison 68 % du temps : certaines lui échappent encore.

Les poids (`backend/sentiment_model.json`, 1 Mo) tournent en Python simple : pas de scikit-learn sur le serveur. Tout se refait avec `tools/train_sentiment.py`. Données : Sentiment Labelled Sentences (Kotzias et al., 2015, UCI, CC BY 4.0) et avis Allociné (T. Blard, 2020, publiés sous licence MIT). Aucun avis de ces jeux de données n'est stocké ici.

Pour DistilBERT en local (anglais seulement) : `pip install -r backend/requirements-ml.txt` et `SENTIMENT_BACKEND=transformers` dans `.env`.

## Lancer en local
- Windows : double-cliquez sur `scripts\run.bat`
- macOS / Linux : `scripts/run.sh`

Puis ouvrez http://localhost:5173. Guide pas à pas et dépannage : [INSTALL.fr.md](docs/INSTALL.fr.md).

Tests : `pip install -r backend/requirements-dev.txt && python -m pytest`

## Déploiement
`vercel.json` publie le build React en site statique et l'API Flask en fonction serverless Python sous `/api`.
La clé qui signe les jetons de connexion est créée à chaque construction du site (voir [INSTALL.fr.md](docs/INSTALL.fr.md)) : personne n'a à la copier.

La liste complète des routes de l'API est dans le [README anglais](README.md#api-endpoints) (toutes préfixées par `/api` dans le navigateur).

## Affiches & crédits

Le catalogue de démo contient 10 vrais films. Les affiches ne sont **pas stockées dans ce dépôt** : chaque film garde seulement son `poster_path` TMDB et le navigateur charge l'image directement depuis le CDN de TMDB (`https://image.tmdb.org/t/p/<taille><poster_path>`) avec un `srcset` responsive (w185–w780), un chargement différé et un visuel de remplacement généré. Aucune clé d'API n'est nécessaire pour les afficher.

Ce produit utilise l'API TMDB mais n'est ni approuvé ni certifié par TMDB. Les affiches sont © leurs studios/distributeurs respectifs et sont affichées à titre illustratif et non commercial. Les synopsis sont des résumés originaux rédigés pour ce projet.

## Auteur
**Youssouf SAOULI** - [LinkedIn](https://www.linkedin.com/in/youssouf-saouli) - [GitHub](https://github.com/youssouf-saouli)

Licence : MIT
