from pydantic_settings import BaseSettings, SettingsConfigDict


# env variables
class Settings(BaseSettings):
    app_name: str
    app_env: str
    debug: bool
    cors_origins: str
    database_url: str

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    def getCorsOrigins(self):
        adresses = self.cors_origins.split(",")
        origins = []
        for address in adresses:
            origins.append(address.strip())
        return origins


settings = Settings()
