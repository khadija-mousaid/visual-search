"""Add products from other Amazon categories to the existing sample."""
import json
import urllib.request
from pathlib import Path

from scripts.fetch_metadata import MAX_PRODUCTS, get_main_image

# Edit this list to match the categories chosen by the team
CATEGORIES = [
    "All_Beauty",
    "Electronics",
    "Cell_Phones_and_Accessories",
    "Home_and_Kitchen",
    "Sports_and_Outdoors",
    "Toys_and_Games",
    "Office_Products",
    "Pet_Supplies",
    "Automotive",
    "Tools_and_Home_Improvement",
]
PER_CATEGORY = 300
FIRST_CATEGORY = "Amazon_Fashion"
PATH = Path("data/products.jsonl")
BASE_URL = (
    "https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/"
    "resolve/main/raw/meta_categories/"
)


def save(products):
    """Write to a temporary file first, so an interruption loses nothing."""
    temporary = PATH.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8") as output:
        for product in products:
            output.write(json.dumps(product, ensure_ascii=False) + "\n")
    temporary.replace(PATH)


def fetch(category, seen_ids):
    found = []
    url = f"{BASE_URL}meta_{category}.jsonl"
    with urllib.request.urlopen(url, timeout=60) as response:
        for line in response:
            item = json.loads(line)
            external_id = item.get("parent_asin")
            title = item.get("title")
            image_url = get_main_image(item.get("images"))
            if not external_id or not title or not image_url or external_id in seen_ids:
                continue
            seen_ids.add(external_id)
            found.append({"external_id": external_id, "title": title,
                          "image_url": image_url, "category": category})
            if len(found) >= PER_CATEGORY:
                break
    return found


def main():
    with PATH.open(encoding="utf-8") as lines:
        products = [json.loads(line) for line in lines]
    # Products fetched earlier have no category field yet
    for product in products:
        product.setdefault("category", FIRST_CATEGORY)

    for category in CATEGORIES:
        if any(p["category"] == category for p in products):
            print(f"{category}: already present")
            continue
        try:
            found = fetch(category, {p["external_id"] for p in products})
        except Exception as error:  # Run the script again to retry
            print(f"{category}: FAILED ({error})")
            continue
        products += found
        save(products)
        print(f"{category}: {len(found)} products")

    save(products)
    print(f"Total: {len(products)} products")


if __name__ == "__main__":
    main()
