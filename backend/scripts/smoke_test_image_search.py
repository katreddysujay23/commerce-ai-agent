from pathlib import Path

from app.services.image_search_service import get_image_search_service

TEST_IMAGE_PATH = Path("data/product_images/sports_tshirts_001.jpg")


def main() -> None:
    image_search_service = get_image_search_service()
    results = image_search_service.search_similar_products(TEST_IMAGE_PATH, top_k=5)

    print(f"Query image: {TEST_IMAGE_PATH}")
    print("Top matches:")

    for result in results:
        print(
            f"rank={result.rank} "
            f"id={result.product.id} "
            f"title={result.product.title} "
            f"score={result.similarity_score:.4f}"
        )


if __name__ == "__main__":
    main()