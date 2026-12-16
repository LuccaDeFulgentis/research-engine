# Medical Literature Intelligence Platform

A biomedical literature research engine built with hybrid search, cross-encoder reranking, and persistent LangGraph workflows.

## Contents

- [Why?](#why)
- [System Architecture](#system-architecture)
- [Installation](#installation)
- [Usage](#usage)
- [Evaluation](#evaluation)
- [Repository Structure](#repository-structure)

## Why?

I built this project to explore how AI agents can automate
medical literature research. I was particularly interested
in retrieval quality, persistent agent execution, model
fine-tuning, and evaluating the reliability of LLM-generated
research reports.

## System Architecture

<p align="center">
  <img src="assets/architecture.png" width="750" alt="System Architecture">
</p>

The platform uses asynchronous background workers, PostgreSQL-backed
job queues, and LangGraph orchestration to execute and recover stateful
research workflows.

**Technology Stack:** Python, FastAPI, LangGraph, PyTorch, PostgreSQL,
pgvector, Hugging Face, Ollama, Docker.

## Installation

### Dependencies

- Docker and Docker Compose
- Ollama
- Qwen3:4B

### Setup

Clone the repository:

```bash
git clone https://github.com/LuccaDeFulgentis/research-engine.git
cd research-engine
```

Create a `backend/.env` file:

```env
POSTGRES_USER=research
POSTGRES_PASSWORD=your_password
POSTGRES_DB=research_engine
NCBI_EMAIL=your_email
```

Ensure Ollama is running, download the inference model, and start
the backend:

```bash
ollama pull qwen3:4b
docker compose up -d --build db backend
```

Initialize the database and checkpoint tables:

```bash
docker compose exec backend alembic upgrade head
docker compose exec backend python -m agents.checkpoint
```

Ingest publications and generate embeddings:

```bash
docker compose exec backend python -m ingestion.ingest_publications
docker compose exec backend python -m retrieval.embed_publications
```

Start the background worker:

```bash
docker compose up -d worker
```

## Usage

Interactive API documentation is available at:

http://localhost:8000/docs

### API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/search` | PubMed literature search |
| GET | `/search/semantic` | Semantic literature retrieval |
| POST | `/research` | Submit asynchronous research job |
| GET | `/research/{job_id}` | Retrieve job status and report |

### Example Research Request

```json
{
    "query": "What MRI biomarkers predict Alzheimer's disease progression?",
    "limit": 5
}
```

Research jobs execute asynchronously with persistent checkpointing,
worker leases, heartbeats, and bounded retries.

Generated reports include:

- Research summary
- Evidence-backed findings
- Study limitations
- Conflicting evidence
- PubMed citations

## Evaluation

### Retrieval Performance

<p align="center">
  <img src="assets/retrieval_performance.png" width="550" alt="Retrieval Performance">
</p>

Hybrid retrieval with cross-encoder reranking improved Precision@5
by **33.3%** relative to semantic search across 10 benchmark queries.

### Cross-Encoder Fine-Tuning

<p align="center">
  <img src="assets/finetuning_performance.png" width="550" alt="Fine-Tuning Performance">
</p>

Four cross-encoder fine-tuning experiments were conducted using BEIR
NFCorpus, exploring learning rates, training duration, and negative
sampling strategies.

The pretrained model was retained after outperforming all fine-tuned
variants across 324 development queries.

### Agent Performance and Quality

<p align="center">
  <img src="assets/agent_reliability.png" width="48%" alt="Agent Reliability">
  <img src="assets/agent_quality.png" width="48%" alt="Agent Quality">
</p>

Evaluated across eight research queries, resulting in:

- 5 completed research reports
- 2 correct abstentions
- 1 inference execution failure
- 87.5% expected outcome accuracy

Five completed reports were evaluated for groundedness, relevance,
and completeness using an LLM-as-a-judge framework.

### Execution Latency

<p align="center">
  <img src="assets/agent_latency.png" width="550" alt="Execution Latency">
</p>

Average workflow latency was **83.29 seconds** across seven successful
executions, excluding failed executions and offline judge inference.

### Regression Testing

Automated regression checks compare workflow reliability, citation
validity, report quality, and latency against a versioned baseline.

```bash
docker compose exec backend python -m evaluation.evaluate_agents
docker compose exec backend python -m evaluation.aggregate_metrics
docker compose exec backend python -m evaluation.regression
```

### Limitations

- Evaluation datasets are relatively small.
- Report generation and evaluation use the same LLM.
- Citation validity measures citation membership, not factual accuracy.
- Fine-tuning results are measured on the development set.
- Local inference using Qwen3:4B limits model capacity, throughput,
  and concurrent execution
- Attempted to scale indexing to over 1 million PubMed abstracts,
  but local hardware and in-memory BM25 retrieval limited scalability.

## Repository Structure

```text
research-engine/
├── assets/             # Architecture and evaluation visualizations
├── backend/
│   ├── agents/         # LangGraph orchestration and checkpointing
│   ├── api/            # FastAPI REST endpoints
│   ├── db/             # Persistence and job management
│   ├── ingestion/      # PubMed ingestion
│   ├── retrieval/      # Hybrid retrieval and reranking
│   ├── generation/     # LLM inference and validation
│   ├── workers/        # Durable background execution
│   ├── evaluation/     # Benchmarking and regression testing
│   ├── training/       # Transformer fine-tuning
│   ├── visualization/  # Evaluation visualizations
│   ├── eval_results/   # Retrieval benchmark results
│   ├── alembic/        # Database migrations
│   ├── tests/          # Automated testing
│   └── Dockerfile
└── README.md
```