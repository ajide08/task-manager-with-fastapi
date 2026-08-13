from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional
from functools import lru_cache

class BaseConfig(BaseSettings):
    ENV_STATE: Optional[str] = None

    model_config = SettingsConfigDict(env_file='.env', extra='ignore')

class GlobalConfig(BaseConfig):
    DATABASE_URL: Optional[str]=None
    DB_FORCE_ROLL_BACK: bool = False


class DevConfig(GlobalConfig):
    model_config = SettingsConfigDict(env_prefix='DEV_')
    DB_FORCE_ROLL_BACK: bool = True
    DEBUG: bool = True

class ProdConfig(GlobalConfig):
    model_config = SettingsConfigDict(env_prefix='PROD_')
    DEBUG: bool = False

class TestConfig(GlobalConfig):
    DATABASE_URL: str = "sqlite:///./test.db"
    model_config = SettingsConfigDict(env_prefix='TEST_')
    DEBUG: bool = True

@lru_cache
def get_config(env_state:str=None):
    if env_state is None:
        env_state = 'dev'
    configs = {'dev':DevConfig, 'prod':ProdConfig, 'test':TestConfig}
    if env_state is None:
        base_config = BaseConfig()
        env_state = base_config.ENV_STATE or 'dev'
        
    return configs[env_state]()

config = get_config(BaseConfig().ENV_STATE)