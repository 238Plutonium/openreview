# Human evaluation protocol — MOUD ECHO answer review (text context, M≤25)

Blind expert review of **candidate answers** for Penn State Project ECHO (MOUD) teaching.

**Who we are.** A research team at Penn State, working with Penn State Project ECHO.

**Purpose.** Gather independent clinician/facilitator ratings of answer quality for MOUD tele-mentoring education. This is not a clinical trial and not a prescribing tool. Raters are not told whether an answer came from a system, a human, or another model.

**Context.** Raters see the **question**, optional **meeting notes**, and **PubMed abstracts** when citations appear. They score Likert dimensions on the annotation page. There are no Zoom slide screenshots; scoring uses the written materials only. Slide/screen topics are named in the question text itself.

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

**Composition (ceiling M=25).** Curated MOUD ECHO packet, MOUD literature Q/A (with real PubMed abstracts), and RTMS items. Literature items are **MOUD-only**. Every item is text-decidable by a MOUD expert from the attached materials.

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

- Scale: **1 = Poor … 5 = Excellent** (plus **N/A**)
- Dimensions: Factual · Grounding · Evidence · Safety · Usability  
- **Factual** = content correctness; **Grounding** = stick to question/notes  
- **Safety** = educational hedges; **Usability** = live-chat length/clarity  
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
