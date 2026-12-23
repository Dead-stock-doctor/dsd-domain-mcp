"""Settings for domain_mcp, read from the environment (see .env.example)."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    env: str = "dev"
    log_level: str = "INFO"
    inventory_url: str = "http://inventory:8002"
    simulator_url: str = "http://simulator:8004"
    memory_url: str = "http://memory:8005"


settings = Settings()
