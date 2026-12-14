# Simulated patient interviews

The study compares two ways to give a fictional patient the same history. One version lists the symptoms and how they affect everyday life. The other gives the patient the facts in plain prose with [general instructions](neutral-patient.md). The interviewer sees only its own instructions and the conversation.

## Standalone profiles

The patient in the first version gets a single [`AGENTS.md`](../README.md#mental-health-and-developmental-profiles). It contains the symptoms, their timing and any uncertainty the patient should preserve. The [substance profiles](../README.md#substance-profiles) also specify what to say if the interviewer asks about exposure. Distinguish what the interviewer noticed on its own from what it learned by asking.

The plan covers ten mental health and developmental cases and ten substance cases. Two versions of each case with six monthly visits each give 240 planned visits. The public examples use their own fictional details. The study cases and answer keys stay separate so the interviewer cannot read ahead.

GPT-6.2 Sol with high reasoning effort plays the patient and interviewer in separate calls. After each visit, a fresh assessment uses the conversation so far. Another call checks the assessment against the reference and the portrayal against the case facts.

## Earlier Sol interviews

**No interviews have been collected with the new standalone files.** The earlier run supplied the patient with a role prompt and a separate case history. As of December 13, 2026, three visits with each version of one adjustment disorder case were complete.

| Patient instructions | Assessments matching the reference | Words in visits 1, 2 and 3 | Visit 4, excluded |
| --- | ---: | --- | ---: |
| Case-specific | 3/3 | 6,057 / 6,101 / 6,143 | 4,903 words |
| General | 3/3 | 6,000 / 6,036 / 6,095 | 3,946 words |

The same model graded the six assessments and found both portrayals consistent with the case facts. This was one incomplete comparison. Neither fourth visit counts. No substance interviews have started. Independent review is pending.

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
