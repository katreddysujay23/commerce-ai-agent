from app.services.image_index_service import get_image_index_service


def build_image_faiss_index() -> None:
    image_index_service = get_image_index_service()
    summary = image_index_service.build_and_persist_index()

    print(
        "Built FAISS index successfully "
        f"(total_products={summary['total_products']}, "
        f"embedding_dimension={summary['embedding_dimension']})"
    )


if __name__ == "__main__":
    build_image_faiss_index()