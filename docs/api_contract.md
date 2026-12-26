# API du service de recherche visuelle

Requêtes d'image : `multipart/form-data`, champ `file` (JPEG, PNG ou WEBP, 10 Mo maximum).

| Méthode | Chemin | Réponse |
|---|---|---|
| GET | `/health` | `status`, `model`, `dimension` |
| POST | `/embeddings` | `model`, `embedding` (512 nombres) |
| POST | `/search?top_k=5` | `results` : `external_id`, `title`, `similarity` |

Erreurs : 400 image illisible, 413 fichier trop gros, 415 format non supporté,
422 paramètre manquant ou invalide, 503 base indisponible (`/search`).

À l'intégration, Spring Boot appelle `/embeddings`, puis interroge pgvector.
`/search` sert à tester ce module seul.
