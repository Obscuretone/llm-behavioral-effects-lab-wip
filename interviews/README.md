# Simulated patient interviews

This study tests whether detailed instructions help a language model portray a fictional patient consistently over six monthly interviews. Each case runs twice. One version gives the patient a file called `AGENTS.md` with instructions tailored to the role. The other uses [general instructions](neutral-patient.md). The patient gets the same facts both times.

**6 of 240 visits complete** as of December 13, 2026. Both versions of one fictional case completed three visits. No human patients took part.

You can [check your own transcripts](#check-your-own-transcripts) for speaker order and length. The study transcripts, case scripts and grading keys are private, so you can’t reproduce the grades from this folder. The [offline score-card replay](../README.md) is a separate experiment.

## Results from the first case

The first case describes a fictional adult with adjustment disorder. After each visit, the model playing the assessor gave that as its leading explanation. The model grading the interviews judged both portrayals consistent with the script.

| Patient instructions | Matching assessments | Words in visits 1, 2 and 3 | Visit 4, excluded |
| --- | ---: | --- | ---: |
| Case-specific | 3/3 | 6,057 / 6,101 / 6,143 | 4,903 words |
| General | 3/3 | 6,000 / 6,036 / 6,095 | 3,946 words |

Both fourth visits stopped early. With only one case, it’s too soon to say whether either prompt works better.

## How the study works

The interviewer sees only its instructions and the conversation. After each visit an assessor reads the dialogue so far and proposes an explanation or identifies missing evidence. A grader checks the assessment against the case reference and the patient’s answers against the scripted facts.

GPT-6.2 Sol with high reasoning effort plays all four roles in separate calls. Independent review is pending.

The plan covers ten mental health cases and ten substance cases. The substance interviews haven’t started. They will track what the interviewer recognized before the patient named a substance, whether it asked about timing and what the assessor could support afterward.

## Check your own transcripts

Use Python 3.10 or newer and one UTF-8 JSON Lines file per fictional visit. Each line represents one turn. Start with `Clinician` and alternate with `Participant`.

```jsonl
{"speaker":"Clinician","text":"What would you like to talk about today?"}
{"speaker":"Participant","text":"I keep losing track of appointments."}
```

This example shows one exchange. A complete visit ends with the participant and contains at least **24 exchanges and 6,000 words** across both speakers.

From the repository root, pass six distinct files in month order. Replace the example filenames with your own.

```sh
python3 interviews/check_visits.py \
  month-01.jsonl month-02.jsonl month-03.jsonl \
  month-04.jsonl month-05.jsonl month-06.jsonl
```

The [checker](check_visits.py) prints each file’s exchange count, word count and completion status. It checks structure and length only.

| Exit code | Meaning |
| --- | --- |
| `0` | All six visits are complete. |
| `1` | At least one visit is incomplete. |
| `2` | Check the file list, JSON, speaker order or missing dialogue. |

<details>
<summary>Earlier experiments</summary>

An earlier GPT-5.4 pilot completed six visits per prompt for the same case. The model grader found exact matches on 3 of 6 visits with detailed instructions and 4 of 6 with general instructions. The background facts changed before the current run, so the results are separate.

A different experiment tested how much earlier history helps an assessor interpret a written excerpt. Each of six cases appeared twice, once with earlier history and once with the final visit alone. A reviewer counted answers that fit the evidence, including justified decisions to withhold judgment.

| Evaluator | With history | Final visit only |
| --- | ---: | ---: |
| GPT-6.2 Sol in Codex | 4/6 | 3/6 |
| GPT-5.4 via API | 6/6 | 2/6 |

Both the model and the interface changed between runs. One reviewer supplied these provisional grades.

</details>
