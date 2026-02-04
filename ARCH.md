# Research Cell Architecture

## Executive Summary

This document evaluates multi-agent frameworks and recommends an architecture for Research Cell—a coordinated team of AI agents that research topics, verify facts, ensure quality, and produce calibrated briefings.

**Recommendation:** Build on the **Claude Agent SDK** with **MCP integrations**, using the orchestrator-worker pattern with parallel subagents. This approach leverages existing infrastructure, provides native multi-agent support, and aligns with the current Claude Code environment.

A **web frontend** provides the chat interface, topic-organized research library, and export capabilities (Markdown viewing, PDF download).

---

## Framework Evaluation

### Evaluated Options

| Framework | Approach | Strengths | Weaknesses |
|-----------|----------|-----------|------------|
| **Claude Agent SDK** | Native Anthropic agent harness | Same tools as Claude Code; native subagent support; MCP integration; Agent Skills | Anthropic-specific; newer ecosystem |
| **mcp-agent** | MCP-native with composable patterns | Six coordination patterns; durable execution via Temporal; open source | Requires separate MCP server management |
| **LangGraph** | Graph-based state machines | Most battle-tested; exceptional for complex branching; traceable flows | Steep learning curve; heavier infrastructure |
| **CrewAI** | Role-based crews | Intuitive team metaphor; YAML-driven; enterprise features | Less flexible for dynamic workflows |
| **AutoGen** | Conversational agents | Rapid prototyping; natural language focus; human-in-the-loop | Deployment requires DIY; less structured |

### Decision: Claude Agent SDK

**Rationale:**

1. **Native subagent support**: Built-in parallelization and context isolation—critical for Research Cell's multi-agent design
2. **Same infrastructure as Claude Code**: Already proven in this environment; no new tooling required
3. **MCP integration**: Standardized access to web search, file systems, and external APIs
4. **Agent Skills**: Modular capability packages that can be loaded dynamically
5. **Dual SDK availability**: Python and TypeScript implementations
6. **Context management**: Subagents maintain isolated context windows, returning only relevant information to orchestrator—prevents information overflow

---

## Architecture Design

### High-Level Pattern: Orchestrator-Workers with Verification Gates

```
┌─────────────────────────────────────────────────────────────────────┐
│                         ORCHESTRATOR                                │
│                    (Main Research Cell Agent)                       │
│  - Receives research request                                        │
│  - Manages workflow phases                                          │
│  - Coordinates subagents                                            │
│  - Maintains master context                                         │
└─────────────────────────────────────────────────────────────────────┘
                                    │
        ┌───────────────────────────┼───────────────────────────┐
        │                           │                           │
        ▼                           ▼                           ▼
┌───────────────┐         ┌───────────────┐         ┌───────────────┐
│  QA AGENT     │         │  RESEARCHER   │         │  RESEARCHER   │
│  (Scoping)    │         │  SUBAGENT 1   │         │  SUBAGENT N   │
│               │         │               │         │               │
│ - Clarify     │         │ - Web search  │         │ - Parallel    │
│   request     │         │ - Source      │         │   queries     │
│ - Confirm     │         │   gathering   │         │ - Different   │
│   scope       │         │ - Fact        │         │   angles      │
└───────────────┘         │   extraction  │         └───────────────┘
        │                 └───────────────┘                 │
        │                           │                       │
        │                           ▼                       │
        │                 ┌───────────────┐                 │
        │                 │  SYNTHESIZER  │◄────────────────┘
        │                 │               │
        │                 │ - Aggregate   │
        │                 │   findings    │
        │                 │ - Identify    │
        │                 │   patterns    │
        │                 │ - Draft brief │
        │                 └───────────────┘
        │                           │
        │                           ▼
        │                 ┌───────────────┐
        │                 │ FACT CHECKER  │
        │                 │               │
        │                 │ - Verify      │
        │                 │   claims      │
        │                 │ - Flag        │
        │                 │   fabrication │
        │                 │ - Veto power  │
        │                 └───────────────┘
        │                           │
        │                           ▼
        │                 ┌───────────────┐
        │                 │   CURATOR     │
        │                 │               │
        │                 │ - Vet sources │
        │                 │ - Annotate    │
        │                 │ - Categorize  │
        │                 └───────────────┘
        │                           │
        │                           ▼
        │                 ┌───────────────┐
        │                 │    EDITOR     │
        │                 │               │
        │                 │ - Style guide │
        │                 │ - Formatting  │
        │                 │ - Clarity     │
        │                 └───────────────┘
        │                           │
        │                           ▼
        │                 ┌───────────────┐
        └────────────────►│  QA AGENT     │
                          │  (Final)      │
                          │               │
                          │ - Completeness│
                          │ - Gap check   │
                          │ - Sign-off    │
                          └───────────────┘
                                    │
                                    ▼
                            [BRIEF DELIVERED]
```

### Workflow Phases Mapped to Agents

| Phase | Primary Agent | Supporting Agents | Parallelizable |
|-------|---------------|-------------------|----------------|
| 1. Scoping | QA Agent | Orchestrator | No |
| 2. Research | Researcher (multiple) | — | **Yes** |
| 3. Synthesis | Synthesizer | — | No |
| 4. Fact Checking | Fact Checker | Researcher (verification queries) | Partial |
| 5. Curation | Curator | — | No |
| 6. Editing | Editor | — | No |
| 7. QA Review | QA Agent | — | No |

### Parallelization Strategy

Research phase benefits most from parallelization:

```
Orchestrator spawns parallel researcher subagents:
├── Subagent A: Current state of the art (2024-2025)
├── Subagent B: Historical context and evolution
├── Subagent C: Key debates and controversies
├── Subagent D: Practical implementations / case studies
└── Subagent E: Contrarian views and criticisms
```

Each subagent:
- Operates with isolated context window
- Returns summarized findings (not raw search results)
- Cites sources for later verification

---

## Technical Implementation

### Claude Agent SDK Integration

```python
from claude_agent_sdk import Agent, Subagent

# Orchestrator definition
orchestrator = Agent(
    name="research_cell_orchestrator",
    instructions="agents/orchestrator.md",
    tools=["web_search", "file_read", "file_write"],
    mcp_servers=["web", "filesystem"]
)

# Subagent definitions
researcher = Subagent(
    name="researcher",
    instructions="agents/researcher.md",
    tools=["web_search"],
    parallel=True,
    max_instances=5
)

fact_checker = Subagent(
    name="fact_checker",
    instructions="agents/fact_checker.md",
    tools=["web_search"],
    veto_authority=True
)
```

### MCP Server Requirements

| MCP Server | Purpose | Required |
|------------|---------|----------|
| **Web Search** | Research queries, fact verification | Yes |
| **Filesystem** | Read/write briefs, cache sources | Yes |
| **Browser** | Deep reading of web pages | Recommended |
| **Memory** | Cross-session knowledge persistence | Optional |

### Agent Communication Protocol

Agents communicate via structured handoffs:

```json
{
  "from": "researcher_1",
  "to": "synthesizer",
  "type": "research_findings",
  "payload": {
    "query": "zero-trust architecture current state",
    "findings": [...],
    "sources": [...],
    "confidence": "high",
    "gaps": ["limited data on SMB adoption rates"]
  }
}
```

### Context Management

**Problem:** Orchestrator context can overflow when aggregating from multiple researchers.

**Solution:**
1. Subagents summarize before returning (not raw data)
2. Orchestrator maintains topic index, not full content
3. Each phase receives only relevant prior phase output
4. Final brief is assembled from phase artifacts, not live context

---

## Web Frontend Architecture

### Overview

The web frontend serves three primary functions:
1. **Chat interface**: Conversational access to Research Cell for submitting requests and receiving clarifications
2. **Research library**: Topic-organized archive of previous briefs with search and filtering
3. **Export capabilities**: Markdown rendering for online viewing; PDF generation for download

### Full System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              WEB FRONTEND                                   │
│                           (React + TypeScript)                              │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌──────────────┐    ┌──────────────────┐    ┌────────────────────┐        │
│  │ Chat         │    │ Research Library │    │ Brief Viewer       │        │
│  │ Interface    │    │                  │    │                    │        │
│  │              │    │ - Topic browser  │    │ - Markdown render  │        │
│  │ - Send       │    │ - Search/filter  │    │ - PDF download     │        │
│  │   requests   │    │ - Date sorting   │    │ - Source links     │        │
│  │ - Receive    │    │ - Tier badges    │    │ - Citation popup   │        │
│  │   questions  │    │                  │    │                    │        │
│  │ - Progress   │    │                  │    │                    │        │
│  │   indicator  │    │                  │    │                    │        │
│  └──────────────┘    └──────────────────┘    └────────────────────┘        │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    │ REST API / WebSocket
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              API SERVER                                     │
│                           (FastAPI + Python)                                │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌──────────────┐    ┌──────────────────┐    ┌────────────────────┐        │
│  │ /chat        │    │ /briefs          │    │ /export            │        │
│  │              │    │                  │    │                    │        │
│  │ - WebSocket  │    │ - GET /briefs    │    │ - GET /pdf/{id}    │        │
│  │   streaming  │    │ - GET /briefs/   │    │ - Markdown→PDF     │        │
│  │ - Session    │    │   {topic}        │    │   conversion       │        │
│  │   management │    │ - GET /topics    │    │                    │        │
│  │              │    │ - Search API     │    │                    │        │
│  └──────────────┘    └──────────────────┘    └────────────────────┘        │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    │ Claude Agent SDK
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           RESEARCH CELL AGENTS                              │
│                                                                             │
│    Orchestrator → QA → Researchers → Synthesizer → Fact Checker →          │
│                        Curator → Editor → QA (Final)                        │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              DATA LAYER                                     │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌──────────────┐    ┌──────────────────┐    ┌────────────────────┐        │
│  │ briefs/      │    │ SQLite           │    │ cache/             │        │
│  │              │    │                  │    │                    │        │
│  │ - Markdown   │    │ - Topic index    │    │ - Source cache     │        │
│  │   files      │    │ - Brief metadata │    │ - Search results   │        │
│  │ - Sources    │    │ - Chat history   │    │                    │        │
│  │   JSON       │    │ - User sessions  │    │                    │        │
│  └──────────────┘    └──────────────────┘    └────────────────────┘        │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Technology Stack

| Layer | Technology | Rationale |
|-------|------------|-----------|
| **Frontend** | React + TypeScript | Type safety; component ecosystem; Claude Agent SDK has TS support |
| **Styling** | Tailwind CSS | Utility-first; rapid iteration; no CSS bloat |
| **Markdown** | react-markdown + remark-gfm | GitHub-flavored markdown; syntax highlighting; tables |
| **State** | Zustand or React Query | Lightweight; good for async data + WebSocket state |
| **API Server** | FastAPI (Python) | Async native; easy WebSocket support; same language as agents |
| **PDF Generation** | WeasyPrint or Playwright | WeasyPrint for CSS-based; Playwright for pixel-perfect |
| **Database** | SQLite | Simple; file-based; sufficient for single-user/small team |
| **Search** | SQLite FTS5 | Full-text search without external dependency |

### Frontend Components

#### 1. Chat Interface

```
┌─────────────────────────────────────────┐
│  Research Cell                     [≡]  │
├─────────────────────────────────────────┤
│                                         │
│  You: Research zero-trust architecture  │
│       for small nonprofits              │
│                                         │
│  ┌─────────────────────────────────┐    │
│  │ QA Agent: Before I begin,      │    │
│  │ a few clarifying questions:    │    │
│  │                                │    │
│  │ 1. Budget constraints?         │    │
│  │ 2. Current IT staffing level?  │    │
│  │ 3. Cloud-first or on-prem?     │    │
│  └─────────────────────────────────┘    │
│                                         │
│  ┌─────────────────────────────────┐    │
│  │ ● Researching... (3 of 5       │    │
│  │   subagents complete)          │    │
│  └─────────────────────────────────┘    │
│                                         │
├─────────────────────────────────────────┤
│  [Quick ▾]  Type your message...  [➤]  │
└─────────────────────────────────────────┘
```

**Features:**
- Tier selector (Quick/Standard/Comprehensive) before submission
- Real-time progress updates via WebSocket
- Inline display of QA Agent clarification questions
- Message history within session

#### 2. Research Library

```
┌─────────────────────────────────────────────────────────────────┐
│  Research Library                                    [Search 🔍] │
├─────────────────────────────────────────────────────────────────┤
│  Topics                    │  Briefs                            │
│  ─────────────────         │  ─────────────────────────────     │
│  ▶ Cybersecurity (4)       │  ┌─────────────────────────────┐   │
│    ├─ Zero Trust           │  │ Zero Trust for Nonprofits   │   │
│    ├─ MFA Implementation   │  │ Standard • Jan 15, 2026     │   │
│    └─ Incident Response    │  │                             │   │
│  ▶ Humanitarian (3)        │  │ Practical implementation    │   │
│    ├─ Cash Transfers       │  │ guidance for resource-      │   │
│    └─ Data Protection      │  │ constrained organizations...│   │
│  ▶ Policy (2)              │  │                             │   │
│  ▶ Technology (5)          │  │ [View] [PDF] [Sources]      │   │
│                            │  └─────────────────────────────┘   │
│                            │                                    │
│                            │  ┌─────────────────────────────┐   │
│                            │  │ AI Regulation Comparison    │   │
│                            │  │ Comprehensive • Jan 10      │   │
│  [+ New Research]          │  └─────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

**Features:**
- Hierarchical topic browser (auto-categorized or user-assigned)
- Brief cards showing title, tier, date, excerpt
- Full-text search across all briefs
- Filter by tier, date range, topic

#### 3. Brief Viewer

```
┌─────────────────────────────────────────────────────────────────┐
│  ← Back    Zero Trust for Small Nonprofits    [PDF ↓] [Copy 📋] │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  # Zero Trust Architecture for Small Nonprofits                 │
│                                                                 │
│  ## Executive Summary                                           │
│                                                                 │
│  Zero-trust architecture—authentication for every request—      │
│  replaces perimeter security with continuous verification.      │
│  For small nonprofits, implementation focuses on three          │
│  achievable priorities:                                         │
│                                                                 │
│  1. **Identity-first access** using TOTP-based MFA with         │
│     FreeOTP (open source, offline-capable) [1]                  │
│  2. **Device trust** via Microsoft Intune ($6/user/month        │
│     nonprofit pricing) or open-source alternatives [2]          │
│  3. **Microsegmentation** starting with cloud workloads [3]     │
│                                                                 │
│  ───────────────────────────────────────────────────────────    │
│  ## Sources                                                     │
│  [1] NIST SP 800-207, Zero Trust Architecture (2020)            │
│  [2] Microsoft Nonprofit Pricing Guide (2025)                   │
│  [3] CISA Zero Trust Maturity Model v2.0 (2024)                 │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

**Features:**
- Rendered Markdown with syntax highlighting for code blocks
- Clickable citation references (scroll to source or popup)
- PDF download button (styled to match writing guide)
- Copy-to-clipboard for sharing excerpts
- Verification report accessible (fact-check status per claim)

### API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/chat` | WebSocket | Streaming chat with orchestrator |
| `/briefs` | GET | List all briefs with metadata |
| `/briefs/{id}` | GET | Retrieve single brief content |
| `/briefs/{id}/sources` | GET | Get source list for brief |
| `/briefs/{id}/verification` | GET | Get fact-check report |
| `/topics` | GET | List all topics with counts |
| `/topics/{topic}/briefs` | GET | Briefs for specific topic |
| `/search` | GET | Full-text search across briefs |
| `/export/pdf/{id}` | GET | Generate and download PDF |
| `/research` | POST | Submit new research request |

### PDF Generation

PDFs follow the writing style guide with these specifications:

- **Font**: System serif for body (Georgia, Times); monospace for code
- **Margins**: 1 inch all sides
- **Headers**: Brief title, date, tier badge
- **Footers**: Page numbers, "Generated by Research Cell"
- **Source list**: Formatted as numbered references with live URLs
- **Cover page** (Comprehensive tier only): Title, date, topic, executive summary

**Implementation options:**

1. **WeasyPrint** (recommended): CSS-based PDF generation; style with same CSS as web view
2. **Playwright/Puppeteer**: Render HTML, screenshot to PDF; pixel-perfect but heavier
3. **Pandoc**: Markdown→PDF via LaTeX; most control but complex setup

### Data Model

```sql
-- Topics table
CREATE TABLE topics (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    parent_id INTEGER REFERENCES topics(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Briefs table
CREATE TABLE briefs (
    id INTEGER PRIMARY KEY,
    topic_id INTEGER REFERENCES topics(id),
    title TEXT NOT NULL,
    tier TEXT CHECK(tier IN ('quick', 'standard', 'comprehensive')),
    content_path TEXT NOT NULL,  -- Path to markdown file
    sources_path TEXT,           -- Path to sources.json
    verification_path TEXT,      -- Path to verification.json
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP
);

-- Full-text search
CREATE VIRTUAL TABLE briefs_fts USING fts5(
    title,
    content,
    content='briefs',
    content_rowid='id'
);

-- Chat sessions
CREATE TABLE chat_sessions (
    id INTEGER PRIMARY KEY,
    brief_id INTEGER REFERENCES briefs(id),
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP
);

-- Chat messages
CREATE TABLE chat_messages (
    id INTEGER PRIMARY KEY,
    session_id INTEGER REFERENCES chat_sessions(id),
    role TEXT CHECK(role IN ('user', 'assistant', 'system')),
    content TEXT NOT NULL,
    agent TEXT,  -- Which agent sent this (orchestrator, qa_agent, etc.)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Real-Time Updates

WebSocket protocol for chat and progress:

```json
// Client → Server: New research request
{
  "type": "research_request",
  "topic": "zero-trust architecture for nonprofits",
  "tier": "standard"
}

// Server → Client: QA clarification needed
{
  "type": "clarification_request",
  "agent": "qa_agent",
  "questions": [
    "What is your approximate IT budget?",
    "Do you have dedicated IT staff?"
  ]
}

// Server → Client: Progress update
{
  "type": "progress",
  "phase": "research",
  "detail": "3 of 5 researcher subagents complete",
  "percent": 45
}

// Server → Client: Brief complete
{
  "type": "complete",
  "brief_id": 42,
  "title": "Zero Trust for Small Nonprofits"
}
```

---

## Existing Work to Leverage

### 1. LangChain Open Deep Research
- **Repo:** [langchain-ai/open_deep_research](https://github.com/langchain-ai/open_deep_research)
- **Relevant:** Plan-and-execute workflow; supervisor-researcher architecture
- **Adapt:** Planning phase structure; parallel research coordination

### 2. mcp-agent Patterns
- **Repo:** [lastmile-ai/mcp-agent](https://github.com/lastmile-ai/mcp-agent)
- **Relevant:** Orchestrator-workers pattern; deep research implementation
- **Adapt:** Composable factory helpers; durable execution concepts

### 3. Together AI Open Deep Research
- **Reference:** [together.ai/blog/open-deep-research](https://www.together.ai/blog/open-deep-research)
- **Relevant:** Role assignment (planner, summarizer, extractor, writer)
- **Adapt:** Separation of concerns between synthesis and formatting

### 4. Anthropic Agent Skills
- **Reference:** [agentskills.io](https://agentskills.io)
- **Relevant:** Modular capability packages; cross-platform standard
- **Adapt:** Package each agent's capabilities as Skills for reuse

---

## Directory Structure (Revised)

```
research_cell/
├── CLAUDE.md                 # Project instructions
├── ARCH.md                   # This document
├── DEV_PLAN.md               # Development roadmap
│
├── backend/                  # Python backend
│   ├── pyproject.toml        # Dependencies (FastAPI, Claude Agent SDK, etc.)
│   ├── main.py               # FastAPI application entry
│   ├── api/
│   │   ├── routes/
│   │   │   ├── chat.py       # WebSocket chat endpoint
│   │   │   ├── briefs.py     # Brief CRUD endpoints
│   │   │   ├── topics.py     # Topic management
│   │   │   ├── search.py     # Full-text search
│   │   │   └── export.py     # PDF generation
│   │   └── websocket.py      # WebSocket manager
│   ├── agents/
│   │   ├── orchestrator.py   # Main coordination logic
│   │   ├── researcher.py     # Researcher subagent
│   │   ├── synthesizer.py    # Synthesis agent
│   │   ├── fact_checker.py   # Verification agent
│   │   ├── curator.py        # Source curation agent
│   │   ├── editor.py         # Style/formatting agent
│   │   └── qa_agent.py       # Quality assurance agent
│   ├── prompts/
│   │   ├── orchestrator.md   # Orchestrator instructions
│   │   ├── researcher.md     # Researcher instructions
│   │   ├── synthesizer.md    # Synthesizer instructions
│   │   ├── fact_checker.md   # Fact checker instructions
│   │   ├── curator.md        # Curator instructions
│   │   ├── editor.md         # Editor instructions
│   │   └── qa_agent.md       # QA agent instructions
│   ├── templates/
│   │   ├── quick.md          # Quick brief template
│   │   ├── standard.md       # Standard brief template
│   │   └── comprehensive.md  # Comprehensive brief template
│   ├── services/
│   │   ├── pdf_generator.py  # Markdown→PDF conversion
│   │   ├── brief_store.py    # Brief persistence layer
│   │   └── search_index.py   # FTS5 search integration
│   ├── db/
│   │   ├── models.py         # SQLAlchemy models
│   │   ├── migrations/       # Alembic migrations
│   │   └── init_db.py        # Database initialization
│   └── utils/
│       ├── mcp_client.py     # MCP server connections
│       ├── handoff.py        # Agent communication protocol
│       └── context.py        # Context management utilities
│
├── frontend/                 # React frontend
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts        # Vite build config
│   ├── src/
│   │   ├── main.tsx          # Entry point
│   │   ├── App.tsx           # Root component
│   │   ├── components/
│   │   │   ├── Chat/
│   │   │   │   ├── ChatInterface.tsx
│   │   │   │   ├── MessageList.tsx
│   │   │   │   ├── MessageInput.tsx
│   │   │   │   ├── TierSelector.tsx
│   │   │   │   └── ProgressIndicator.tsx
│   │   │   ├── Library/
│   │   │   │   ├── TopicBrowser.tsx
│   │   │   │   ├── BriefList.tsx
│   │   │   │   ├── BriefCard.tsx
│   │   │   │   └── SearchBar.tsx
│   │   │   ├── Viewer/
│   │   │   │   ├── BriefViewer.tsx
│   │   │   │   ├── MarkdownRenderer.tsx
│   │   │   │   ├── SourceList.tsx
│   │   │   │   └── CitationPopup.tsx
│   │   │   └── common/
│   │   │       ├── Layout.tsx
│   │   │       ├── Navigation.tsx
│   │   │       └── TierBadge.tsx
│   │   ├── hooks/
│   │   │   ├── useChat.ts    # WebSocket chat hook
│   │   │   ├── useBriefs.ts  # Brief data fetching
│   │   │   └── useSearch.ts  # Search functionality
│   │   ├── stores/
│   │   │   ├── chatStore.ts  # Chat state (Zustand)
│   │   │   └── briefStore.ts # Brief cache state
│   │   ├── api/
│   │   │   └── client.ts     # API client
│   │   ├── types/
│   │   │   └── index.ts      # TypeScript types
│   │   └── styles/
│   │       └── globals.css   # Tailwind imports
│   └── public/
│       └── favicon.ico
│
├── style/
│   └── guide.md              # Writing style reference
│
├── data/
│   ├── briefs/               # Brief markdown files
│   │   └── [topic]/
│   │       ├── brief.md
│   │       ├── sources.json
│   │       └── verification.json
│   ├── cache/                # Research cache
│   └── research_cell.db      # SQLite database
│
├── tests/
│   ├── backend/
│   │   ├── test_orchestrator.py
│   │   ├── test_agents.py
│   │   └── test_api.py
│   ├── frontend/
│   │   └── components/
│   └── fixtures/
│
├── docker-compose.yml        # Local dev environment
└── Makefile                  # Common commands
```

---

## Risk Mitigation

| Risk | Mitigation |
|------|------------|
| **Hallucinated sources** | Fact Checker verifies every citation via independent search |
| **Context overflow** | Subagents summarize; orchestrator maintains index only |
| **Scope creep** | QA Agent confirms scope before research begins |
| **Inconsistent voice** | Editor applies style guide as final pass |
| **Missed requirements** | QA Agent compares final brief against original request |
| **Stale information** | Researcher subagents query for recent sources explicitly |
| **WebSocket disconnection** | Auto-reconnect with exponential backoff; persist partial progress |
| **PDF generation failures** | Fallback to basic HTML-to-PDF; queue with retry |
| **Search performance** | FTS5 indexing; pagination; debounced queries |

---

## Performance Considerations

### Tier-Based Agent Allocation

| Brief Tier | Researcher Subagents | Depth per Query | Expected Duration |
|------------|---------------------|-----------------|-------------------|
| Quick | 2-3 parallel | Surface scan | 2-5 minutes |
| Standard | 4-5 parallel | Moderate depth | 10-20 minutes |
| Comprehensive | 5-7 parallel | Deep dive | 30-60 minutes |

### Cost Management

- Subagents use smaller context windows where possible
- Fact checking samples claims probabilistically for Quick tier
- Cached sources reduce redundant web searches

---

## Next Steps

1. **DEV_PLAN.md**: Detailed implementation sequence with milestones
2. **Backend foundation**: FastAPI skeleton with database schema
3. **Agent prompts**: Write instruction files for each agent
4. **Prototype orchestrator**: Basic coordination without subagents
5. **Add subagents incrementally**: Researcher → Fact Checker → others
6. **Frontend scaffolding**: React + Vite + Tailwind setup
7. **Chat interface**: WebSocket integration with orchestrator
8. **Research library**: Topic browser and brief viewer
9. **PDF export**: WeasyPrint integration with style guide
10. **Template development**: Brief templates for each tier

---

## Containerization & Deployment

### Container Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                            CONTAINER ORCHESTRATION                          │
│                         (Docker Compose / Rancher K8s)                      │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────────────────┐ │
│  │   cell-frontend │  │   cell-api      │  │   cell-agents               │ │
│  │   (nginx)       │  │   (uvicorn)     │  │   (worker process)         │ │
│  │                 │  │                 │  │                             │ │
│  │   Port: 80      │  │   Port: 8000    │  │   Long-running research    │ │
│  │   Static React  │  │   FastAPI       │  │   jobs, isolated from API  │ │
│  │   build         │  │   WebSocket     │  │                             │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────────────────┘ │
│           │                   │                        │                    │
│           └───────────────────┼────────────────────────┘                    │
│                               ▼                                             │
│                    ┌─────────────────────┐                                  │
│                    │   cell-data         │                                  │
│                    │   (volume)          │                                  │
│                    │                     │                                  │
│                    │   - SQLite DB       │                                  │
│                    │   - Briefs          │                                  │
│                    │   - Cache           │                                  │
│                    └─────────────────────┘                                  │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Docker Configuration

#### Backend Dockerfile

```dockerfile
# backend/Dockerfile
FROM python:3.12-slim AS builder

WORKDIR /app
RUN pip install poetry
COPY pyproject.toml poetry.lock ./
RUN poetry export -f requirements.txt -o requirements.txt

FROM python:3.12-slim

# WeasyPrint dependencies
RUN apt-get update && apt-get install -y \
    libpango-1.0-0 libpangocairo-1.0-0 libgdk-pixbuf2.0-0 \
    libffi-dev shared-mime-info \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY --from=builder /app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Non-root user for security
RUN useradd -m celloperative && chown -R celloperative:celloperative /app
USER celloperative

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### Frontend Dockerfile

```dockerfile
# frontend/Dockerfile
FROM node:20-alpine AS builder

WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine

# Custom nginx config for SPA routing
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=builder /app/dist /usr/share/nginx/html

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

#### Docker Compose (Local Development)

```yaml
# docker-compose.yml
version: '3.8'

services:
  frontend:
    build: ./frontend
    container_name: cell-frontend
    ports:
      - "3000:80"
    depends_on:
      - api
    networks:
      - cell-network

  api:
    build: ./backend
    container_name: cell-api
    ports:
      - "8000:8000"
    environment:
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
      - DATABASE_URL=sqlite:///data/research_cell.db
      - BRIEFS_PATH=/data/briefs
      - CACHE_PATH=/data/cache
    volumes:
      - cell-data:/data
    networks:
      - cell-network

  # Optional: separate worker for long research jobs
  agents:
    build: ./backend
    container_name: cell-agents
    command: ["python", "-m", "agents.worker"]
    environment:
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
      - DATABASE_URL=sqlite:///data/research_cell.db
      - BRIEFS_PATH=/data/briefs
    volumes:
      - cell-data:/data
    networks:
      - cell-network
    depends_on:
      - api

volumes:
  cell-data:

networks:
  cell-network:
    driver: bridge
```

### Kubernetes / Rancher Deployment

#### Namespace & ConfigMap

```yaml
# k8s/namespace.yaml
apiVersion: v1
kind: Namespace
metadata:
  name: research-cell
  labels:
    app.kubernetes.io/name: research-cell
    classification: restricted
---
# k8s/configmap.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: cell-config
  namespace: research-cell
data:
  DATABASE_URL: "sqlite:///data/research_cell.db"
  BRIEFS_PATH: "/data/briefs"
  CACHE_PATH: "/data/cache"
  LOG_LEVEL: "INFO"
```

#### Secret (API Keys)

```yaml
# k8s/secret.yaml
apiVersion: v1
kind: Secret
metadata:
  name: cell-secrets
  namespace: research-cell
type: Opaque
stringData:
  ANTHROPIC_API_KEY: "${ANTHROPIC_API_KEY}"  # Replace or use sealed-secrets
```

#### Persistent Volume Claim

```yaml
# k8s/pvc.yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: cell-data
  namespace: research-cell
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 10Gi
  storageClassName: longhorn  # Rancher default, adjust as needed
```

#### API Deployment

```yaml
# k8s/api-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: cell-api
  namespace: research-cell
spec:
  replicas: 2
  selector:
    matchLabels:
      app: cell-api
  template:
    metadata:
      labels:
        app: cell-api
    spec:
      containers:
        - name: api
          image: registry.example.com/research-cell/api:latest
          ports:
            - containerPort: 8000
          envFrom:
            - configMapRef:
                name: cell-config
            - secretRef:
                name: cell-secrets
          volumeMounts:
            - name: data
              mountPath: /data
          resources:
            requests:
              memory: "512Mi"
              cpu: "250m"
            limits:
              memory: "2Gi"
              cpu: "1000m"
          livenessProbe:
            httpGet:
              path: /health
              port: 8000
            initialDelaySeconds: 10
            periodSeconds: 30
          readinessProbe:
            httpGet:
              path: /health
              port: 8000
            initialDelaySeconds: 5
            periodSeconds: 10
      volumes:
        - name: data
          persistentVolumeClaim:
            claimName: cell-data
---
apiVersion: v1
kind: Service
metadata:
  name: cell-api
  namespace: research-cell
spec:
  selector:
    app: cell-api
  ports:
    - port: 8000
      targetPort: 8000
```

#### Frontend Deployment

```yaml
# k8s/frontend-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: cell-frontend
  namespace: research-cell
spec:
  replicas: 2
  selector:
    matchLabels:
      app: cell-frontend
  template:
    metadata:
      labels:
        app: cell-frontend
    spec:
      containers:
        - name: frontend
          image: registry.example.com/research-cell/frontend:latest
          ports:
            - containerPort: 80
          resources:
            requests:
              memory: "64Mi"
              cpu: "50m"
            limits:
              memory: "128Mi"
              cpu: "100m"
---
apiVersion: v1
kind: Service
metadata:
  name: cell-frontend
  namespace: research-cell
spec:
  selector:
    app: cell-frontend
  ports:
    - port: 80
      targetPort: 80
```

#### Ingress (Rancher/Traefik)

```yaml
# k8s/ingress.yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: cell-ingress
  namespace: research-cell
  annotations:
    traefik.ingress.kubernetes.io/router.entrypoints: websecure
    cert-manager.io/cluster-issuer: letsencrypt-prod
spec:
  tls:
    - hosts:
        - cell.example.com
      secretName: cell-tls
  rules:
    - host: cell.example.com
      http:
        paths:
          - path: /api
            pathType: Prefix
            backend:
              service:
                name: cell-api
                port:
                  number: 8000
          - path: /ws
            pathType: Prefix
            backend:
              service:
                name: cell-api
                port:
                  number: 8000
          - path: /
            pathType: Prefix
            backend:
              service:
                name: cell-frontend
                port:
                  number: 80
```

### Helm Chart Structure (Optional)

```
helm/research-cell/
├── Chart.yaml
├── values.yaml
├── templates/
│   ├── namespace.yaml
│   ├── configmap.yaml
│   ├── secret.yaml
│   ├── pvc.yaml
│   ├── api-deployment.yaml
│   ├── frontend-deployment.yaml
│   ├── ingress.yaml
│   └── _helpers.tpl
```

### Deployment Commands

```bash
# Local Docker
docker-compose up -d

# Build and push images
docker build -t registry.example.com/research-cell/api:v1.0.0 ./backend
docker build -t registry.example.com/research-cell/frontend:v1.0.0 ./frontend
docker push registry.example.com/research-cell/api:v1.0.0
docker push registry.example.com/research-cell/frontend:v1.0.0

# Kubernetes (direct)
kubectl apply -f k8s/

# Helm (if using chart)
helm install research-cell ./helm/research-cell -n research-cell --create-namespace
```

---

## References

- [Claude Agent SDK Documentation](https://platform.claude.com/docs/en/agent-sdk/overview)
- [Building Agents with the Claude Agent SDK](https://claude.com/blog/building-agents-with-the-claude-agent-sdk)
- [mcp-agent Framework](https://github.com/lastmile-ai/mcp-agent)
- [LangChain Open Deep Research](https://github.com/langchain-ai/open_deep_research)
- [OpenAI Deep Research](https://openai.com/index/introducing-deep-research/)
- [Together AI Open Deep Research](https://www.together.ai/blog/open-deep-research)
- [Deep Research Agents: Systematic Examination](https://arxiv.org/abs/2506.18096)
- [Model Context Protocol](https://docs.claude.com/en/docs/mcp)
