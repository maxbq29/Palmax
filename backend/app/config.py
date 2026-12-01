from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuración de la aplicación (variables de entorno o archivo .env)."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    DATABASE_URL: str = "mssql+pymssql://sa:Palmax#2026Dev@localhost:1433/Palmax"
    JWT_SECRET: str = "cambiar-esta-clave-en-produccion"
    JWT_EXPIRA_MINUTOS: int = 480
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"
    # Token del API SIE de Banxico para importar el tipo de cambio FIX (opcional)
    BANXICO_TOKEN: str = ""
    ARCHIVO_MAX_MB: int = 10


settings = Settings()
