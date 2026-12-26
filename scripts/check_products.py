"""Check that the product sample is complete and has no duplicates."""
import json
from pathlib import Path

INPUT_PATH = Path("data/products.jsonl")
REQUIRED_FIELDS = ("external_id", "title", "image_url")


def main():
    with INPUT_PATH.open(encoding="utf-8") as lines:
        products = [json.loads(line) for line in lines]

    incomplete = [p for p in products if not all(p.get(f) for f in REQUIRED_FIELDS)]
    unique_ids = {p.get("external_id") for p in products}

    print(f"Products: {len(products)}")
    print(f"Incomplete: {len(incomplete)}")
    print(f"Duplicates: {len(products) - len(unique_ids)}")


if __name__ == "__main__":
    main()
