"""Build an HTML page to judge search results and compute Precision@K."""
import html
import json
import random
from pathlib import Path

import numpy as np

CATALOG_PATH = Path("data/products_with_images.jsonl")
EMBEDDINGS_PATH = Path("embeddings/image_embeddings.npz")
OUTPUT_PATH = Path("data/evaluation.html")
QUERY_COUNT = 20
TOP_K = 5
SEED = 42  # Same queries at every run

SCRIPT = """
const boxes = [...document.querySelectorAll('input')];
const queries = [...document.querySelectorAll('section')];
const KEY = 'visual-search-evaluation-multi';

function update() {
  let first = 0, total = 0;
  for (const query of queries) {
    const checked = [...query.querySelectorAll('input')].map(box => box.checked);
    const relevant = checked.filter(Boolean).length;
    query.querySelector('b').textContent = relevant + '/' + checked.length;
    total += relevant;
    first += checked[0] ? 1 : 0;
  }
  document.querySelector('#score').textContent =
    'Precision@1 = ' + (first / queries.length).toFixed(2) +
    ' | Precision@5 = ' + (total / boxes.length).toFixed(2);
  try { localStorage.setItem(KEY, JSON.stringify(boxes.map(b => b.checked))); } catch (e) {}
}

try {
  const saved = JSON.parse(localStorage.getItem(KEY) || '[]');
  boxes.forEach((box, i) => box.checked = !!saved[i]);
} catch (e) {}
boxes.forEach(box => box.addEventListener('change', update));
update();
"""


def card(product, extra):
    name = Path(product["image_path"]).name
    return (f'<figure><img src="images/{name}" width="180">'
            f"<figcaption>{html.escape(product['title'][:70])}<br>{extra}"
            "</figcaption></figure>")


def main():
    with CATALOG_PATH.open(encoding="utf-8") as lines:
        catalog = {p["external_id"]: p for p in map(json.loads, lines)}
    index = np.load(EMBEDDINGS_PATH)
    ids, vectors = index["external_ids"], index["vectors"]

    queries = random.Random(SEED).sample(range(len(ids)), QUERY_COUNT)
    sections = []
    for number, q in enumerate(queries, 1):
        scores = vectors @ vectors[q]
        scores[q] = -np.inf  # The query must not count as its own result
        best = np.argsort(scores)[::-1][:TOP_K]

        cards = [card(catalog[str(ids[q])], "<strong>REQUÊTE</strong>")]
        cards += [
            card(catalog[str(ids[i])],
                 f'{scores[i]:.3f} <label><input type="checkbox"> pertinent</label>')
            for i in best
        ]
        sections.append(f"<section><h3>Requête {number} : <b></b></h3>"
                        f"{''.join(cards)}</section>")

    OUTPUT_PATH.write_text(
        '<!doctype html><meta charset="utf-8"><style>'
        "body{font-family:sans-serif}"
        "figure{display:inline-block;width:180px;vertical-align:top;margin:6px}"
        "img{height:180px;object-fit:contain}"
        "#score{position:sticky;top:0;background:#222;color:#fff;padding:10px}"
        "</style><h2 id='score'></h2>"
        + "".join(sections) + f"<script>{SCRIPT}</script>",
        encoding="utf-8",
    )
    print(f"Open {OUTPUT_PATH} ({QUERY_COUNT} queries, top {TOP_K})")


if __name__ == "__main__":
    main()
