# 01 - Regulation: EU, US, and UK

> Reference snapshot: `2026-12`. This is a simplified orientation summary, **not legal advice**. Statutes, guidance, thresholds, and effective dates change and are subject to amendments and court decisions. Always verify the current official text and involve qualified counsel before relying on a finding.

---

## 1. How to Determine Applicability

Assess every system along five axes before naming any instrument:

1. **Role:** Do you develop/place the system or model on the market (provider) or use it under your own authority (deployer)? Do you import, distribute, or embed it in a product?
2. **Territory:** Where is the organization established, where is the system placed on the market or put into service, and where are affected people or data subjects located?
3. **Nature of the system:** Is it an AI system, a general-purpose AI (GPAI) model, an automated decision system, or conventional software?
4. **Risk tier:** Prohibited, high-impact/high-risk, limited/transparency, minimal? Any automated decision about a person?
5. **Data and sector:** Personal data, special-category data, children, or a regulated sector (employment, education, health, finance, essential services, public sector)?

Output format for each instrument:

```text
| Instrument | Jurisdiction | Applicability | Role | Rationale | Verify by |
| ...        | EU/US/UK     | APPLIES / LIKELY / UNKNOWN / NOT_APPLICABLE | provider / deployer / ... | ... | YYYY-MM-DD |
```

Rules:
- `APPLIES` requires confirmed territory, role, and scope facts from the user or repository evidence.
- `LIKELY` = strong indicators but one key fact is unconfirmed; state the missing fact.
- `UNKNOWN` = insufficient information; record the question to ask.
- `NOT_APPLICABLE` = a specific scope exclusion is confirmed (state which).

---

## 2. European Union

### 2.1 EU AI Act (Regulation (EU) 2024/1689)

**Risk tiers and obligations (orientation):**

| Tier | Examples (indicative) | Core obligations |
| :--- | :--- | :--- |
| Prohibited practices | Social scoring, manipulative techniques exploiting vulnerabilities, untargeted facial-image scraping, emotion inference in workplace/education, certain biometric categorisation and real-time remote biometric identification | Do not place on market or use. Narrow exceptions require legal review. |
| High-risk systems | Safety components of regulated products (Annex I); Annex III uses such as employment/worker management, education, essential services/credit, biometrics, migration, justice | Risk management system, data governance, technical documentation, logging, transparency and instructions for use, human oversight, accuracy/robustness/cybersecurity, quality management system, conformity assessment, CE marking and EU database registration where applicable |
| Limited/transparency risk | Chatbots or synthetic content interacting with people, deepfakes, emotion recognition (non-prohibited) | Transparency and disclosure notices, labelling of synthetic content |
| Minimal risk | Spam filters, AI in games, most internal productivity tools | No mandatory AI Act obligations; other law (e.g. GDPR) still applies |
| GPAI models | General-purpose models placed on the EU market | Technical documentation, copyright policy, training-content summary; systemic-risk models add evaluation, adversarial testing, incident reporting, cybersecurity |

**Phased application (verify current status and any amendments):**
- Entry into force: 1 August 2024.
- Prohibitions and AI-literacy duties: 2 February 2025.
- GPAI model obligations: 2 August 2025.
- Most Annex III high-risk obligations: 2 August 2026.
- Annex I product-embedded high-risk obligations: 2 August 2027.
- Legacy systems and some public-sector provisions have transition periods; confirm applicability dates for the specific system.

**Indicative administrative fines (verify current article):** up to EUR 35M or 7% of worldwide annual turnover for prohibited practices; EUR 15M or 3% for most other obligations; EUR 7.5M or 1% for supplying incorrect information. SME reductions may apply.

**Key point for the audit:** the AI Act does not replace GDPR or sector law. A high-risk AI Act system will almost always also require a GPDR assessment if it processes personal data.

### 2.2 GDPR (Regulation (EU) 2016/679) and related data law

Applies to processing of personal data of people in the EU/EEA (or EU establishment) in connection with offering goods/services or monitoring behaviour.

Check at minimum:
- **Lawful basis** (Art. 6), plus Art. 9 condition for special-category data.
- **Transparency** (Arts. 12-15): notice, meaningful information about automated decision-making logic.
- **Automated decision-making** (Art. 22): human intervention, express consent or contract necessity, right to contest.
- **DPIA** (Art. 35): mandatory for high-risk processing, including large-scale profiling, special-category data, or systematic monitoring; AI Act high-risk systems generally need one.
- **Data protection by design and by default** (Art. 25), processor agreements (Art. 28), records of processing (Art. 30), security (Art. 32), breach notification (Art. 33/34).
- **Transfers** outside the EU/EEA (Chapter V) and DPO appointment where required (Art. 37).
- Training data provenance and lawful reuse; scraping and copyright/licensing aspects.

Related EU instruments that may apply depending on the organization and context:
- **NIS2 Directive (EU) 2022/2555:** cybersecurity risk management and incident reporting for essential and important entities; check transposition deadlines and entity scope.
- **DORA (EU) 2022/2554:** ICT risk and third-party requirements for financial entities.
- **ePrivacy Directive**, **Digital Services Act**, **Digital Markets Act**, **Product Liability Directive reform**, and EU sector rules (medical devices, financial services, consumer protection). Treat as context flags, not as automatic APPLIES findings.
- EU AI Act **fundamental rights impact assessment (FRIA)** obligations for certain public/private deployers, where the conditions are met.

---

## 3. United States

### 3.1 Federal landscape

There is **no single comprehensive federal AI statute** equivalent to the EU AI Act. Federal obligations are a patchwork of:

- **FTC Act Section 5:** unfair or deceptive practices; the FTC has acted on deceptive AI claims, unfair automated decision systems, and AI-enabled fraud.
- **Civil-rights and employment law:** Title VII, ADA, ADEA, and EEOC guidance on automated employment decision tools.
- **Sector regulators and laws:**
  - Health: HIPAA, FDA rules for AI-enabled medical devices / software as a medical device (SaMD).
  - Financial services: CFPB (fair lending, adverse action notices), SEC, banking regulators, FCRA and ECOA.
  - Education: FERPA.
  - Children: COPPA.
  - Consumer credit: FCRA/ECOA adverse-action and explainability requirements.
- **Federal agency internal use:** OMB memoranda and agency-specific AI policies for federal agencies; these change between administrations and are not generally binding on private companies.
- **Voluntary standards:** NIST AI Risk Management Framework and Generative AI Profile (see `02-standards-and-frameworks.md`). Voluntary does not mean risk-free: regulators increasingly reference NIST in enforcement and procurement expectations.

Verify current federal leadership guidance and agency actions at audit time, as federal policy shifts quickly.

### 3.2 State and local landscape (fast-moving; verify each)

State AI laws vary in scope, effective dates, and litigation status. Start with a documented check rather than assumptions:

- **Colorado AI Act (SB 24-205):** high-risk AI systems used in consequential decisions; obligations on developers and deployers include risk-management programs, impact assessments, consumer notices, disclosure of AI use, and reporting to the Attorney General (verify effective date, amendments and scope).
- **California:** CCPA/CPRA automated-decisionmaking technology (ADMT) regulations (verify final status), AI training-data and provenance transparency laws, and sector-specific employment rules.
- **Utah, Texas, Illinois, New York City and others:** state AI statutes, bias-audit laws, AI-in-employment rules, and AI-specific consumer protection laws (for example NYC Local Law 144 bias audits, Illinois automated employment decision rules).
- **Sector / activity-specific:** employment screening, housing, credit scoring, insurance, education, and children's privacy often trigger existing federal and state law even where no AI statute applies.

**Recommended output:** do not list every state as `APPLIES`. Ask where users and decision subjects are located; flag only states where the system is offered or used, with `LIKELY` or `APPLIES` and the facts supporting it.

---

## 4. United Kingdom

The UK does **not** have a single horizontal AI Act. Its framework is principles-based and regulator-led, layered on existing data, consumer, sector, and human-rights law.

### 4.1 Cross-cutting principles (UK government / regulators)

The five principles commonly used for AI regulation:
1. **Safety, security, and robustness**
2. **Transparency and explainability**
3. **Fairness**
4. **Accountability and governance**
5. **Contestability and redress**

They are applied by existing regulators (ICO, FCA, PRA, CMA, MHRA, Ofcom, EHRC, etc.) within their remits rather than through a single AI regulator.

### 4.2 Data protection and sector law

- **UK GDPR + Data Protection Act 2018:** essentially mirrors EU GDPR obligations (lawful basis, transparency, DPIA, automated decision-making, rights, security, ICO engagement). Reforms may change details; verify the current status of UK data protection legislation.
- **ICO AI guidance:** guidance on AI and data protection, explainability, fairness, and accountability; treat as regulatory expectations, not optional best practice.
- **Sector rules:** FCA (Consumer Duty, SM&CR, operational resilience, model governance), MHRA (medical devices), CMA (foundation models oversight), Ofcom (online safety), and employment/equality law.
- **Voluntary assurance:** the UK government and AI Security Institute promote voluntary assurance and evaluation practices; no mandatory AI certification scheme is in force as of the snapshot. Verify the latest UK AI regulation publications.

---

## 5. Sector and Cross-Border Flags

Regardless of AI-specific law, check whether the system touches:

- **Employment / education:** automated hiring, promotion, grading, or admissions -> civil-rights/equality rules, bias testing, human review.
- **Credit / financial inclusion:** adverse-action notices, explainability.
- **Health / child safety:** device law, clinical validation, COPPA/HIPAA.
- **Public benefits / essential services:** human dignity, contestability, public procurement rules.
- **Critical infrastructure / cybersecurity:** NIS2, DORA, sector cybersecurity obligations.

---

## 6. Quick Applicability Checklist

- [ ] EU: Is the provider/deployer established in the EU, or is the system offered or used in the EU?
- [ ] EU: Is the system prohibited, high-risk (Annex I/III), limited/transparency, or minimal?
- [ ] EU: Does it process personal data (GDPR), and is a DPIA/FRIA required?
- [ ] US: What state(s) are users/decision subjects in, and is a consequential decision involved?
- [ ] US: Does a federal or state sector rule apply (HIPAA, FCRA, Title VII, FERPA, COPPA)?
- [ ] UK: Does UK GDPR apply, and which sector regulator(s) supervise the activity?
- [ ] Any jurisdiction: Is the activity prohibited or restricted (biometrics, emotion inference, manipulative design)?

---

> **Reminder:** findings in this module are advisory and dated. Record the source, the role assumption, the applicability level, and the "verify by" date in every audit output.
