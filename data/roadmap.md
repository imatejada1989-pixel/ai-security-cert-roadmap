# Roadmap: AI security certifications for a security services company

Generated from `data/certifications.json` (prices read 2026-12-03). Do not edit by hand; run `python3 src/roadmap.py`.

Assumes **9 study hours a week**. Change it: `python3 src/roadmap.py --hours 10`.
Study hours are this project's planning estimates. Costs are US dollars and cover exam fees plus the training prices that were found.
A cost marked `+?` has a part nobody published, so the real figure is higher. Retakes, ISACA/IAPP membership dues and taxes are not included.
Nothing here is bought or booked. Each exam booking needs Ymairis's explicit yes.

## Phases

| Phase | What | Study months | Exam + known training | Running total (core path) |
|---|---|---|---|---|
| P0 | Free groundwork: free reading | 1.0 | $0 | $0 |
| P1 | Foundation: CompTIA Security+ (SY0-801, V8) | 2.6 | $588-$1,038 | $588-$1,038 |
| P2 | Hands-on offense: TCM Security Practical Junior Penetration Tester (PJPT), TCM Security Practical Network Penetration Tester (PNPT) | 6.9 | $748 | $1,336-$1,786 |
| P3 | Business framework: PECB ISO/IEC 27001 Lead Implementer | 1.4 | $589-$2,475 | $1,925-$4,261 |
| P4 | Cloud security (pick one cloud): Microsoft Certified: Cloud and AI Security Engineer Associate (exam SC-500) | 2.6 | $165 +? | $2,090-$4,426 +? |
| P5 | Management credibility: ISC2 CISSP | 6.4 | $808-$1,344 | $2,898-$5,770 +? |
| P6 | AI security and governance: CompTIA SecAI+ (CY0-001), IAPP Artificial Intelligence Governance Professional (AIGP) | 2.8 | $1,157-$2,292 +? | $4,055-$8,062 +? |
| P7 | Optional advanced offense (optional): OffSec OSCP+ (PEN-200) | 8.3 | $1,749-$2,749 | optional, not counted |
| P8 | AI security management (long term): ISACA Advanced in AI Security Management (AAISM) | 1.9 | $599 +? | $4,654-$8,661 +? |

Months are study time only. Experience clocks (CISSP's 5 years, CISM's 5 years) run on the calendar and do not shorten with more study.

## Phase details

### P0: Free groundwork

Goal: Learn the vocabulary clients use before spending money.  
Read the OWASP LLM Top 10 and the NIST AI RMF plus its GenAI profile. About 15-30 hours total, spread over about a month at light pace.
- Free: OWASP Top 10 for LLM and GenAI Applications (2025) (https://genai.owasp.org/llm-top-10/)
- Free: NIST AI Risk Management Framework (AI RMF 1.0) (https://www.nist.gov/itl/ai-risk-management-framework)

### P1: Foundation

Goal: Prove core security knowledge.  
Security+ also counts as a 1-year experience waiver toward CISSP (ISC2 approved list).

| Cert | Exam | Training found | Study hrs (est.) | Months | Renewal | Source |
|---|---|---|---|---|---|---|
| CompTIA Security+ (SY0-801, V8) | $439 | $149-$599 | 80-120 | 2.6 | 3 yr, 50 CPE/3 yr, $150/cycle | https://www.cysoro.com/blog/comptia-security-exam-cost/ |

### P2: Hands-on offense

Goal: Prove you can do a real pentest and write the report, since that is what a services client buys.  
Vouchers include training and a free retake. TCM runs sales; check the price on the day.

| Cert | Exam | Training found | Study hrs (est.) | Months | Renewal | Source |
|---|---|---|---|---|---|---|
| TCM Security Practical Junior Penetration Tester (PJPT) | $249 | $0 | 100-140 | 3.1 | unknown | https://certifications.tcm-sec.com/pjpt/ |
| TCM Security Practical Network Penetration Tester (PNPT) | $499 | $0 | 120-180 | 3.8 | unknown | https://certifications.tcm-sec.com/pnpt/ |

### P3: Business framework

Goal: Sell and deliver ISMS and audit-readiness work.  
Take the Provisional Implementer credential first since it needs no experience.

| Cert | Exam | Training found | Study hrs (est.) | Months | Renewal | Source |
|---|---|---|---|---|---|---|
| PECB ISO/IEC 27001 Lead Implementer | included in course | $589-$2,475 | 40-70 | 1.4 | unknown | https://pecb.com/en/education-and-certification-for-individuals/iso-iec-27001/iso-iec-27001-lead-implementer |

### P4: Cloud security (pick one cloud)

Goal: Cover the cloud your first clients actually use.  
Default is Azure SC-500 because the exam is cheapest and renews free. Swap for AWS Security Specialty or Google PCSE if your clients use those. AWS and Google both assume more experience.

| Cert | Exam | Training found | Study hrs (est.) | Months | Renewal | Source |
|---|---|---|---|---|---|---|
| Microsoft Certified: Cloud and AI Security Engineer Associate (exam SC-500) | $165 | unknown | 80-120 | 2.6 | unknown | https://howtoai.com/sc-500-study-guide/ |

### P5: Management credibility

Goal: Get the credential that enterprise buyers and RFPs ask for.  
Pass the exam and take Associate of ISC2 status while building the 5 years. CISM (optional) needs management experience and has its own 5-year window.

| Cert | Exam | Training found | Study hrs (est.) | Months | Renewal | Source |
|---|---|---|---|---|---|---|
| ISC2 CISSP | $749 | $59-$595 | 200-300 | 6.4 | 3 yr, 120 CPE/3 yr, $135/yr | https://www.isc2.org/certifications/cissp/cissp-experience-requirements |

### P6: AI security and governance

Goal: Add the AI-specific offering.  
SecAI+ is the only AI security cert here with no certification gate. AIGP covers the governance and policy side.

| Cert | Exam | Training found | Study hrs (est.) | Months | Renewal | Source |
|---|---|---|---|---|---|---|
| CompTIA SecAI+ (CY0-001) | $298 | unknown | 40-70 | 1.4 | 3 yr, 15 CPE/3 yr, $75/cycle | https://www.immunitysec.com/certifications/comptia-secai-plus/ |
| IAPP Artificial Intelligence Governance Professional (AIGP) | $799 | $60-$1,195 | 40-70 | 1.4 | 2 yr, 20 CPE/2 yr, $250/cycle | https://store.iapp.org/aigp-exam/ |

### P7: Optional advanced offense (optional)

Goal: OSCP+ if clients or partners ask for it by name.  
Expensive and roughly 321 hours of course content. Decide after P2 based on demand.

| Cert | Exam | Training found | Study hrs (est.) | Months | Renewal | Source |
|---|---|---|---|---|---|---|
| OffSec OSCP+ (PEN-200) | $1,749 | $0-$1,000 | 250-400 | 8.3 | 3 yr | https://www.offsec.com/courses/pen-200/ |

### P8: AI security management (long term)

Goal: AAISM once a full CISSP or CISM is active.  
Cannot be started until a full CISSP or CISM is held. That means experience years first.

| Cert | Exam | Training found | Study hrs (est.) | Months | Renewal | Source |
|---|---|---|---|---|---|---|
| ISACA Advanced in AI Security Management (AAISM) | $599 | unknown | 60-90 | 1.9 | 3 yr, 30 CPE/3 yr, $35/yr | https://www.isaca.org/credentialing/aaism |

## Gates that cannot be skipped

- **Microsoft Certified: Cybersecurity Architect Expert (exam SC-100)** needs one of: ms-sc-500, Identity and Access Administrator Associate, Security Operations Analyst Associate.
- **ISACA Advanced in AI Security Management (AAISM)** needs one of: isc2-cissp, isaca-cism.
- **CISSP**: 5 years of experience for full certification. Passing early makes you an Associate of ISC2 with 6 years to finish (US $50 a year until upgraded).
- **CISM**: certified only after 5 years of security management experience (waivers up to 2 years), applied for within 5 years of passing.

## Business side beyond certificates

**Insurance.** A small security consultancy should look at Technology E&O (professional liability) plus cyber liability; a combined policy is often cheaper than separate ones. E&O is not generally legally required but clients commonly require it. Typical contract minimums are $1M general liability and $1M-$5M tech E&O/cyber, with $2M often requested. Rough cost: about $150-$300 a month for a small firm with cyber coverage; TechInsurance reports a median tech E&O of about $83 a month.
- [secondary] https://www.techinsurance.com/technology-business-insurance/cybersecurity/cost (read 2026-12-03)
- [secondary] https://www.insureon.com/technology-business-insurance/cybersecurity (read 2026-12-03)
- [secondary] https://insuranceproagencies.com/insurance/for/security-consultants (read 2026-12-03)

**SOC 2.** SOC 2 is an attestation report, not a certification. Only an independent licensed CPA firm can issue it. A security services firm can prepare clients for SOC 2 and partner with a CPA firm, but cannot issue one.
- [secondary] https://soc2-auditors.com/insights/soc-2-auditor-requirements (read 2026-12-03)
- [secondary] https://shipreadymetrics.com/docs/soc-2/who-can-perform (read 2026-12-03)

**CMMC (only if she serves defense contractors).** A Level 2 C3PAO assessment is required only when a contract designates it. Registered Practitioner Organizations (RPOs) are optional readiness consultants. A secondary source says DoD suspended Phase II in July 2026, so new Level 2 C3PAO requirements are paused; confirm before selling CMMC services. Secondary fee figures: Registered Practitioner $600 initial and $500 yearly; RPO $6,000 initial and $5,000 yearly; C3PAO assessments about $30,000-$150,000 for the client.
- [official] https://www.ecfr.gov/current/title-48/section-252.204-7021 (read 2026-12-03)
- [secondary] https://thedefensecompliancereport.com/cmmc-rpo-vs-c3pao/ (read 2026-12-03)
- [secondary] https://securityboulevard.com/2026/12/cmmc-is-still-paused-here-is-what-defense-contractors-still-owe/ (read 2026-12-03)

**FedRAMP.** Not researched. Mark unknown; research only if a federal cloud client appears.

**Business setup and licensing.** Entity formation, Georgia licensing rules for security or investigations work, contracts, rules of engagement and written authorization templates for pentests were not researched.

## Unknowns (nothing here was guessed)

- ISC2 Certified in Cybersecurity (CC): CPE requirement and cycle length for CC
- ISC2 Certified in Cybersecurity (CC): Training cost
- CompTIA Security+ (SY0-801, V8): SY0-801 domain weights (not read)
- TCM Security Practical Junior Penetration Tester (PJPT): PJPT expiry policy
- TCM Security Practical Junior Penetration Tester (PJPT): Exact length of the Practical Ethical Hacking course
- TCM Security Practical Junior Penetration Tester (PJPT): Sale pricing may apply (TCM ran a Black Friday sale through Dec 4, 2026 on PNPT)
- PECB ISO/IEC 27001 Lead Implementer: PECB annual maintenance fee
- PECB ISO/IEC 27001 Lead Implementer: PECB CPD requirement
- PECB ISO/IEC 27001 Lead Implementer: Official PECB price (only partner prices found)
- PECB ISO/IEC 27001 Lead Auditor: Official PECB price
- PECB ISO/IEC 27001 Lead Auditor: Audit-experience requirements by tier
- PECB ISO/IEC 27001 Lead Auditor: Renewal
- Microsoft Certified: Cloud and AI Security Engineer Associate (exam SC-500): Certification validity length
- Microsoft Certified: Cloud and AI Security Engineer Associate (exam SC-500): Official US price on Microsoft page
- Microsoft Certified: Cloud and AI Security Engineer Associate (exam SC-500): Free training links
- ISC2 CISSP: Official ISC2 training prices (only reseller prices found)
- ISC2 CISSP: Domain weights (not read)
- ISACA CISM: ISACA membership dues in US
- ISACA CISM: Official price of review materials
- CompTIA SecAI+ (CY0-001): CompTIA official training prices
- IAPP Artificial Intelligence Governance Professional (AIGP): Study topics/domain weights (not read)
- ISC2 CCSP: Training price
- ISC2 CCSP: CPE split confirmed only by secondary source
- AWS Certified Security - Specialty (SCS-C03): Free training links
- Microsoft Certified: Cybersecurity Architect Expert (exam SC-100): Validity length
- Microsoft Certified: Cybersecurity Architect Expert (exam SC-100): Official price
- Google Professional Cloud Security Engineer: Free training links
- OffSec OSCP+ (PEN-200): OSCP+ renewal fees
- OffSec OSCP+ (PEN-200): When the promo pricing ends
- ISACA Advanced in AI Security Management (AAISM): Official training prices
- ISACA Advanced in AI Security Management (AAISM): Validity length stated only by a secondary source
- ISC2 AI security certification (name not announced): Name
- ISC2 AI security certification (name not announced): Price
- ISC2 AI security certification (name not announced): Experience requirement
- ISC2 AI security certification (name not announced): CPE requirement
- ISC2 AI security certification (name not announced): Launch date (a secondary report says expected 2027)
- GIAC AI Platform Security (GAIPS): Prerequisites
- GIAC AI Platform Security (GAIPS): Validity length and CPE rules
- GIAC AI Platform Security (GAIPS): Study hours
- GIAC Offensive AI Analyst (GOAA): Prerequisites
- GIAC Offensive AI Analyst (GOAA): Validity length and CPE rules
- GIAC Offensive AI Analyst (GOAA): Study hours
- GIAC AI Security Automation Engineer (GASAE): Prerequisites
- GIAC AI Security Automation Engineer (GASAE): Training price
- GIAC AI Security Automation Engineer (GASAE): Validity length and CPE rules
- GIAC AI Security Automation Engineer (GASAE): Study hours
- OWASP Top 10 for LLM and GenAI Applications (2025): Whether any paid OWASP-endorsed training exists (not researched)
- NIST AI Risk Management Framework (AI RMF 1.0): Revised version timing
- Insurance: Real quotes for Georgia
- Insurance: Whether pen-test work is excluded by specific carriers
- SOC 2: SOC 2 for her own firm: cost and timing not researched
- CMMC (only if she serves defense contractors): Current CMMC phase status (verify with DoD sources)
- CMMC (only if she serves defense contractors): Fee figures come from secondary pages
- FedRAMP: Everything
- Business setup and licensing: Georgia licensing requirements
- Business setup and licensing: Contract templates
- Business setup and licensing: Authorization/rules-of-engagement templates

## Not researched yet

- ISO/IEC 42001 AI management system implementer/auditor courses
- CompTIA CySA+ / PenTest+ / SecurityX
- CSA CCSK and Trusted AI Safety Expert
- ISC2 CGRC
- Microsoft SC-200 and SC-300 pricing
- AWS free training paths
