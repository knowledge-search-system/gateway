from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="GATEWAY_", env_file=".env", extra="ignore")

    http_port: int = 8082
    document_processor_grpc_addr: str = "document-processor:9091"
    search_engine_grpc_addr: str = "search-engine:9090"
    ml_service_base_url: str = "http://ml-service:8083"
    upstream_timeout_seconds: float = 30.0
    grpc_max_message_bytes: int = 26214400
    log_level: str = "info"
