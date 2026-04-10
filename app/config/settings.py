from pydantic_settings import BaseSettings,SettingsConfigDict

class Settings(BaseSettings):
    OPEN_API_KEY: str
    MODEL: str
    EMBEDDING_MODEL:str
    LANGFUSE_SECRET_KEY: str
    LANGFUSE_PUBLIC_KEY: str
    LANGFUSE_BASE_URL: str
    
    model_config=SettingsConfigDict(
        env_file=".env",
        case_sensitive=False
    )
    
settings=Settings()