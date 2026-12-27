# Évaluation de la recherche visuelle

## Protocole

- Modèle : CLIP ViT-B/32 sans entraînement supplémentaire, similarité cosinus
- 20 images du catalogue tirées au hasard (graine 42), image requête exclue
- Recherche dans toutes les catégories
- Pertinence : même type d'article et même public, jugement manuel par une personne

## Résultats

| Catalogue | Produits | Precision@1 | Precision@5 |
|---|---|---|---|
| Amazon_Fashion seul | 1 000 | 0,70 | 0,48 |
| 11 catégories | 3 998 | 0,70 | 0,49 |

Les deux séries utilisent des requêtes différentes : elles ne permettent pas
de conclure qu'un catalogue donne de meilleurs résultats que l'autre.

## Limites

- Petit échantillon et un seul évaluateur.
- Recall@K non calculé, faute de connaître tous les produits pertinents.
- Des résultats sont toujours renvoyés, même sans produit adapté.
- Des objets d'apparence proche peuvent être d'un autre type
  (ex. : une montre et un protecteur de montre connectée).
