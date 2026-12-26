"""Download a small sample of product metadata from Amazon Reviews 2023."""
import json
import urllib.request
from pathlib import Path

import truststore

# Verify HTTPS certificates with the operating system trust store
truststore.inject_into_ssl()

CATEGORY = "Amazon_Fashion"
URL = (
    "https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/"
    f"resolve/main/raw/meta_categories/meta_{CATEGORY}.jsonl"
)
MAX_PRODUCTS = 1000
OUTPUT_PATH = Path("data/products.jsonl")


def get_main_image(images):
    """Return the URL of the main product image, or None."""
    for image in images or []:
        if image.get("variant") == "MAIN" and image.get("large"):
            return image["large"]
    return None


def main():
    OUTPUT_PATH.parent.mkdir(exist_ok=True)
    seen_ids = set()

    # Read the remote file as a stream, one JSON object per line
    with urllib.request.urlopen(URL, timeout=60) as response, \
            OUTPUT_PATH.open("w", encoding="utf-8") as output:
        for line in response:
            item = json.loads(line)
            external_id = item.get("parent_asin")
            title = item.get("title")
            image_url = get_main_image(item.get("images"))

            # Skip incomplete or duplicate products
            if not external_id or not title or not image_url or external_id in seen_ids:
                continue

            seen_ids.add(external_id)
            product = {"external_id": external_id, "title": title, "image_url": image_url}
            output.write(json.dumps(product, ensure_ascii=False) + "\n")

            if len(seen_ids) >= MAX_PRODUCTS:
                break

    print(f"Saved {len(seen_ids)} products to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
