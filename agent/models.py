import os

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()
model = init_chat_model(
    model=os.getenv("OPENAI_MODEL", "auto"),
    model_provider="openai",
)
