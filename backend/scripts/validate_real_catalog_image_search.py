from pathlib import Path

from app.services.image_search_service import get_image_search_service

SAMPLE_IMAGE_PATHS = [
    "data/product_images/sports_tshirts_001.jpg",
    "data/product_images/casual_tshirts_001.jpg",
    "data/product_images/running_shoes_001.jpg",
    "data/product_images/backpacks_001.jpg",
    "data/product_images/headphones_001.jpg",
    "data/product_images/smart_watches_001.jpg",
    "data/product_images/water_bottles_001.jpg",
]


def expected_product_id_from_path(image_path: str) -> str:
    return Path(image_path).stem


def expected_category_from_product_id(product_id: str) -> str:
    return "_".join(product_id.split("_")[:-1])


def main() -> None:
    image_search_service = get_image_search_service()

    total_queries = 0
    exact_top_1_matches = 0
    top_3_category_matches = 0

    print("Running real catalog image-search validation...\n")

    for image_path in SAMPLE_IMAGE_PATHS:
        total_queries += 1

        expected_product_id = expected_product_id_from_path(image_path)
        expected_category = expected_category_from_product_id(expected_product_id)

        results = image_search_service.search_similar_products(image_path=image_path, top_k=5)

        if not results:
            print(f"[FAIL] {image_path} -> no results returned")
            print()
            continue

        top_1_product_id = results[0].product.id
        top_3_categories = [result.product.category for result in results[:3]]

        exact_top_1 = top_1_product_id == expected_product_id
        category_in_top_3 = expected_category in top_3_categories

        if exact_top_1:
            exact_top_1_matches += 1

        if category_in_top_3:
            top_3_category_matches += 1

        print(f"Query image: {image_path}")
        print(f"Expected product id: {expected_product_id}")
        print(f"Top-1 returned id: {top_1_product_id}")
        print(f"Exact top-1 match: {exact_top_1}")
        print(f"Expected category: {expected_category}")
        print(f"Top-3 categories: {top_3_categories}")
        print("Top-5 results:")

        for result in results:
            print(
                f"  rank={result.rank} "
                f"id={result.product.id} "
                f"category={result.product.category} "
                f"score={result.similarity_score:.4f}"
            )

        print()

    print("Validation summary")
    print(f"Total queries: {total_queries}")
    print(f"Exact top-1 matches: {exact_top_1_matches}/{total_queries}")
    print(f"Expected category in top-3: {top_3_category_matches}/{total_queries}")


if __name__ == "__main__":
    main()