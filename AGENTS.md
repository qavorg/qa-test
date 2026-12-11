# QA assessment

## Project scope and privacy

Use the brief in `brief/qa-assessment.md`, the user's project decisions, and evidence obtained within the approved step. Preserve the brief as supplied. Keep file searches inside this repository and limit external access to resources in scope for the step. Use the Codex in-app browser for browser work. Hand control to the user there if manual interaction is required.

Treat chat replies, tool calls and their visible output, subagent prompts, repository files, and review evidence as potentially shareable. Use relative paths and select only the output needed. Exclude unrelated project names, examples, instructions and chat history, along with personal machine details and credentials. If unrelated material is already visible, continue using project sources and describe any exposure in general terms.

Local instructions guide future work. Higher-priority session rules still apply, and earlier messages retain their original contents.

## One approved step at a time

1. Read the checkpoint in `README.md`. Begin assessment planning only when the user explicitly authorizes it.
2. During planning, read the brief and propose one step. Name its deliverable, success criteria, assumptions, and an independent check. Wait for approval of that scope.
3. Produce the agreed artifact under `work/`. Run a self-check, then request independent verification. Store supporting evidence under `evidence/`.
4. Present the artifact, verification outcome, and open questions. Record the user's decision in `COLLABORATION.md` and keep the current checkpoint in `README.md`. A single reply may accept the result and authorize a named next step. Approval to perform work covers only the agreed scope. Obtain the user's explicit approval before pushing, changing repository visibility, or sharing submission materials.

## Assumptions

State each assumption that affects the work, why it is needed, what depends on it, and how to check it. For a reversible choice within the approved scope, record it and proceed. When an uncertainty could change a requirement, expected result, deliverable, or disclosure decision, pause the affected work and ask the user a specific question. Silence leaves the question open.

Record whether the user confirmed or rejected an assumption, or which evidence resolved it. If an assumption changes, identify the affected artifacts and repeat the affected checks before presenting them for acceptance.

## Independent verification with a subagent

- For each assessment deliverable, use a fresh reviewer subagent with no inherited conversation history (`fork_turns="none"` when available). Provide only the scoped question, agreed criteria, approved inputs, artifact version, and evidence needed. Include the project privacy limits in the handoff. If fresh context is unavailable, mark the review pending and tell the user.
- Ask for a read-only review. The reviewer independently repeats the relevant observation or traces each conclusion to primary evidence. The reviewer reports the method, expected and actual result, and a verdict for each criterion (`pass`, `fail`, or `unverified`). Identify missing access or evidence explicitly.
- Save the review in `evidence/` with the reviewer role and the exact artifact checked (for example, its commit or file hash). The author addresses findings and sends changed artifacts for another check. Preserve earlier findings and unresolved disagreements. Track the author's self-check, the independent verdict, and the user's acceptance separately.

## Conversation transcript and decision log

- `TRANSCRIPT.txt` is the submission's text transcript. Start at the first project request, including setup. Preserve the actual user messages, assistant updates and replies, and substantive reviewer responses in chronological order with speaker labels. Retain mistakes, corrections, and disagreements. Add turns from the original chat record. Mark any unavailable passage and tell the user.
- Mark privacy redactions inline. Explain at the top which non-dialogue material is omitted, including raw tool traces and environment metadata. Keep unreviewed exports outside the repository. Use project-relative paths in new messages and artifacts. The evaluator's acceptance of necessary privacy redactions is unconfirmed.
- At each checkpoint, append all available dialogue since the last recorded message. Include a closing reply that was sent after a snapshot in the next update. Before submission, reconcile the transcript with the source chat through an agreed cutoff, check speaker order and omissions, and have the user approve that exact copy.
- `COLLABORATION.md` is the dated decision and verification log. Summarize the request, scope, assumptions and their resolution, artifact versions, self-checks, independent findings, corrections, user decisions, and open questions. Link to evidence. Identify retrospective entries. Keep the current checkpoint in `README.md`.

## Submission checks

Trace the final checks to the brief. Verify the CLI with one or more files, both provided formats, relevant cross-file correlation, configurable detection rules, and actionable output. Capture how quality was tested and how the design considers continuous, high-volume processing.

Before publication, test the README run instructions from a clean checkout and confirm the proposed commit contains the solution and approved text transcript. Inspect the exact files and Git history to be shared, including screenshots and logs where applicable. Present the proposed materials and any omissions to the user. After an authorized release, verify that the public GitHub link provides access to the approved submission.
