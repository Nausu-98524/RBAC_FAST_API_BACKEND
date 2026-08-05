from pydantic_settings import BaseSettings
from pydantic import ConfigDict, field_validator

class Settings(BaseSettings):
    model_config = ConfigDict(env_file=".env", case_sensitive=True, extra="ignore")
    
    PROJECT_NAME: str = "ROINET Admin Backend"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = "RoinetSuperSecretKeyToEncryptTokensChangeInProduction"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 1 day
    
    # Defaults to an empty or dummy string; user will configure this in .env
    DATABASE_URL: str = "postgresql+asyncpg://localhost/roinet_db"

    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def assemble_db_url(cls, v: str) -> str:
        if not isinstance(v, str):
            return v
        v = v.strip("'\"")
        
        # Ensure it has asyncpg driver prefix
        if v.startswith("postgresql://"):
            v = v.replace("postgresql://", "postgresql+asyncpg://", 1)
            
        from urllib.parse import urlparse, parse_qsl, urlencode, urlunparse
        parsed = urlparse(v)
        if parsed.query:
            qsl = parse_qsl(parsed.query)
            new_qsl = []
            for k, val in qsl:
                if k == "sslmode":
                    new_qsl.append(("ssl", val))
                elif k == "channel_binding":
                    # skip channel_binding as asyncpg does not support it
                    continue
                else:
                    new_qsl.append((k, val))
            
            new_query = urlencode(new_qsl)
            parsed = parsed._replace(query=new_query)
            v = urlunparse(parsed)
            
        return v

settings = Settings()
