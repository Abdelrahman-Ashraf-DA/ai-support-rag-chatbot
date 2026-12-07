import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

EMBED_MODEL = "text-embedding-3-small"  # 1536 dimensions matching db/init.sql
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
