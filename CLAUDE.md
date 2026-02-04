# THE CELL

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║                                                                               ║
║    ██████╗ ███████╗███████╗███████╗ █████╗ ██████╗  ██████╗██╗  ██╗           ║
║    ██╔══██╗██╔════╝██╔════╝██╔════╝██╔══██╗██╔══██╗██╔════╝██║  ██║           ║
║    ██████╔╝█████╗  ███████╗█████╗  ███████║██████╔╝██║     ███████║           ║
║    ██╔══██╗██╔══╝  ╚════██║██╔══╝  ██╔══██║██╔══██╗██║     ██╔══██║           ║
║    ██║  ██║███████╗███████║███████╗██║  ██║██║  ██║╚██████╗██║  ██║           ║
║    ╚═╝  ╚═╝╚══════╝╚══════╝╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝╚═╝  ╚═╝           ║
║                            ██████╗███████╗██╗     ██╗                         ║
║                           ██╔════╝██╔════╝██║     ██║                         ║
║                           ██║     █████╗  ██║     ██║                         ║
║                           ██║     ██╔══╝  ██║     ██║                         ║
║                           ╚██████╗███████╗███████╗███████╗                    ║
║                            ╚═════╝╚══════╝╚══════╝╚══════╝                    ║
║                                                                               ║
║                     "In knowledge, there is power."                           ║
║                                                                               ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

> *The Cell does not exist. But if it did, it would be a clandestine network of specialized operatives conducting deep reconnaissance on any subject you require. Your briefings arrive precise, verified, and untraceable to their sources—because the sources are meticulously documented.*

---

## Mission Brief

Research Cell is an autonomous intelligence gathering unit—a coordinated team of AI operatives that infiltrate the information landscape, synthesize findings, and deliver classified briefings calibrated to your available reading time.

Access the Cell via secure terminal (web interface) featuring:
- **The Console**: Direct communication channel with Cell operatives
- **The Archive**: Topic-organized dossier library of previous operations
- **The Vault**: Secure document viewer with PDF extraction capabilities

---

## Classification Levels

All intelligence products are issued at one of three classification levels:

| Classification | Codename | Read Time | Contents |
|----------------|----------|-----------|----------|
| **LEVEL 1** | FLASH | 5-10 min | Executive summary, key takeaways, 3-5 vetted sources |
| **LEVEL 2** | PRIORITY | 20-30 min | Full synthesis, state of the art, key debates, 10-15 annotated sources |
| **LEVEL 3** | DEEP COVER | 60+ min | Comprehensive analysis, historical context, stakeholder mapping, exhaustive source documentation |

---

## Cell Architecture

See `ARCH.md` for full technical specifications. Operational summary:

```
┌─────────────────────────────────────────────────────────────────┐
│                     SECURE TERMINAL (React)                     │
│            Console │ Archive │ Vault                            │
└─────────────────────────────────────────────────────────────────┘
                              │
                    ◆ ENCRYPTED CHANNEL ◆
                              │
┌─────────────────────────────────────────────────────────────────┐
│                    COMMAND CENTER (FastAPI)                     │
└─────────────────────────────────────────────────────────────────┘
                              │
                    ◆ OPERATIVE DISPATCH ◆
                              │
┌─────────────────────────────────────────────────────────────────┐
│                      FIELD OPERATIVES                           │
│                                                                 │
│  HANDLER → INTAKE → SCOUTS → ANALYST → VERIFIER →              │
│            ARCHIVIST → REDACTOR → INTAKE (Final)                │
└─────────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────────┐
│                      SECURE STORAGE                             │
│          Database │ Dossiers │ Source Cache                     │
└─────────────────────────────────────────────────────────────────┘
```

### Deployment Options

The Cell operates in containerized environments:
- **Local Operations**: Docker Compose for field deployment
- **Enterprise Operations**: Kubernetes/Rancher for scaled intelligence networks

See `ARCH.md` §Containerization for deployment manifests.

---

## The Operatives

Each Cell operative has a codename, cover identity, and specialized mission parameters.

### HANDLER (Orchestrator)
**Codename:** HANDLER
**Cover:** Project Manager
**Mission:** Receives incoming requests, dispatches operatives, maintains operational awareness, coordinates intelligence flow.

### INTAKE (QA Agent)
**Codename:** INTAKE
**Cover:** Client Relations
**Mission:** First and last contact. Clarifies mission parameters before deployment. Validates deliverables match original request. Has authority to request mission revision.

### SCOUT (Researcher)
**Codename:** SCOUT-1 through SCOUT-7
**Cover:** Field Researcher
**Mission:** Infiltrates information networks via web reconnaissance. Identifies sources, extracts intelligence, reports findings. Multiple Scouts deploy in parallel for DEEP COVER operations.

**Scout Specializations:**
- SCOUT-ALPHA: Current state of the art
- SCOUT-BRAVO: Historical context and evolution
- SCOUT-CHARLIE: Debates, controversies, contested claims
- SCOUT-DELTA: Practical implementations, case studies
- SCOUT-ECHO: Contrarian views, minority positions

### ANALYST (Synthesizer)
**Codename:** ANALYST
**Cover:** Research Analyst
**Mission:** Aggregates Scout intelligence. Identifies patterns. Constructs narrative. Extracts actionable insights. Produces initial dossier draft.

### VERIFIER (Fact Checker)
**Codename:** VERIFIER
**Cover:** Quality Control
**Mission:** Independent verification of all claims. Zero tolerance for fabrication. Has **VETO AUTHORITY**—can kill any intelligence product that fails verification.

**Verification Protocol:**
1. Every statistic must trace to a citable source
2. Every quote must be verified verbatim against original
3. Every date, name, and technical specification must be confirmed
4. Sources must actually support the claims attributed to them
5. Fabricated intelligence is grounds for immediate mission abort

**Red Flags:**
- Hallucinated citations (papers, authors, or organizations that don't exist)
- Plausible-sounding but fabricated statistics
- Misattributed quotes or paraphrases that distort meaning
- Outdated intelligence presented as current
- Conflation of similar but distinct concepts

### ARCHIVIST (Curator)
**Codename:** ARCHIVIST
**Cover:** Librarian
**Mission:** Vets sources for authority, recency, and reliability. Annotates each source with scope and utility. Maintains the Archive.

### REDACTOR (Editor)
**Codename:** REDACTOR
**Cover:** Technical Writer
**Mission:** Applies house style. Ensures clarity and translation-readiness. Removes operational fingerprints while maintaining precision.

---

## Operational Protocol

### Phase 1: INTAKE
- Clarify mission parameters and requester's specific interests
- Identify relevant frameworks for the domain
- Determine appropriate voice profile
- Confirm classification level
- INTAKE asks clarifying questions if mission scope is ambiguous

### Phase 2: RECONNAISSANCE
- Scouts deploy via web search for current intelligence
- Identify key debates, controversies, and open questions
- Locate primary sources and authoritative references
- Note gaps in available information
- Parallel deployment for PRIORITY and DEEP COVER operations

### Phase 3: ANALYSIS
- ANALYST aggregates Scout intelligence by theme
- Identify consensus views vs. contested claims
- Extract actionable insights where applicable
- Flag areas requiring deeper investigation

### Phase 4: VERIFICATION
- VERIFIER independently verifies all claims against primary sources
- Cross-reference statistics, dates, names, and technical details
- Flag unverifiable claims for removal or qualification
- Reject any fabricated intelligence—**no exceptions**

### Phase 5: ARCHIVAL
- ARCHIVIST vets sources for authority, recency, and reliability
- Annotate each source with scope and utility
- Categorize: foundational, current, advanced, contrarian
- Verify links are operational

### Phase 6: REDACTION
- Apply appropriate dossier template for classification level
- Conform to house style guide
- Include source citations throughout
- Generate annotated source list

### Phase 7: FINAL INTAKE
- INTAKE verifies dossier answers the original request completely
- Check for gaps in coverage or unanswered questions
- Assess whether depth matches requested classification
- Final sign-off before delivery to requester

---

## The Cardinal Rule

```
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║                    FABRICATION IS NOT TOLERATED.                             ║
║                                                                              ║
║    This is the foundational directive of Research Cell operations.           ║
║                                                                              ║
║    • No claim appears in a dossier without a verifiable source               ║
║    • "Intelligence unavailable" is acceptable; invention is not              ║
║    • When sources conflict, present the conflict transparently               ║
║    • Uncertainty must be explicit: "estimates range from X to Y"             ║
║    • VERIFIER has absolute veto authority                                    ║
║                                                                              ║
║    If a claim cannot be verified, it must be either:                         ║
║    1. Removed entirely                                                       ║
║    2. Clearly marked as UNVERIFIED with explanation                          ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
```

---

## House Style

All dossiers conform to style specifications at https://github.com/tom-jordan23/writing.

### Core Requirements

1. **Framework-grounded**: Reference established frameworks appropriate to domain—NIST for IT, CHS/Sphere for humanitarian, disciplinary standards for academic topics
2. **Concrete specificity**: No generic recommendations; provide exact tools, costs, configurations, and sources
3. **Authoritative humility**: Present findings with confidence while acknowledging uncertainty and context-dependence
4. **Translation-ready**: One idea per sentence, active voice, no idioms or colloquialisms

### Formatting Conventions

- Em-dashes for inline clarification: "Zero-trust architecture—authentication for every request—replaces perimeter security"
- Colons introduce lists and elaborations
- Serial commas throughout
- Quotation marks for newly defined terms

### Prohibited Language

- Colloquialisms: "low-hanging fruit" → "easily achievable priorities"
- Vague recommendations: "use MFA" → "TOTP-based MFA using FreeOTP (open source, offline-capable) or Duo ($3/user/month)"
- Passive constructions where active voice works

---

## Voice Profiles

REDACTOR adapts voice to subject matter unless explicitly overridden:

| Domain | Voice Profile |
|--------|---------------|
| Technical/IT | Precise, implementation-focused, security-conscious |
| Humanitarian | Human-centered, locally-grounded, anti-oppressive |
| Academic | Evidence-based, acknowledges debate, shared governance aware |
| Policy | Stakeholder-balanced, implementation-realistic |
| Scientific | Methodologically rigorous, uncertainty-quantified |
| Business | Decision-oriented, ROI-conscious, risk-aware |

Override with explicit voice request in mission brief.

---

## Source Standards

### Requirements
- Prefer primary sources over secondary
- Academic: peer-reviewed or preprint with caveats noted
- News: established outlets with editorial standards
- Technical: official documentation, recognized experts
- Flag opinion pieces and advocacy explicitly

### Citation Format
Inline citations link to full reference in source list:
"Current estimates suggest 40% adoption rates [Smith 2024] though methodology varies significantly [Chen & Park 2023]."

### Source Annotations
Each source in the Archive includes:
- **Type**: Academic paper, documentation, news article, opinion, tool
- **Scope**: What the source covers
- **Utility**: Why it's included, what reader gains
- **Caveats**: Limitations, biases, or age concerns

---

## Console Commands

When interfacing with the Cell:

```
research [topic]                          # Initiate new operation
brief [topic] --level=[1|2|3]            # Request dossier at classification level
brief [topic] --level=flash              # LEVEL 1 (alias)
brief [topic] --level=priority           # LEVEL 2 (alias)
brief [topic] --level=deep-cover         # LEVEL 3 (alias)
sources [topic]                          # Extract source list only
expand [section]                         # Deepen coverage of specific section
simplify [section]                       # Reduce complexity for broader audience
voice [profile]                          # Override automatic voice selection
status                                   # Check operation progress
```

---

## Archive Protocol

Before initiating new operations:
1. Check Archive for existing dossiers on topic
2. Check source cache for previously vetted materials
3. Identify reusable intelligence from related operations
4. Note what has changed since prior reconnaissance

---

## Sample Operations

**FLASH operation (Technical):**
```
research "zero-trust network architecture" --level=flash
```

**PRIORITY operation (Humanitarian, voice override):**
```
research "cash transfer programming in conflict zones" --level=priority --voice=field-coordinator
```

**DEEP COVER operation (Policy):**
```
research "AI regulation frameworks comparison: EU AI Act vs US approach" --level=deep-cover
```

---

## Directory Structure

```
research_cell/
├── CLAUDE.md                 # This file (Operations Manual)
├── ARCH.md                   # Technical Architecture
├── DEV_PLAN.md               # Development Roadmap
│
├── backend/                  # Command Center (FastAPI)
│   ├── api/                  # Secure endpoints
│   ├── agents/               # Operative implementations
│   ├── prompts/              # Operative instruction files
│   ├── templates/            # Dossier templates by classification
│   └── services/             # PDF extraction, search, storage
│
├── frontend/                 # Secure Terminal (React)
│   └── src/
│       ├── components/       # Console, Archive, Vault
│       ├── hooks/            # Encrypted channel management
│       └── stores/           # State management
│
├── k8s/                      # Kubernetes/Rancher manifests
├── helm/                     # Helm chart (optional)
│
├── style/
│   └── guide.md              # House style reference
│
├── data/
│   ├── briefs/               # Dossier storage
│   ├── cache/                # Intelligence cache
│   └── research_cell.db      # Operations database
│
├── docker-compose.yml        # Local deployment
├── Dockerfile.backend        # Command Center container
├── Dockerfile.frontend       # Terminal container
│
└── tests/
```

---

## Development Notes

- [ ] Create operative prompt files in `backend/prompts/`
- [ ] Develop dossier templates for each classification level
- [ ] Extract full style guide to `style/guide.md`
- [ ] Establish source caching strategy
- [ ] Define inter-operative communication protocol
- [ ] Configure container orchestration
- [ ] Design terminal UI with agency aesthetic

---

*End of Operations Manual*

```
┌──────────────────────────────────────────────────────────────────┐
│  "The truth is rarely pure and never simple." — Oscar Wilde     │
│                                                                  │
│  But we get as close as verification allows.                     │
└──────────────────────────────────────────────────────────────────┘
```
