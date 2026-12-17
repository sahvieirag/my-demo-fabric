from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="")

    revision: str = "local"
    service_name: str = "my-scion-fabric-serving"


settings = Settings()
