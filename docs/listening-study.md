# Proposed blinded listening evaluation (not conducted)

## Objective

Evaluate naturalness, pronunciation and intelligibility of available engines on the versioned Persian/English original corpus. Compare only engines that actually generated the same prompt and language. This is a proposed study protocol, not human data, clinical testing or an endorsement.

## Design

- Recruit consenting adult native/fluent speakers of each language; document locale, hearing eligibility, device conditions and familiarity with mixed-language terms. Determine the sample size using a pilot and uncertainty target, not a fabricated power claim.
- Use randomized anonymous clip IDs and counterbalanced order within language. Retain the engine/voice mapping in a separate restricted file; do not reveal it until the scoring dataset is frozen.
- Normalize playback loudness consistently without changing speed or speech content. Record the processing settings. Preserve genuine originals and hashes.
- Ask listeners to score naturalness and pronunciation on anchored 1–5 scales (1 = highly unnatural or many errors; 5 = natural/accurate). Ask a separate intelligibility task to transcribe without showing the source first; compare to the transcript using a documented normalization scheme.
- Present the reference text after transcription for pronunciation review. Predefine acceptable alternative readings for dates, numerals, abbreviations and code-switching with fluent reviewers.
- Include repeat clips to estimate within-listener consistency; randomize repeats and avoid revealing identity.

## Analysis

Report per-engine/language sample sizes, distributions, participant-level summaries and confidence intervals. Account for repeated ratings within listener and prompt, report missing ratings and exclusions, and control multiplicity for prespecified paired comparisons. Avoid declaring one engine globally superior. Report limitations of voice choice, corpus size, language and playback conditions.

## Ethics and provenance

Obtain appropriate consent and institutional review where required; store pseudonymous ratings separately, minimize personal data and avoid publishing audio with uncertain redistribution rights. Record corpus version, source commit, engine/package versions, voice and model revision, audio hashes, sample processing, randomization seed and any deviations.

No participants have been recruited and no ratings have been collected. Do not populate MOS or pronunciation accuracy until actual evaluation data exist.

## Local blinding packet

After reviewing permissions, prepare a **private** packet using `python -m examples.prepare_listening_study --report quality-results/full/report.json --output quality-results/listening-packet --seed 20261207`. The script verifies sample hashes, randomizes anonymous clip IDs, leaves all ratings empty, and separates the organizer mapping from listener files. Normalize loudness and design per-listener counterbalancing before the actual study; this packet is not an ethics approval or completed study. Do not publish the clips or share them with participants until output rights have been established.
