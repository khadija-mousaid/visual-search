# Étape 4 : téléchargement et validation des images

Depuis le dossier `visual-search`, environnement `.venv` activé :

```powershell
python -m unittest discover tests -v
python -m scripts.download_images
```

- `ai_service/image_processor.py` vérifie le format, la taille et l'intégrité, puis convertit en RGB.
- `scripts/download_images.py` télécharge 8 images en parallèle. On peut le relancer sans retélécharger les images déjà présentes.
- Le redimensionnement propre à CLIP sera fait par le modèle à l'étape 5.

Résultat attendu : 5 tests `OK`, puis un nombre d'images valides proche de 1000.

Enregistrer le travail :

```powershell
git add ai_service scripts tests docs
git commit -m "feat: download and validate product images"
```
