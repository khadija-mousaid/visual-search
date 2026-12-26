# Étape 3 : échantillon de produits

Depuis le dossier `visual-search`, environnement `.venv` activé :

```powershell
python -m pip install truststore
python scripts\fetch_metadata.py
python scripts\check_products.py
```

Résultat attendu : 1000 produits, 0 incomplet, 0 doublon.

Ensuite, enregistrer le travail :

```powershell
pip freeze | Select-String "^(torch|sentence-transformers|pillow|truststore)==" | ForEach-Object { $_.Line } | Set-Content requirements.txt -Encoding ascii
git add scripts docs requirements.txt
git commit -m "feat: fetch product metadata sample"
```

Le dossier `data/` reste hors de Git.
