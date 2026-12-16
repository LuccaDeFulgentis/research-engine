"use client";

import { useState, FormEvent } from "react";

interface ResearchFormProps {
    onSubmit: (query: string) => Promise<void>;
    isLoading: boolean;
}

export default function ResearchForm({
    onSubmit,
    isLoading,
}: ResearchFormProps) {
    const [query, setQuery] = useState("");

    // Submit the research question
    async function handleSubmit(event: FormEvent<HTMLFormElement>) {
        event.preventDefault();

        if (query.trim().length < 3 || isLoading) return;

        await onSubmit(query.trim());
    }

    return (
        <form onSubmit={handleSubmit} className="space-y-4">
            <label
                htmlFor="query"
                className="block text-sm font-medium text-[#193e35]"
            >
                Research question
            </label>

            <textarea
                id="query"
                value={query}
                onChange={(event) => setQuery(event.target.value)}
                placeholder="Enter a biomedical research question..."
                disabled={isLoading}
                maxLength={2000}
                rows={4}
                className="w-full resize-y rounded-sm border
                           border-[#cdd6cf] bg-white p-4 text-[15px]
                           leading-relaxed placeholder:text-gray-400
                           focus:border-[#245747] focus:outline-none
                           disabled:bg-gray-50"
            />

            <div className="flex flex-wrap items-center justify-between gap-4">
                <p className="text-xs text-[#66736c]">
                    Database: PubMed
                </p>

                <button
                    type="submit"
                    disabled={isLoading || query.trim().length < 3}
                    className="rounded-sm bg-[#245747] px-5 py-2.5
                               text-sm font-medium text-white
                               transition-colors hover:bg-[#193e35]
                               disabled:cursor-not-allowed
                               disabled:opacity-50"
                >
                    {isLoading ? "Researching..." : "Search literature"}
                </button>
            </div>
        </form>
    );
}