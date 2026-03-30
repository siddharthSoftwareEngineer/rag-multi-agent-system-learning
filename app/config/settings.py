from pydantic_settings import BaseSettings,SettingsConfigDict

class Settings(BaseSettings):
    OPEN_API_KEY: str
    MODEL: str
    EMBEDDING_MODEL:str
    
    model_config=SettingsConfigDict(
        env_file=".env",
        case_sensitive=False
    )
    
settings=Settings()