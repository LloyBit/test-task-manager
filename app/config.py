from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    redis_db_url: str = "redis://127.0.0.1:6379/0"
    
    postgres_db_name: str = "db_tasks"
    postgres_db_url: str = "postgresql://postgres:admin@localhost:5432/db_tasks"
    admin_postgres_db_url: str = "postgresql://postgres:admin@localhost:5432/postgres"

    host: str = "127.0.0.1"
    
    model_config = SettingsConfigDict(env_file=".env")
        
settings = Settings()

