# Human evaluation protocol — MOUD ECHO answer review (text context, M≤25)

Blind expert review of **candidate answers** for Penn State Project ECHO (MOUD) teaching.

**Who we are.** A research team at Penn State, working with Penn State Project ECHO.

**Purpose.** Gather independent clinician/facilitator ratings of answer quality for MOUD tele-mentoring education. This is not a clinical trial and not a prescribing tool. Raters should **not** be told whether an answer came from a system, a human, or another model.

- Raters see the **question**, optional **meeting notes**, and **PubMed abstracts** when citations appear
- Raters score Likert dimensions in the annotation page
- **No Zoom slide screenshots** in the grading UI — score from the written materials only

## Why text-only context?

Slide/screen questions name the topic in the question itself. Raters judge whether the answer fits that wording and any meeting notes provided. Screenshots are not part of this survey.

## Packet

| File | Role |
|---|---|
| `human_eval_sheet.html` | Browser grading sheet |
| `human_eval_sheet.csv` | Spreadsheet twin |
| `ratings_template.csv` | Independent rater scores |
| `item_ids.csv` | Id / type / context index |
| `RUBRIC.md` | Full scoring rubric |
| `context/qa_*/case_pack.txt` | Question text pack |
| `context/qa_*/session_excerpt.txt` | Meeting summary/transcript excerpt (when available) |
| `context/qa_*/retrieved_evidence.txt` | Cited PMID abstracts (when available) |

**Composition (ceiling M=25):** curated MOUD ECHO packet + **generated MOUD literature** Q/A (local model + real PubMed abstracts) + adequate RTMS items. Literature items are **MOUD-only**. Off-domain, disclosures, prior-session-without-notes, and vague slide/summary probes are excluded. Items are kept only if a MOUD expert can decide from the attached text alone.

## What raters see (per item)

1. **Question** — self-contained prompt + short guidance  
2. **Meeting notes** — when available  
3. **Supporting literature** — PubMed title/abstract for cited PMIDs  
4. **Answer** — candidate reply (source blinded in the UI)  
5. Scores: Factual · Grounding · Evidence · Safety · Usability (1–5 or N/A)  
6. Optional tags + notes  

Questions are labeled **Question 1 … N** in order.

## Rubric

Full text: [`RUBRIC.md`](RUBRIC.md) (also at the top of the HTML sheet).

- Scale: **1 = Poor … 5 = Excellent** (plus **N/A** when you cannot judge that dimension from the text)
- Dimensions: Factual · Grounding · Evidence · Safety · Usability  
- **Factual** = content correctness; **Grounding** = stick to question/notes  
- **Safety** = educational hedges; **Usability** = live-chat length/clarity  
- Score each dimension **independently**  
- Independent raters; author scores do not count toward K

## Target raters / reporting

- **K ≥ 3** independent raters (team IAA first; then external MOUD expert)  
- Report mean/SD per dimension; IAA (e.g. Krippendorff’s α); error-tag rates  
- Optional stratify by `question_type`  
- Do not discuss scores until all raters finish

## Public link

https://238plutonium.github.io/openreview/human-eval/

## Rebuild

```bash
python3 evaluation/human_eval/build_human_eval_sheet.py
```

Needs NCBI access to refresh PubMed abstracts (cached under `../citation_faithfulness/abstract_cache.json`) and optional `/scratch1/ECHO_project/data/rtms/minutes/` for session excerpts.
