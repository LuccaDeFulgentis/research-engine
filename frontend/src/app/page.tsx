"use client";

import { useState, useEffect } from "react";
import ResearchForm from "@/components/ResearchForm";
import ResearchStatus from "@/components/ResearchStatus";
import { submitResearch, getResearchStatus } from "@/lib/api";
import { ResearchStatusResponse } from "@/types/research";
import ResearchReport from "@/components/ResearchReport";

export default function Home() {
    const [jobId, setJobId] = useState<string | null>(null);
    const [job, setJob] = useState<ResearchStatusResponse | null>(null);
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    // Submit a new research job
    async function handleResearch(query: string) {
        setIsLoading(true);
        setError(null);
        setJob(null);
        setJobId(null);

        try {
            const response = await submitResearch({
                query,
                limit: 5,
            });

            setJobId(response.id);
        } catch (error) {
            setError(
                error instanceof Error
                    ? error.message
                    : "Failed to submit research."
            );

            setIsLoading(false);
        }
    }

    // Poll the backend until the job reaches a terminal state
    useEffect(() => {
        if (!jobId) return;

        let cancelled = false;
        let timeout: ReturnType<typeof setTimeout>;

        async function pollStatus() {
            try {
                const response = await getResearchStatus(jobId!);

                if (cancelled) return;

                setJob(response);

                const isTerminal = [
                    "completed",
                    "failed",
                    "insufficient_evidence",
                ].includes(response.status);

                if (isTerminal) {
                    setIsLoading(false);
                    return;
                }

                timeout = setTimeout(pollStatus, 2000);
            } catch (error) {
                if (cancelled) return;

                setError(
                    error instanceof Error
                        ? error.message
                        : "Failed to retrieve job status."
                );

                setIsLoading(false);
            }
        }

        pollStatus();

        // Stop polling when the component unmounts or the job changes
        return () => {
            cancelled = true;
            clearTimeout(timeout);
        };
    }, [jobId]);

    return (
    <div className="flex min-h-screen flex-col bg-[#f7f8f6]">
        <header className="bg-[#193e35] text-white">
            <div className="mx-auto flex max-w-5xl flex-wrap
                            items-center justify-between gap-2
                            px-6 py-5">
                <h1 className="text-xl font-semibold tracking-tight">
                    Research Engine
                </h1>

                <span className="text-xs text-[#c2d5cc]">
                    Biomedical Literature
                </span>
            </div>
        </header>

        <main className="mx-auto w-full max-w-4xl flex-1 px-6 py-12">
            <section className="mb-8">
                <h2 className="text-2xl font-semibold text-[#193e35]">
                    Literature search
                </h2>

                <p className="mt-2 text-sm leading-relaxed text-[#66736c]">
                    Retrieve and synthesize biomedical literature
                    from indexed PubMed publications.
                </p>
            </section>

            <ResearchForm
                onSubmit={handleResearch}
                isLoading={isLoading}
            />

            {error && (
                <p className="mt-6 border-l-2 border-red-600
                              pl-3 text-sm text-red-700">
                    {error}
                </p>
            )}

            {job && (
                <div className="mt-10 border-t border-[#d5ded7] pt-6">
                    <ResearchStatus job={job} />

                    {job.status === "completed" && job.report && (
                        <ResearchReport report={job.report} />
                    )}
                </div>
            )}
        </main>

        <footer className="border-t border-[#d5ded7]">
            <div className="mx-auto flex max-w-5xl flex-wrap
                            justify-between gap-2 px-6 py-5
                            text-xs text-[#66736c]">
                <span>Research Engine</span>
                <span>Biomedical literature research tool</span>
            </div>
         </footer>
    </div>
    );
}