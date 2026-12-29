"""Settings for domain_mcp, read from the environment (see .env.example)."""
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

from dsd_common.secrets import load_key_vault

load_key_vault()  # D52: secrets from Azure Key Vault when AZURE_KEYVAULT_URL is set, else .env


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    env: str = "dev"
    log_level: str = "INFO"
    inventory_url: str = "http://inventory:8002"
    simulator_url: str = "http://simulator:8004"
    memory_url: str = "http://memory:8005"
    # Where get_day_context reads from (D62): "simulator" (default, reproducible) or "live" (the context service,
    # falling back to the simulator when it has no record or is down).
    context_source: Literal["simulator", "live"] = "simulator"
    context_url: str = "http://context:8003"


settings = Settings()
