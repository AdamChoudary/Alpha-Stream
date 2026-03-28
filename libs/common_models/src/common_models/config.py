from pydantic_settings import BaseSettings, SettingsConfigDict

class AppConfig(BaseSettings):
    """Centralized strongly-typed Environment Configurations"""
    binance_ws_url: str = "wss://stream.binance.com:9443/ws/btcusdt@trade"
    dapr_pubsub_name: str = "pubsub"
    dapr_statestore_name: str = "statestore"
    kafka_broker: str = "kafka.default.svc.cluster.local:9092"
    openai_api_key: str = "mock-key-for-local-testing"
    mongo_uri: str = "mongodb://mongo:27017"
    mongo_db_name: str = "alphastream"
    
    # Allows reading from a .env file locally
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

# Instantiated globally for performance
settings = AppConfig()
