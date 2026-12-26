# Étape 5 : embeddings visuels et premier test de recherche

```powershell
python -m scripts.generate_embeddings
$sample = (Get-ChildItem data\images\*.jpg | Select-Object -First 1).FullName
python -m scripts.search_demo $sample
start data\search_results.html
```

- Chaque image devient un vecteur normalisé de 512 valeurs.
- La similarité cosinus compare l'image requête à tout le catalogue.
- Avec une image du catalogue, le premier résultat doit avoir un score proche de 1.
- Un score élevé n'est pas une preuve de pertinence : l'évaluation viendra plus tard.

Enregistrer le travail :

```powershell
git add ai_service scripts docs
git commit -m "feat: generate visual embeddings and search demo"
```
