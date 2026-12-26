# Étape 6 : PostgreSQL et pgvector

Ouvrir Docker Desktop, puis depuis `visual-search` :

```powershell
docker compose up -d
python -m pip install "psycopg[binary]" pgvector
python -m scripts.load_database
$sample = (Get-ChildItem data\images\*.jpg | Select-Object -First 1).FullName
python -m scripts.search_db $sample
```
