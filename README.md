# Recherche visuelle de produits

Module « recherche visuelle » (membre 3) du projet de recommandation multimodale.
L'utilisateur envoie une image et obtient des produits visuellement similaires.

## Architecture

- Angular (4200) ou Flutter (5000) → Spring Boot (8080)
- Spring Boot → FastAPI (8000, CLIP ViT-B/32) : embedding de 512 valeurs
- Spring Boot → PostgreSQL + pgvector (5433) : produits similaires

Catalogue : 3 998 produits de 11 catégories Amazon Reviews 2023.

## Prérequis

Python 3.14, Docker Desktop, JDK 17 ou plus, IntelliJ IDEA, Node.js,
Angular CLI, Flutter.

## Installation et préparation des données

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
docker compose up -d
python -m scripts.fetch_metadata
python -m scripts.fetch_categories
python -m scripts.download_images
python -m scripts.generate_embeddings
python -m scripts.load_database
```

## Lancement

1. API IA : `python -m uvicorn ai_service.main:app --port 8000`
2. Spring Boot : ouvrir `spring-demo/pom.xml` dans IntelliJ et lancer
   `VisualSearchApplication`.
3. Angular, dans `web-angular` : `npm install`, puis
   `ng serve --proxy-config proxy.conf.json`
4. Flutter, dans `mobile_app` : `flutter run -d chrome --web-port=5000`

## Tests et évaluation

- Python : `python -m unittest discover tests -v`
- Angular : `ng test`
- Flutter : `flutter test`
- Évaluation : `python -m scripts.build_evaluation`

Résultats et limites : `docs/evaluation.md`. API : `docs/api_contract.md`.

## Intégration dans le projet de l'équipe

- Correspondance des produits : `external_id` = `parent_asin`.
- Garder `image_embedding` séparé de l'embedding fusionné.
- Indexer le catalogue commun avec le même modèle et le même prétraitement.
- Le mot de passe de `docker-compose.yml` sert uniquement au développement local.

## Recherche textuelle (membre 4)

Après `load_database`, lancer `python -m scripts.index_texts`.
Routes Spring Boot : `GET /api/recherche?q=...&k=5` et `GET /api/comparer?id1=...&id2=...`.
La recherche porte sur les titres des produits, avec un modèle CLIP multilingue.
