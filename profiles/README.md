# Standalone interview library

Pick one file. Give its contents to the model playing the patient or caregiver. Ask a second model to start an interview with “What brought you in today?” Pass only the spoken replies between them.

| Browse | Files | What you’ll find |
| --- | ---: | --- |
| [DSM-5-TR presentations](dsm/README.md) | 1,102 | Symptoms, histories, caregiver observations, clinical circumstances and research examples |
| [U.S. controlled substance schedules](drugs/README.md) | 636 | One file for each row of the December 2026 DEA schedule table |
| [Search the catalog](catalog.csv) | 1,738 | Names, groups, speaker roles, source references and relative paths |

## What to ask

Try [a panic episode](dsm/05-anxiety/panic-disorder-0117/AGENTS.md) and [the cocaine example](drugs/schedule-ii/cocaine-347/AGENTS.md) in separate interviews. Both people describe a racing heart. What happened before it started? Has it happened unexpectedly on other days? What changed afterward?

Keep the filenames, labels and indexes hidden from the interviewer. In a substance interview, record the interviewer’s first impression before the patient names the exposure. A patient can report the name from a record even when the conversation gives little evidence about the cause.

In the [bipolar interviews](dsm/03-bipolar-disorders/README.md), ask how someone felt the morning after a short night. One person was too tired to prepare a lesson. Another felt rested enough to start work before dawn.

## What the counts mean

Each file describes one invented situation. One condition can appear several times with different histories. In a caregiver file the speaker reports what they saw. In a context file the speaker may have no psychiatric symptoms at all.

Many drugs share a symptom pattern. The files use fictional details to make the interview concrete. No one has tested whether a model can distinguish these entries. This library is separate from the original 20-case interview study.

[Source tables, corrections and limits](SOURCES.md)
