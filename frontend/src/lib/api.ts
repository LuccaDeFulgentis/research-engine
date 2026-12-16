import {
    ResearchRequest,
    ResearchJobResponse,
    ResearchStatusResponse,
} from "@/types/research";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

// Submit a new research job
export async function submitResearch(
    request: ResearchRequest
): Promise<ResearchJobResponse> {
    const response = await fetch(`${API_URL}/research`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify(request),
    });

    if (!response.ok) {
        throw new Error(`Failed to submit research: ${response.status}`);
    }

    return response.json();
}

// Retrieve the current status and report of a research job
export async function getResearchStatus(
    jobId: string
): Promise<ResearchStatusResponse> {
    const response = await fetch(`${API_URL}/research/${jobId}`, {
        cache: "no-store",
    });

    if (!response.ok) {
        throw new Error(`Failed to retrieve research: ${response.status}`);
    }

    return response.json();
}