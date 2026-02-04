# Research Cell

> *"The Cell does not exist. But if it did, it would be operational."*

An autonomous multi-agent research system that gathers intelligence, synthesizes findings, and produces professional briefings.

## Overview

Research Cell is a team of AI operatives that work together to research broad topics and produce structured intelligence briefs. The system uses Claude as its foundation, with specialized agents handling different aspects of the research workflow.

### Operatives

| Codename | Role | Responsibility |
|----------|------|----------------|
| **HANDLER** | Orchestrator | Coordinates all operations |
| **INTAKE** | Scoping | Defines research parameters |
| **SCOUT** | Researcher | Gathers intelligence (parallel deployment) |
| **ANALYST** | Synthesizer | Connects findings into narrative |
| **VERIFIER** | Fact Checker | Validates claims (veto authority) |
| **ARCHIVIST** | Curator | Organizes and formats sources |
| **REDACTOR** | Editor | Applies house style |
| **SENTINEL** | QA | Final quality review |

### Classification Tiers

- **FLASH** - Quick 5-10 minute brief (2 scouts)
- **PRIORITY** - Standard 20-30 minute research (4 scouts)
- **DEEP COVER** - Comprehensive 60+ minute analysis (6 scouts)

## Features

- Real-time WebSocket communication with progress updates
- Parallel research with multiple scout angles
- Fact-checking with zero tolerance for fabrication
- PDF and HTML export with professional styling
- Topic-organized archive of past briefs
- Full-text search across all content
- Docker and Kubernetes deployment support

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 20+
- Anthropic API key

### Local Development

```bash
# Clone the repository
git clone https://github.com/tom-jordan23/research-cell.git
cd research-cell

# Install dependencies
make install

# Configure environment
cp backend/.env.example backend/.env
# Edit backend/.env and add your ANTHROPIC_API_KEY

# Start development servers
make dev
```

Access the application:
- **Terminal**: http://localhost:5173
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

### Docker Deployment

```bash
# Build images
make docker-build

# Start containers (set API key in .env first)
make docker-up
```

Access at http://localhost:3000

### Kubernetes Deployment

```bash
# Using kustomize
kubectl apply -k k8s/

# Or using Helm
helm install research-cell ./helm/research-cell \
  --set secrets.anthropicApiKey=YOUR_KEY \
  --namespace research-cell \
  --create-namespace
```

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     SECURE TERMINAL (React)                      │
│                   Console │ Archive │ Vault                      │
└───────────────────────────┬─────────────────────────────────────┘
                            │ WebSocket / REST
┌───────────────────────────┴─────────────────────────────────────┐
│                    COMMAND CENTER (FastAPI)                      │
│              /api/research │ /api/briefs │ /ws/chat             │
└───────────────────────────┬─────────────────────────────────────┘
                            │
┌───────────────────────────┴─────────────────────────────────────┐
│                      FIELD OPERATIVES                            │
│                                                                  │
│   HANDLER ──► INTAKE ──► SCOUTS ──► ANALYST ──► VERIFIER        │
│                  │          │                       │            │
│                  │     (parallel)                   │            │
│                  │          │                       ▼            │
│                  └──────────┴───► ARCHIVIST ──► REDACTOR         │
│                                                     │            │
│                                                     ▼            │
│                                                 SENTINEL         │
└─────────────────────────────────────────────────────────────────┘
```

## Project Structure

```
research-cell/
├── backend/
│   ├── agents/          # AI operative implementations
│   ├── api/routes/      # REST and WebSocket endpoints
│   ├── db/              # Database models and migrations
│   ├── prompts/         # Operative system prompts
│   ├── services/        # Business logic (briefs, search, PDF)
│   ├── templates/       # Brief templates by tier
│   └── utils/           # Logging and utilities
├── frontend/
│   ├── src/
│   │   ├── api/         # API client
│   │   ├── components/  # React components
│   │   ├── hooks/       # Custom hooks (WebSocket, queries)
│   │   └── stores/      # Zustand state management
├── k8s/                 # Kubernetes manifests
├── helm/                # Helm chart
└── docker-compose.yml   # Local container orchestration
```

## The Cardinal Rule

**FABRICATION IS NOT TOLERATED.**

The VERIFIER operative has veto authority over any brief. All claims must be:
- Properly attributed to sources
- Verifiable through cited evidence
- Clearly marked if unverified

## Configuration

Key environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `ANTHROPIC_API_KEY` | Claude API key (required) | - |
| `DATABASE_URL` | SQLite connection string | `sqlite+aiosqlite:///./data/research_cell.db` |
| `BRIEFS_PATH` | Directory for brief files | `./data/briefs` |
| `ENVIRONMENT` | `development` or `production` | `development` |

## Development

```bash
# Run tests
make test

# Run linters
make lint

# View all commands
make help
```

## License

MIT

---

*Research Cell - Autonomous Intelligence Gathering Unit*
