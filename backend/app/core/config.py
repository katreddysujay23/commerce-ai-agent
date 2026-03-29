from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Commerce AI Agent"
    app_version: str = "0.1.0"
    api_prefix: str = "/api"

    clip_model_name: str = "openai/clip-vit-base-patch32"
    clip_device: str = "cpu"
    clip_local_files_only: bool = True

    catalog_path: str = "data/catalog.json"
    catalog_image_embeddings_path: str = "data/embeddings/catalog_image_embeddings.npz"
    catalog_image_faiss_index_path: str = "data/embeddings/catalog_image_faiss.index"

    openai_api_key: str | None = None
    openai_model: str = "gpt-5.4"
    openai_timeout_seconds: float = 20.0
    llm_enabled: bool = True

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


settings = Settings()