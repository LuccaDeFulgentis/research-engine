import { ResearchStatusResponse } from "@/types/research";

interface ResearchStatusProps {
    job: ResearchStatusResponse;
}

const statusLabels = {
    pending: "Waiting for worker",
    running: "Analyzing literature",
    completed: "Research completed",
    insufficient_evidence: "Insufficient evidence",
    failed: "Research failed",
};

export default function ResearchStatus({ job }: ResearchStatusProps) {
    const isActive = job.status === "pending" || job.status === "running";

    return (
        <section className="mt-6 rounded-xl border border-gray-200 bg-white p-6">
            <div className="flex items-center gap-3">
                {isActive && (
                    <div className="h-5 w-5 animate-spin rounded-full
                                    border-2 border-blue-600 border-t-transparent" />
                )}

                <h2 className="font-semibold">
                    {statusLabels[job.status]}
                </h2>
            </div>

            <p className="mt-3 text-sm text-gray-500">
                Job ID: {job.id}
            </p>

            <p className="text-sm text-gray-500">
                Attempts: {job.attempts}
            </p>

            {isActive && (
                <p className="mt-4 text-sm text-gray-600">
                    Retrieving and analyzing biomedical literature.
                    This may take a few minutes.
                </p>
            )}

            {job.error && !isActive && (
                <p className="mt-4 text-sm text-gray-600">
                    {job.error}
                </p>
            )}
        </section>
    );
}