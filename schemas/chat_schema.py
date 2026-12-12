from pydantic import BaseModel

from schemas.analysis_schema import SourceReference


class ChatResponse(BaseModel):
    answer: str
    answer_found: bool
    language: str
    sources: list[SourceReference]