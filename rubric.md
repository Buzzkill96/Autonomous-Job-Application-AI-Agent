# Fit-Scoring Rubric (0–100)
_Example rubric tuned for a B2B / CX / AI-insights Product Manager profile. Edit the domains and weights to match yours._

Score every job from its **full** job description, not just the title. Write the score and reasons to `tracker.csv`.

## Hard filters (any one fails → SKIP, no score needed)
- Posted more than 48 h ago (see the exception in profile.md → Preferences).
- Outside India, or requires work authorisation elsewhere.
- Title is Senior PM, Lead PM, Group PM, Principal, Director, Head of Product, or VP.
- Requires 10+ years, or 6+ years of *formal PM title* experience.
- Not actually a product role (sales, pre-sales, "product support", project coordinator, data entry, BPO team lead with a "product" label).
- Requires a CS degree or hands-on coding as a core duty.
- Already applied to the same company + title in the last 60 days (check tracker.csv).
- Stated salary maximum is below the minimum in profile.md.

## Weighted score
| Factor | Weight | Full marks when… |
|---|---|---|
| Domain overlap | 25 | B2B, customer experience, CX/CRM/support tech, VOC/feedback, e-commerce/marketplace, payments/reconciliation, quality/ops tooling, AI/LLM insight products |
| Core PM skills match | 25 | JD stresses discovery, problem sizing, PRDs/requirements, prioritisation, UAT/launch, stakeholder management, metrics |
| Experience-level fit | 20 | Asks 3–8 years, APM/PM level, accepts product-adjacent backgrounds |
| Tools & data | 10 | SQL, Python, Power BI/Tableau, analytics, A/B basics |
| AI angle | 10 | LLM/GenAI/RAG/evals mentioned (an AI side project is a differentiator) |
| Location preference | 10 | NCR 10 · Bangalore 8 · Hyderabad 6 · other India/remote 5 |

**Deduct** 5–15 points for each must-have the candidate clearly lacks (e.g., "owned P&L", "shipped mobile apps as PM", "deep API/platform experience", a specific domain like healthtech or gaming).

## Decision
| Score | Action |
|---|---|
| **≥ 80** | Tailor resume → apply (after Phase 1 calibration ends) |
| **65–79** | Tailor resume → put in `review_queue.md` for approval |
| **< 65** | Skip; log the main reason |

## Output format per job (in tracker.csv `reasons` column)
`+ B2B CX tooling, + discovery/PRD heavy, + NCR; − wants 5y PM title (−10)`
