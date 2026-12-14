# Simulated interviews · December 13, 2026

Does a detailed patient role change what an interviewer can learn, given the same fictional history? Each case runs twice. One patient gets a case-specific `AGENTS.md`. The other gets [general instructions](neutral-patient.md). The interviewer sees only its own instructions and the dialogue. A separate call assesses the dialogue through each month.

The plan covers ten mental health cases and ten substance cases, each with two versions and six monthly visits. The current GPT-6.2 Sol High run completed **6 of 240 visits**, all from one adjustment disorder case. Both fourth visits stopped early.

| Patient instructions | Month 1 words | Month 2 | Month 3 | Month 4, excluded |
| --- | ---: | ---: | ---: | ---: |
| Case-specific | 6,057 | 6,101 | 6,143 | 4,903 |
| General | 6,000 | 6,036 | 6,095 | 3,946 |

The same model played each role in separate calls and graded the work. It marked all six assessments as exact matches and reported no fidelity concerns. These repeated observations from one fictional case cannot establish that the instructions perform equally well. Independent review is pending.

The [visit checker](check_visits.py) verifies speaker order, complete exchanges and length. A complete visit needs at least 24 exchanges and 6,000 spoken words. It cannot judge the quality of a conversation. The aggregate counts above come from the saved study. This package omits active case briefs, grading keys, and transcripts, so the score-card replay does not verify the interview grades.

## Other runs

An earlier GPT-5.4 pilot completed six visits in each version of the same case. The grader matched the reference in three visits with the detailed profile and four with general instructions. The background facts changed before the current run.

In a separate test of six pairs of written excerpts, one reviewer found support for 4 of 6 responses with history and 3 of 6 with the final visit alone in Codex. For GPT-5.4 through the API, those counts were 6 of 6 and 2 of 6. The model and interface both changed. These grades remain provisional.

No substance interviews have started in the current study. The planned scoring distinguishes what the interviewer raised before disclosure, whether it asked about exposure and timing, and whether the later assessment was supported by the dialogue.
