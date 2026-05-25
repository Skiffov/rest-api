from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    mongo_url: str = "mongodb://mongo_admin:password@localhost:27017"
    mongo_db_name: str = "books"


settings = Settings()