#ai_safety_reporting_system
Deployment Link:[https://aisafetyreportingsystem-k4fzwhq5yvdsydxycjq3ay.streamlit.app/]
 1. Dashboard / Overview

When the app opens:

```text
GENAR
AI-Powered Evidence-Grounded Safety Reporting

Product: Bisoprolol
Reporting Period: 2024-12-27 → 2025-12-26

────────────────────────────────────────────

Total Cases        Serious Cases       Non-Serious
   1,024               1,023                1

Expedited Cases    Dataset Rows
   1,023               1,068
```

Then:

```text
Dataset Status
✓ Dataset loaded
✓ Schema validated
✓ Dates validated
✓ Case IDs validated
✓ Analysis completed
```

---

# 2. Data Quality

Show what the system discovered from the CSV.

```text
DATA QUALITY

CSV Rows                         1,068
Unique Safety Reports            1,024
Duplicate Rows                   ...
Missing Reaction Values          ...
Missing Age Values               ...
Missing Country Values           ...

Reporting Period
27 Dec 2024 → 26 Dec 2025

Serious Cases                    1,023
Non-Serious Cases                1
Expedited Cases                  1,023
```

This demonstrates that you didn't blindly feed the CSV to an LLM.

---

# 3. Safety Analysis

This should be one of the main pages.

### Case Summary

Show:

* Total cases
* Serious
* Non-serious
* Expedited
* Serious percentage

### Age Distribution

Example:

```text
Age Group              Cases

<18                       X
18–44                     X
45–64                     X
65–74                     X
75+                       X
Unknown                   X
```

Use a chart.

### Sex Distribution

```text
Male       X
Female     X
Unknown    X
```

### Country Distribution

Show the top countries.

### Outcomes

Show the actual outcomes found in the dataset.

---

# 4. Reaction Analysis

This is important.

Show:

### Top Reactions

```text
Rank   Reaction                  Cases

1      Acute kidney injury       XX
2      Drug ineffective          XX
3      Cerebral haemorrhage      XX
...
```

**Important:** these numbers should be calculated from the CSV, not copied from the example.

Then:

### Top Serious Reactions

Same idea, but restricted to serious cases.

---

# 5. Trends

Show a monthly chart:

```text
Monthly Case Volume

Dec | ███
Jan | █████
Feb | ███████
Mar | █████
...
```

Then have an **Important Observations** section.

For example, if the data supports it:

> Case volume increased from X cases in January to Y cases in March.

But don't let the AI automatically say:

> "This represents an emerging safety signal."

Instead:

> "This numerical pattern may warrant review."

---

# 6. 15-Day / Expedited Cases

Show:

```text
15-Day Alert / Expedited Analysis

Total expedited cases: 1,023

Serious:       X
Non-serious:   X

Fatal outcomes:       X
Non-fatal outcomes:   X
```

Also provide a case table:

| Case ID | Reaction | Serious | Outcome | Country | Date |
| ------- | -------- | ------- | ------- | ------- | ---- |

Again, **only show fields actually present in the CSV**.

---

# 7. AI-Generated Report

This is where your LLM comes in.

Have a page like:

```text
AI-GENERATED REPORT

✓ Evidence packet created
✓ Narrative generated
✓ Claims validated

────────────────────────────

Narrative Summary and Analysis

During the reporting period, 1,024 unique cases
were received. Of these, 1,023 were classified
as serious and 1 case was classified as
non-serious.

The most frequently reported reaction was
[reaction based on actual analysis].

...
```

The important thing is that every number comes from the deterministic analysis.

---

# 8. Evidence Traceability

**This is one of the strongest features you can demonstrate to the evaluator.**

Under each generated section, show:

```text
Evidence Used

CASE_TOTAL_001
Total cases: 1,024
Calculation: unique safetyreportid

SERIOUS_CASES_001
Serious cases: 1,023
Calculation: unique serious safety reports

TOP_REACTION_001
Top reaction: ______
Count: ______
```

Then:

```text
✓ All claims validated
```

or:

```text
⚠ 1 claim requires review
```

This visually proves your **grounding architecture**.

---

# 9. Human Review

Have a separate page:

```text
HUMAN REVIEW

Section:
Narrative Summary and Analysis

Generated Content:
────────────────────────────
[AI-generated section]
────────────────────────────

Evidence:
[Evidence IDs and values]

Validation:
✓ Numerical claims supported
✓ Dates supported
✓ Reaction names supported
✓ No unsupported regulatory claims

[ APPROVE ]    [ FLAG ]    [ REGENERATE ]
```

This directly satisfies the challenge's **human control** requirement.

---

# 10. Final Report

After approval:

```text
FINAL PADER-STYLE REPORT

[View Report]

[Download Markdown]

[Download DOCX]
```

The report should contain:

```text
1. Title Page

2. Introduction

3. Narrative Summary and Analysis

4. Summary Analysis of Cases

5. Reaction / Adverse Event Analysis

6. Serious Cases / 15-Day Alerts

7. Trends and Important Observations

8. History of Actions

9. Case Index / Listing

10. Limitations
```

---

# 11. What NOT to show as facts

This is very important for your project.

Don't display:

```text
❌ CCDS information
❌ Product-label assessment
❌ Expectedness / unlabelled status
❌ System Organ Class
❌ Causal relationship
❌ Regulatory actions
❌ Medical conclusions
```

unless the actual supplied data/materials provide them.

Instead show:

```text
Expectedness
Not assessed — product label/CCDS was not supplied.

SOC Analysis
Not available — SOC field was not supplied.

History of Actions
No history-of-actions information was supplied.
```

---

# 12. Best Streamlit navigation

I'd make your sidebar:

```text
GENAR
────────────────

📊 Dashboard
🔍 Data Quality
📈 Safety Analysis
💊 Reaction Analysis
📅 Trends
🚨 15-Day Alerts
🤖 AI Report
🔗 Evidence
👤 Human Review
📄 Final Report
```

This makes the project feel like a **real AI engineering system**, not just a CSV-to-text demo.

### The evaluator's journey becomes:

```text
Upload CSV
    ↓
See data validation
    ↓
See exact deterministic statistics
    ↓
See evidence
    ↓
See AI-generated interpretation
    ↓
See claim validation
    ↓
Approve
    ↓
Get final PADER-style report
```

**That is the output I would build in Antigravity.** It demonstrates almost every criterion in the challenge: AI fundamentals, context engineering, prompt design, architecture, grounding, human control, evaluation, and execution.
