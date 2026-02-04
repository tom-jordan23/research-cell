"""
Seed data script for Research Cell.
Creates sample dossiers for testing and demonstration.
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from db.init_db import init_database, async_session
from services.brief_store import BriefStore
from services.search_index import SearchIndex


# ═══════════════════════════════════════════════════════════════════════════
# SAMPLE DOSSIERS
# ═══════════════════════════════════════════════════════════════════════════

SAMPLE_DOSSIERS = [
    {
        "title": "Zero Trust Architecture for Small Nonprofits",
        "classification": "priority",
        "topic": "Cybersecurity",
        "content": """# Zero Trust Architecture for Small Nonprofits

## Executive Summary

Zero-trust architecture—authentication for every request—replaces perimeter security with continuous verification. For small nonprofits, implementation focuses on three achievable priorities:

1. **Identity-first access** using TOTP-based MFA with FreeOTP (open source, offline-capable) [1]
2. **Device trust** via Microsoft Intune ($6/user/month nonprofit pricing) or open-source alternatives [2]
3. **Microsegmentation** starting with cloud workloads [3]

## Background

The traditional "castle and moat" security model assumes threats originate outside the network perimeter. Once inside, users and devices move freely. This model fails in modern environments where:

- Remote work eliminates clear perimeter boundaries
- Cloud services distribute data across multiple providers
- BYOD policies introduce unmanaged devices
- Sophisticated attacks use compromised credentials

Zero trust operates on the principle: "never trust, always verify."

## Key Components

### Identity Verification

Every access request requires authentication, regardless of network location. Implementation options:

| Solution | Cost | Offline Support | Complexity |
|----------|------|-----------------|------------|
| FreeOTP | Free | Yes | Low |
| Duo | $3/user/month | Limited | Low |
| Okta | $6/user/month | Yes | Medium |

### Device Trust

Managed devices receive higher trust scores. Unmanaged devices face additional verification:

- Certificate-based authentication for managed devices
- Posture assessment for BYOD (OS version, encryption status)
- Conditional access policies based on device state

### Network Segmentation

Move away from flat networks toward microsegmented architectures:

- Isolate sensitive workloads (finance, HR, donor databases)
- Implement least-privilege network access
- Log all cross-segment traffic for anomaly detection

## Implementation Roadmap

1. **Phase 1**: Deploy MFA across all user accounts
2. **Phase 2**: Implement conditional access policies
3. **Phase 3**: Begin network segmentation with cloud workloads
4. **Phase 4**: Extend to on-premises infrastructure

## Recommendations

For organizations with limited IT resources:

1. Start with identity—MFA provides the highest security ROI
2. Use cloud-native security features before purchasing additional tools
3. Document everything; zero trust requires clear policy definitions
4. Train staff on the "why" behind additional authentication steps

## Sources

[1] NIST SP 800-207, Zero Trust Architecture (2020)
[2] Microsoft Nonprofit Pricing Guide (2025)
[3] CISA Zero Trust Maturity Model v2.0 (2024)
""",
        "sources": [
            {
                "title": "NIST SP 800-207: Zero Trust Architecture",
                "type": "government",
                "url": "https://csrc.nist.gov/publications/detail/sp/800-207/final",
                "scope": "Comprehensive framework for zero trust implementation",
                "utility": "Foundational reference for architecture decisions",
            },
            {
                "title": "Microsoft Nonprofit Pricing Guide",
                "type": "vendor",
                "url": "https://nonprofit.microsoft.com/",
                "scope": "Current pricing for Microsoft 365 and security tools",
                "utility": "Budget planning for Microsoft-based implementations",
            },
            {
                "title": "CISA Zero Trust Maturity Model v2.0",
                "type": "government",
                "url": "https://www.cisa.gov/zero-trust-maturity-model",
                "scope": "Maturity assessment framework across five pillars",
                "utility": "Self-assessment and roadmap planning",
            },
        ],
        "verification": {
            "status": "verified",
            "claims_checked": 12,
            "claims_verified": 12,
            "claims_unverified": 0,
            "verifier_notes": "All pricing verified as of January 2026. NIST and CISA references current.",
        },
    },
    {
        "title": "AI Regulation Frameworks: EU AI Act vs US Approach",
        "classification": "deep-cover",
        "topic": "Policy",
        "content": """# AI Regulation Frameworks: EU AI Act vs US Approach

## Executive Summary

The European Union and United States have adopted fundamentally different approaches to AI regulation. The EU AI Act—effective August 2025—establishes comprehensive, risk-based rules with significant penalties. The US relies on sector-specific guidance and voluntary frameworks. Organizations operating internationally must navigate both regimes.

## The EU AI Act

### Structure

The EU AI Act categorizes AI systems into four risk tiers:

1. **Unacceptable Risk** (Prohibited)
   - Social scoring by governments
   - Real-time biometric identification in public spaces (with exceptions)
   - Manipulation techniques targeting vulnerable groups

2. **High Risk** (Strict Requirements)
   - Critical infrastructure management
   - Employment and worker management
   - Access to essential services
   - Law enforcement applications
   - Immigration and border control

3. **Limited Risk** (Transparency Obligations)
   - Chatbots (must disclose AI nature)
   - Emotion recognition systems
   - Deepfake generators

4. **Minimal Risk** (No Specific Requirements)
   - AI-enabled video games
   - Spam filters
   - Most business applications

### Key Requirements for High-Risk Systems

| Requirement | Description |
|-------------|-------------|
| Risk Management | Ongoing identification and mitigation |
| Data Governance | Quality, relevance, and bias testing |
| Documentation | Technical documentation throughout lifecycle |
| Logging | Automatic recording of operations |
| Transparency | Clear information to users |
| Human Oversight | Ability for human intervention |
| Accuracy | Appropriate levels of performance |

### Penalties

- Up to €35 million or 7% of global annual turnover for prohibited practices
- Up to €15 million or 3% for other violations
- Up to €7.5 million or 1.5% for incorrect information

## The US Approach

### Current Framework

The US has no comprehensive federal AI legislation. Instead, regulation occurs through:

1. **Executive Orders**
   - EO 14110 (October 2023): Safety, security, and trustworthiness
   - Requires reporting for models trained above compute thresholds
   - Establishes AI Safety Institute within NIST

2. **Sector-Specific Regulation**
   - FDA: AI in medical devices
   - SEC: AI in financial services
   - FTC: Unfair and deceptive AI practices
   - EEOC: AI in employment decisions

3. **State-Level Action**
   - California: SB 1047 (vetoed but influential)
   - Colorado: AI Consumer Protection Act
   - Various state privacy laws affecting AI

### Voluntary Frameworks

- NIST AI Risk Management Framework (AI RMF)
- Voluntary commitments from major AI companies
- Industry self-regulation initiatives

## Comparative Analysis

| Dimension | EU AI Act | US Approach |
|-----------|-----------|-------------|
| Scope | Comprehensive, horizontal | Sectoral, vertical |
| Enforcement | Centralized with national authorities | Distributed across agencies |
| Penalties | Significant, revenue-based | Varies by sector |
| Flexibility | Prescriptive requirements | Principles-based guidance |
| Extraterritoriality | Applies to non-EU providers serving EU | Limited extraterritorial reach |

## Implications for Organizations

### EU-Focused Operations

1. Classify all AI systems by risk tier
2. Implement required safeguards for high-risk systems
3. Establish documentation and logging procedures
4. Designate responsible personnel for compliance
5. Prepare for conformity assessments

### US-Focused Operations

1. Monitor sector-specific guidance
2. Implement NIST AI RMF voluntarily
3. Watch state-level developments
4. Document AI governance practices proactively

### International Operations

Organizations serving both markets should:

1. Default to EU requirements as the stricter baseline
2. Map US sector requirements to EU risk categories
3. Build unified documentation systems
4. Establish cross-jurisdictional governance teams

## Key Debates

### Proportionality

Critics argue the EU approach may stifle innovation, particularly for startups lacking compliance resources. Supporters contend risk-based tiering addresses this by exempting most applications.

### Enforcement Challenges

Both regimes face questions about enforcement capacity. The EU must coordinate across 27 member states; the US must align multiple federal agencies.

### Defining "AI"

Both frameworks struggle with definitional boundaries. Overly broad definitions capture simple software; narrow definitions miss emergent risks.

## Sources

[1] Official Journal of the European Union, Regulation (EU) 2024/1689
[2] Executive Order 14110, Safe, Secure, and Trustworthy AI
[3] NIST AI Risk Management Framework 1.0
[4] Congressional Research Service, Artificial Intelligence: Overview and Policy Considerations
[5] Future of Life Institute, AI Policy Tracker
""",
        "sources": [
            {
                "title": "EU AI Act (Regulation 2024/1689)",
                "type": "legislation",
                "url": "https://eur-lex.europa.eu/eli/reg/2024/1689/oj",
                "scope": "Full text of the EU AI Act",
                "utility": "Primary source for EU requirements",
            },
            {
                "title": "Executive Order 14110",
                "type": "government",
                "url": "https://www.whitehouse.gov/briefing-room/presidential-actions/2023/10/30/executive-order-on-the-safe-secure-and-trustworthy-development-and-use-of-artificial-intelligence/",
                "scope": "US executive action on AI safety",
                "utility": "Current US federal policy baseline",
            },
            {
                "title": "NIST AI Risk Management Framework",
                "type": "government",
                "url": "https://www.nist.gov/itl/ai-risk-management-framework",
                "scope": "Voluntary US framework for AI risk management",
                "utility": "Practical implementation guidance",
            },
        ],
        "verification": {
            "status": "verified",
            "claims_checked": 24,
            "claims_verified": 23,
            "claims_unverified": 1,
            "verifier_notes": "Penalty amounts verified against official text. One claim about state legislation marked unverified pending final bill status.",
        },
    },
    {
        "title": "Cash Transfer Programming in Conflict Zones",
        "classification": "flash",
        "topic": "Humanitarian",
        "content": """# Cash Transfer Programming in Conflict Zones

## Key Takeaways

1. **Cash works in conflict**—evidence shows cash transfers are feasible and effective even in active conflict zones when properly designed
2. **Market functionality is the key constraint**—assess before programming
3. **Mobile money reduces risk** but requires network coverage and agent liquidity
4. **Protection must be integrated**—cash can create risks if not carefully targeted

## When Cash is Appropriate

Cash transfers are viable when:
- Markets are functioning (goods available, prices stable)
- Delivery mechanisms exist (banks, mobile money, agents)
- Security conditions allow distribution
- Recipients can safely access and use cash

## Key Risks

| Risk | Mitigation |
|------|------------|
| Diversion | Robust targeting, monitoring, complaints mechanisms |
| Price inflation | Market assessments, coordination with other actors |
| Protection | Safe distribution points, timing, denominations |
| Exclusion | Multiple registration channels, proxy recipients |

## Sources

[1] CaLP, Cash in Conflict Guidance (2024)
[2] ICRC, Cash Transfer Programming Guidelines
[3] Sphere Handbook, Cash and Voucher Assistance
""",
        "sources": [
            {
                "title": "CaLP Cash in Conflict Guidance",
                "type": "guidance",
                "url": "https://www.calpnetwork.org/",
                "scope": "Operational guidance for cash in conflict settings",
                "utility": "Practical implementation reference",
            },
        ],
        "verification": {
            "status": "verified",
            "claims_checked": 5,
            "claims_verified": 5,
            "claims_unverified": 0,
            "verifier_notes": "All claims verified against standard humanitarian guidance.",
        },
    },
]


async def seed_database():
    """Seed the database with sample dossiers."""
    print("╔══════════════════════════════════════════════════════════════════╗")
    print("║  RESEARCH CELL - SEEDING DATABASE                                ║")
    print("╚══════════════════════════════════════════════════════════════════╝")
    print()

    # Initialize database
    print("► Initializing database...")
    await init_database()

    # Create dossiers
    async with async_session() as session:
        store = BriefStore(session)

        for dossier in SAMPLE_DOSSIERS:
            print(f"► Creating dossier: {dossier['title'][:50]}...")
            await store.create_brief(
                title=dossier["title"],
                content=dossier["content"],
                classification=dossier["classification"],
                topic_name=dossier["topic"],
                sources=dossier.get("sources"),
                verification=dossier.get("verification"),
            )

    # Build search index
    print("► Building search index...")
    async with async_session() as session:
        store = BriefStore(session)
        briefs = await store.list_briefs(limit=100)

        full_briefs = []
        for brief in briefs:
            full = await store.get_brief_with_content(brief["id"])
            if full:
                full_briefs.append(full)

        index = SearchIndex()
        count = index.reindex_all(full_briefs)
        print(f"  Indexed {count} dossiers")

    print()
    print("╔══════════════════════════════════════════════════════════════════╗")
    print("║  SEEDING COMPLETE                                                ║")
    print("╚══════════════════════════════════════════════════════════════════╝")


if __name__ == "__main__":
    asyncio.run(seed_database())
