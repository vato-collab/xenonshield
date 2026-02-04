from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        case_sensitive=False,
        protected_namespaces=(),
    )

    app_name: str = "XenonShield"
    environment: str = "production"
    demo_mode: bool = False
    api_v1_prefix: str = "/api"

    database_url: str = "postgresql+psycopg2://xenon:xenon@localhost:5432/xenonshield"
    allowed_origins: str = "http://localhost:3000"
    allow_credentials: bool = False

    jwt_secret: str = "change-me"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 14

    password_min_length: int = 10
    password_require_upper: bool = True
    password_require_lower: bool = True
    password_require_number: bool = True
    password_require_symbol: bool = True
    lockout_threshold: int = 5
    lockout_minutes: int = 15

    rate_limit_per_minute: int = 120
    tenant_rate_limit_per_minute: int = 240

    model_min_train_samples: int = 200
    model_refit_interval: int = 200
    model_window_size: int = 1000

    autoencoder_enabled: bool = False
    async_pipeline_enabled: bool = False

    log_json: bool = True

    otel_enabled: bool = False
    otel_service_name: str = "xenonshield-api"
    otel_exporter_otlp_endpoint: str = "http://localhost:4317"

    kafka_enabled: bool = False
    kafka_brokers: str = "localhost:9092"
    kafka_consumer_enabled: bool = False
    kafka_consumer_topic: str = "xenonshield.events"
    kafka_alerts_topic: str = "xenonshield.alerts"
    redis_url: str = "redis://localhost:6379/0"
    siem_webhook_url: str = ""
    snowflake_dsn: str = ""

    llm_summaries_enabled: bool = False
    llm_provider: str = "stub"


settings = Settings()
