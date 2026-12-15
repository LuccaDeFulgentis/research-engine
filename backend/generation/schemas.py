from pydantic import BaseModel, Field


# Individual research finding
class Finding(BaseModel):
    claim: str = Field(
        description="A conclusion supported by the provided publications."
    )
    citations: list[str] = Field(
        min_length=1,
        description="Supporting numeric PMID strings without prefixes."
    )


# Structured research report
class ResearchReport(BaseModel):
    summary: str = Field(
        description="A direct answer to the research question in 2-4 sentences. Do not repeat the question."
    )
    findings: list[Finding] = Field(
        description="Key findings supported by the retrieved publications."
    )
    limitations: list[Finding] = Field(
        description="Documented weaknesses and limitations of the evidence."
    )
    conflicting_evidence: list[Finding] = Field(
        description="Direct disagreements between studies. Return an empty list if none exist."
    )


# Assessment of retrieved evidence
class EvidenceAssessment(BaseModel):
    sufficient: bool
    reasoning: str


# Reformulated search query
class SearchQuery(BaseModel):
    query: str