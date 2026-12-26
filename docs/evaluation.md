# Évaluation de la recherche visuelle

- Catalogue : 1 000 produits (Amazon_Fashion)
- Modèle : CLIP ViT-B/32, similarité cosinus
- Requêtes : 20 images du catalogue tirées au hasard (graine 42), image requête exclue
- Pertinence : même type d'article et même public, jugement manuel par une personne

| Mesure | Résultat |
|---|---|
| Precision@1 | 0,70 |
| Precision@5 | 0,48 |

## Limites
- Petit échantillon et un seul évaluateur.
- Recall@K non calculé, faute de connaître tous les produits pertinents.
- Des résultats sont toujours renvoyés, même sans produit adapté (ex. coque de téléphone).