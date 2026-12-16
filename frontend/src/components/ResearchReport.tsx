import {
    ResearchReport as Report,
    Finding,
} from "@/types/research";

interface ResearchReportProps {
    report: Report;
}

interface ReportSectionProps {
    title: string;
    findings: Finding[];
}

// Render findings with clickable PubMed citations
function ReportSection({ title, findings }: ReportSectionProps) {
    return (
        <section className="mt-6">
            <h3 className="mb-3 text-lg font-semibold">
                {title}
            </h3>

            {findings.length === 0 ? (
                <p className="text-sm text-gray-500">
                    None identified.
                </p>
            ) : (
                <ul className="space-y-4">
                    {findings.map((finding, index) => (
                        <li
                            key={index}
                            className="rounded-lg border border-gray-200 p-4"
                        >
                            <p className="leading-relaxed">
                                {finding.claim}
                            </p>

                            <div className="mt-3 flex flex-wrap gap-2">
                                {finding.citations.map((pmid) => (
                                    <a
                                        key={pmid}
                                        href={`https://pubmed.ncbi.nlm.nih.gov/${pmid}/`}
                                        target="_blank"
                                        rel="noopener noreferrer"
                                        className="rounded bg-blue-50 px-2 py-1
                                                   text-xs text-blue-700
                                                   hover:bg-blue-100"
                                    >
                                        PMID: {pmid}
                                    </a>
                                ))}
                            </div>
                        </li>
                    ))}
                </ul>
            )}
        </section>
    );
}

// Render the complete structured research report
export default function ResearchReport({
    report,
}: ResearchReportProps) {
    return (
        <article className="mt-6 rounded-xl border border-gray-200 bg-white p-6">
            <h2 className="mb-6 text-2xl font-bold">
                Research Report
            </h2>

            <section>
                <h3 className="mb-3 text-lg font-semibold">
                    Summary
                </h3>

                <p className="leading-relaxed text-gray-700">
                    {report.summary}
                </p>
            </section>

            <ReportSection
                title="Key Findings"
                findings={report.findings}
            />

            <ReportSection
                title="Limitations"
                findings={report.limitations}
            />

            <ReportSection
                title="Conflicting Evidence"
                findings={report.conflicting_evidence}
            />

        </article>
    );
}