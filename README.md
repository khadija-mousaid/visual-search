# Recherche visuelle de produits

Module « recherche visuelle » (membre 3) du projet de recommandation multimodale.

## Architecture

Page web → Spring Boot (8080) → FastAPI (8000, CLIP ViT-B/32) → embedding (512)
Spring Boot → PostgreSQL + pgvector (5433) → produits similaires

## Prérequis

Python 3.14, Docker Desktop, JDK 17 ou plus, IntelliJ IDEA.

## Installation et préparation des données

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
docker compose up -d
python -m scripts.fetch_metadata
python -m scripts.download_images
python -m scripts.generate_embeddings
python -m scripts.load_database
```

## Lancement

1. `python -m uvicorn ai_service.main:app --port 8000`
2. Ouvrir `spring-demo/pom.xml` dans IntelliJ et lancer `VisualSearchApplication`.
3. Ouvrir http://localhost:8080

## Tests et évaluation

```powershell
python -m unittest discover tests -v
python -m scripts.build_evaluation
```

Les résultats et leurs limites sont dans `docs/evaluation.md`.
Le contrat de l'API est dans `docs/api_contract.md`.

## Intégration dans le projet de l'équipe

- Correspondance des produits : `external_id` = `parent_asin`.
- Garder `image_embedding` séparé de l'embedding fusionné.
- Indexer le catalogue commun avec le même modèle et le même prétraitement.
- Le mot de passe de `docker-compose.yml` sert uniquement au développement local.
