from typing import Literal, Optional

from pydantic import BaseModel


class SourceReference(BaseModel):
    page_number: int
    line_number: int
    quote: str


class SummaryPoint(BaseModel):
    explanation: str
    sources: list[SourceReference]


class DateFinding(BaseModel):
    date: str
    explanation: str
    sources: list[SourceReference]


class AmountFinding(BaseModel):
    amount: str
    explanation: str
    sources: list[SourceReference]


class DocumentFinding(BaseModel):
    title: str
    explanation: str
    sources: list[SourceReference]


class ChecklistItem(BaseModel):
    action: str
    deadline: Optional[str]
    priority: Literal["high", "medium", "low"]
    sources: list[SourceReference]


class DocumentAnalysis(BaseModel):
    document_type: str
    language: str
    summary: list[SummaryPoint]
    important_dates: list[DateFinding]
    amounts: list[AmountFinding]
    obligations: list[DocumentFinding]
    consequences: list[DocumentFinding]
    warnings: list[DocumentFinding]
    checklist: list[ChecklistItem]