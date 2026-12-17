import os

from dotenv import load_dotenv

load_dotenv()
eval_model = os.getenv("OPENAI_MODEL", "auto")
