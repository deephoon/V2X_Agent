from typing import Optional
from pydantic import BaseModel


class AnalyzeRequest(BaseModel):
    scenario_id: str
    tcp_host: str = "127.0.0.1"
    tcp_port: int = 9000

class ChatRequest(BaseModel):
    message: str
    current_gemini: dict
    context: Optional[dict] = None
    tcp_host: str = "127.0.0.1"
    tcp_port: int = 9000
