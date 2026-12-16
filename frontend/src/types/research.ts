// Request sent to the research API
export interface ResearchRequest {
    query: string;
    limit: number;
}

// Response returned when a job is submitted
export interface ResearchJobResponse {
    id: string;
    status: JobStatus;
}

// Possible research job states
export type JobStatus =
    | "pending"
    | "running"
    | "completed"
    | "insufficient_evidence"
    | "failed";

// Individual research finding with PubMed citations
export interface Finding {
    claim: string;
    citations: string[];
}

// Structured research report
export interface ResearchReport {
    summary: string;
    findings: Finding[];
    limitations: Finding[];
    conflicting_evidence: Finding[];
}

// Response returned when polling a research job
export interface ResearchStatusResponse {
    id: string;
    query: string;
    status: JobStatus;
    attempts: number;
    error: string | null;
    report: ResearchReport | null;
    created_at: string;
    updated_at: string;
}