from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Islamic Psyche AI"
    OPENAI_API_KEY: str
    PINECONE_API_KEY: str
    PINECONE_ENV: str = "gcp-starter"
    INDEX_NAME: str = "islamic-knowledge-base"

    class Config:
        env_file = ".env"

settings = Settings()
