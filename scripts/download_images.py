"""Download, validate and save the image of each product."""
import json
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import truststore

from ai_service.image_processor import MAX_BYTES, load_image

# Verify HTTPS certificates with the operating system trust store
truststore.inject_into_ssl()

INPUT_PATH = Path("data/products.jsonl")
OUTPUT_PATH = Path("data/products_with_images.jsonl")
FAILURES_PATH = Path("data/failed_images.txt")
IMAGE_DIR = Path("data/images")
WORKERS = 8


def download(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read(MAX_BYTES + 1)


def process(product: dict):
    """Return (product, error). Exactly one of them is None."""
    path = IMAGE_DIR / f"{product['external_id']}.jpg"
    try:
        # Skip files already downloaded, so the script can be restarted
        if not path.exists():
            image = load_image(download(product["image_url"]))
            temporary = path.with_suffix(".tmp")
            image.save(temporary, format="JPEG", quality=90)
            temporary.replace(path)
        return {**product, "image_path": path.as_posix()}, None
    except Exception as error:  # One bad image must not stop the whole run
        return None, f"{product['external_id']}: {error}"


def main():
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    with INPUT_PATH.open(encoding="utf-8") as lines:
        products = [json.loads(line) for line in lines]

    saved, failures = [], []
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        for count, (product, error) in enumerate(pool.map(process, products), 1):
            if error:
                failures.append(error)
            else:
                saved.append(product)
            if count % 100 == 0:
                print(f"{count}/{len(products)} processed")

    with OUTPUT_PATH.open("w", encoding="utf-8") as output:
        for product in saved:
            output.write(json.dumps(product, ensure_ascii=False) + "\n")
    FAILURES_PATH.write_text("\n".join(failures), encoding="utf-8")

    print(f"Valid images: {len(saved)}")
    print(f"Failed: {len(failures)} (see {FAILURES_PATH})")


if __name__ == "__main__":
    main()
