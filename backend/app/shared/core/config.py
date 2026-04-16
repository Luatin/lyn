"""从环境变量 / .env 读取配置。"""
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


def _default_upload_root() -> str:
    repo_root = Path(__file__).resolve().parents[4]
    return str(repo_root / "storage" / "uploads")


def _default_threatbook_storage_state_path() -> str:
    repo_root = Path(__file__).resolve().parents[4]
    return str(repo_root / "storage" / "threatbook" / "storage_state.json")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = "postgresql+psycopg://postgres:123456@127.0.0.1:5432/antifraud"

    jwt_secret: str = "change-me-in-production-use-long-random-string"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24 * 7

    upload_root: str = Field(default_factory=_default_upload_root)
    max_upload_bytes: int = 50 * 1024 * 1024

    rag_text_chunk_soft_limit: int = 320
    rag_text_chunk_hard_limit: int = 640
    rag_text_chunk_overlap: int = 80
    rag_source_batch_size: int = 64
    rag_embedding_batch_size: int = 32
    rag_worker_poll_seconds: int = 5
    rag_embedding_provider: str = "hash"
    rag_embedding_model: str = "hash-1024"
    rag_embedding_dimensions: int = 1024
    rag_embedding_api_url: str = "https://api.openai.com/v1/embeddings"
    rag_embedding_api_key: str | None = None
    rag_embedding_timeout_seconds: int = 60
    agent_enabled: bool = True
    agent_model: str = "qwen-plus"
    agent_max_iterations: int = 10
    agent_text_rag_min_chars: int = 24
    vision_planner_max_images: int = 3
    vlm_model: str = "qwen-vl-plus"
    dashscope_api_key: str | None = None
    dashscope_base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    ocr_provider: str = "stub"
    baidu_ocr_api_key: str | None = None
    baidu_ocr_secret_key: str | None = None
    baidu_ocr_timeout_seconds: int = 20
    baidu_ocr_language_type: str = "CHN_ENG"
    baidu_ocr_detect_direction: bool = True
    baidu_ocr_vertexes_location: bool = True
    baidu_ocr_paragraph: bool = True
    baidu_ocr_probability: bool = True
    baidu_ocr_recognize_granularity: str = "big"
    baidu_ocr_char_probability: bool = False
    baidu_ocr_eng_granularity: str = "word"
    baidu_ocr_multidirectional_recognize: bool = True
    reverse_image_provider: str = "baidu"
    reverse_image_timeout_seconds: int = 20
    reverse_image_browser_timeout_ms: int = 45000
    reverse_image_browser_headless: bool = True
    reverse_image_browser_keep_open: bool = False
    reverse_image_browser_executable_path: str | None = None
    threatbook_lookup_enabled: bool = True
    threatbook_lookup_timeout_ms: int = 45000
    threatbook_lookup_headless: bool = True
    threatbook_lookup_keep_open: bool = False
    threatbook_lookup_executable_path: str | None = None
    threatbook_storage_state_path: str = Field(default_factory=_default_threatbook_storage_state_path)
    image_similarity_candidate_limit: int = 6
    image_similarity_download_timeout_seconds: int = 15
    image_similarity_download_max_bytes: int = 8 * 1024 * 1024
    image_similarity_phash_distance_threshold: int = 10
    image_similarity_dhash_distance_threshold: int = 12
    image_similarity_clip_enabled: bool = True
    image_similarity_clip_model: str = "openai/clip-vit-large-patch14"
    image_similarity_clip_device: str = "auto"
    image_similarity_clip_medium_threshold: float = 0.86
    image_similarity_clip_high_threshold: float = 0.92
    agent_timeout_seconds: int = 60

    detection_worker_poll_seconds: int = 5
    detection_background_on_submit: bool = True
    detection_llm_provider: str = "openai_compatible"
    detection_llm_model: str = "qwen3.5-flash"
    detection_llm_api_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
    detection_llm_api_key: str | None = None
    detection_llm_timeout_seconds: int = 120
    detection_llm_temperature: float = 0.15
    detection_llm_max_tokens: int = 900
    detection_llm_enable_thinking: bool = False
    detection_llm_use_structured_outputs: bool = True
    detection_retrieval_vector_top_k: int = 6
    detection_retrieval_keyword_top_k: int = 6
    detection_retrieval_black_top_k: int = 5
    detection_retrieval_white_top_k: int = 3
    detection_retrieval_hybrid_bonus: float = 0.1
    detection_fusion_rule_weight: float = 0.34
    detection_fusion_retrieval_weight: float = 0.33
    detection_fusion_llm_weight: float = 0.33
    detection_low_risk_threshold: int = 24
    detection_high_risk_threshold: int = 55
    detection_manual_review_confidence_threshold: float = 0.62
    detection_prompt_text_limit: int = 1800
    detection_history_limit_default: int = 20
    detection_history_limit_max: int = 100
    detection_text_storage_limit: int = 20000

    langsmith_tracing: bool = False
    langsmith_api_key: str | None = None
    langsmith_project: str = "lyn-agent"
    langsmith_endpoint: str | None = None
    langsmith_workspace_id: str | None = None


settings = Settings()
