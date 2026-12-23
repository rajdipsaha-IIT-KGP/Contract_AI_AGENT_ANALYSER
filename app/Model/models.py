
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class RiskLevel(str,Enum): 
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class Contract(BaseModel):
    id: Optional[str] = None

    filename: str = Field(
        ...,
        description="The name of the uploaded contract file"
    )

    original_name: str

    upload_date: str = Field(
        default_factory=lambda: datetime.now().isoformat()
    )

    text_content: str = Field(
        ...,
        description="The extracted text content from the contract file"
    )

    page_count: int
    word_count: int
    status: str = "uploaded"

class CluaseAnalysis(BaseModel):
    clause_title:str
    clause_text:str
    explanation:str
    is_standard:bool

class RiskFlag(BaseModel):
    risk_title:str
    description:str
    risk_level:RiskLevel
    recommendation:str
    clause_reference:str = ""


class AnalysisResult(BaseModel):
    id:Optional[str] = None
    contract_id:str
    analysis_date:str = Field(
        default_factory=lambda: datetime.now().isoformat()
    )
    summary:str
    contract_type:str
    key_clauses:list[CluaseAnalysis] = []
    risk_flags:list[RiskFlag] = []
    overall_risk_level:RiskLevel
    recommendations:list[str] = []

