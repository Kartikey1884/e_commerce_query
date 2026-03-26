import os
import random
from dataclasses import dataclass
from enum import Enum
from pathlib import Path


class ModelProvider(str, Enum):
    GROQ = "groq"


@dataclass
class ModelConfig:
    name: str
    provider: ModelProvider
    temperature: float


LLAMA_3_3_70B = ModelConfig(
    name="llama-3.3-70b-versatile",
    provider=ModelProvider.GROQ,
    temperature=0.0,
)


class Config:
    SEED = 42
    MODEL = LLAMA_3_3_70B

    # -------------------------
    # GROQ API KEY
    # -------------------------
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    if not GROQ_API_KEY:
       raise ValueError("GROQ_API_KEY not found. Please set it in your .env file.")

    # -------------------------
    # DATABASE CONFIG
    # -------------------------

    DB_HOST = "localhost"
    DB_PORT = 5432
    DB_NAME = "e_commerce"
    DB_USER = "kartikey"
    DB_PASSWORD = "Kartikey@123"

    APP_HOME = Path(__file__).resolve().parent.parent
    DATA_DIR = APP_HOME / "data"


def seed_everything(seed: int = Config.SEED):
    random.seed(seed)