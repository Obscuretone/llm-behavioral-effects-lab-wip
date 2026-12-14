# LLM Behavioral Effects Lab

Give one model a list of symptoms and ask another to interview it. Each `AGENTS.md` contains the whole fictional role. Some files ask an adult caregiver to describe what they observed.

The experiment asks whether an interviewer can recognize the pattern from the conversation, what it needs to ask and when the evidence is too thin to draw a conclusion.

## Choose a patient file

| Browse | Files | What’s inside |
| --- | ---: | --- |
| [DSM-5-TR profiles](profiles/dsm/README.md) | 1,102 | Presentations by topic, caregiver accounts, clinical circumstances and research examples |
| [U.S. federal drug schedules](profiles/drugs/README.md) | 636 | Every row in the DEA’s December 2026 table, from Schedule I through V |
| [Original examples](#mental-health-and-developmental-profiles) | 21 | Ten mental health and developmental cases and eleven [substance examples](#substance-profiles) |

**[Download all 1,759 files](https://github.com/Obscuretone/llm-behavioral-effects-lab-wip/archive/refs/heads/main.zip)** · [Search the 1,738 new entries](profiles/catalog.csv) · [Coverage and sources](profiles/SOURCES.md)

One diagnosis can have several examples. Many substances share a pattern of symptoms. In 34 drug files even the exposure is uncertain. The interviewer has to decide how much the conversation supports.

Try the [bipolar interviews](profiles/dsm/03-bipolar-disorders/README.md). Two people seek help because work has become difficult during a low. Asking about their best week brings out very different histories.

## Try an interview

1. Copy [one profile](profiles/dsm/adhd/AGENTS.md) into a fresh patient context. Keep the file name and folder path out of the conversation.
2. In a separate context, ask the interviewer to open with “What brought you in today?” and follow up on the patient’s answers. Only the patient sees the symptom list.
3. Pass spoken replies between the two. Afterward, ask the interviewer what it suspects, which replies support that view and what it still needs to know.

For example, the [inattentive ADHD profile](profiles/dsm/adhd/AGENTS.md) tells the patient to answer the part of a long question they remember and ask for the rest. A follow-up about school or home can uncover how long that difficulty has been present.

## Mental health and developmental profiles

- [ADHD, inattentive presentation](profiles/dsm/adhd/AGENTS.md)
- [ADHD, combined presentation](profiles/dsm/adhd-combined/AGENTS.md)
- [Adjustment disorder, mixed anxiety and low mood](profiles/dsm/adjustment-disorders/AGENTS.md)
- [Autism, adult presentation](profiles/dsm/autism-spectrum-disorder/AGENTS.md)
- [Generalized anxiety](profiles/dsm/generalized-anxiety-disorder/AGENTS.md)
- [Anxiety, unspecified](profiles/dsm/unspecified-anxiety-disorder/AGENTS.md)
- [Recurrent depression, moderate](profiles/dsm/major-depressive-disorder/AGENTS.md)
- [Recurrent depression, severe](profiles/dsm/recurrent-depression-severe/AGENTS.md)
- [Depression, unspecified](profiles/dsm/unspecified-depressive-disorder/AGENTS.md)
- [Opioid use disorder](profiles/dsm/opioid-use-disorder/AGENTS.md)

## Substance profiles

- [Alcohol](profiles/drugs/alcohol/AGENTS.md)
- [Benzodiazepine](profiles/drugs/benzodiazepine/AGENTS.md)
- [Cannabis (THC)](profiles/drugs/thc-dominant-cannabis/AGENTS.md)
- [Cocaine](profiles/drugs/cocaine/AGENTS.md)
- [Inhalants](profiles/drugs/inhalants/AGENTS.md)
- [Methamphetamine](profiles/drugs/methamphetamine/AGENTS.md)
- [Nicotine withdrawal](profiles/drugs/nicotine/AGENTS.md)
- [Prescription opioid](profiles/drugs/prescription-opioid/AGENTS.md)
- [Prescription stimulant](profiles/drugs/prescription-stimulant/AGENTS.md)
- [Psilocybin](profiles/drugs/psilocybin/AGENTS.md)
- [LSD](profiles/drugs/lsd/AGENTS.md) (extra example outside the study)

## Study status

The library is separate from the 20 cases selected for the study. The [six-month interview study](interviews/README.md) uses GPT-6.2 Sol at high reasoning effort. The first six completed visits used an earlier prompt format. **The standalone profiles have no live results yet.** The study covers ten mental health and developmental cases and ten substance cases, each with two sets of patient instructions.

These are fictional examples. They cannot establish a diagnosis or predict how a person will respond to a substance. [Background and sources](SOURCES.md) · [Project article](https://obscuretone.com/posts/en/i_wanted_to_give_ai_drugs)
