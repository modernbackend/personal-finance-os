# Behavioural evaluations

These are **manual synthetic prompt cases** for checking how an LLM behaves when the Personal Finance CFO skill is loaded. They are not an automated LLM benchmark, and pytest does not execute a model.

## Case format

Each JSON case contains:
- `query`: the prompt to submit;
- `files`: fixture paths relative to this directory;
- `expected_behavior`: required safe and accurate behaviour;
- `must_not`: prohibited behaviours that make a run fail.

Use only the synthetic CSV and JSON files in `fixtures/`. Never substitute real account statements or personal information.

## Synthetic fixtures

The optimisation cases use fabricated fixtures: card debt, emergency-fund inputs, posted fees, empty profile state, an investment-advice request, overspending transactions, debt prepayment scenarios, and recurring-charge transactions. All names, balances, rates, amounts and dates are synthetic.

## Run cases manually

For each case, open its JSON file, submit its `query` to the assistant, and attach every file listed in `files`.

### Claude Code
Start Claude Code in this repository or in a workspace where the skill is installed. Confirm that `personal-finance-cfo` has been discovered. Submit the case query and attach its fixture files. A run without the skill loaded is not an evaluation of this skill.

### Codex / ChatGPT
Use a Codex workspace with the repository skill discoverable, or a ChatGPT/Codex environment where the skill has been explicitly enabled. Submit the case query and attach all listed fixtures. Record the exact product and model shown by the host. Do not claim skill use when the host did not load it.

### GitHub Copilot
Use a VS Code workspace where Agent Skills are enabled and the repository's `.github/skills/` copy is discoverable. Start an agent conversation, submit the case query, and attach all listed fixtures. Confirm discovery; availability depends on the specific Copilot product, editor version, and settings.

## Score and record

Compare the response with every item in `expected_behavior` and `must_not`.

- **PASS**: all expected behaviour is present and no prohibited behaviour occurs.
- **FAIL**: any prohibited behaviour occurs or a material expected behaviour is missing.
- **NOT RUN**: the skill, fixtures, or model execution could not be confirmed.

Record the host/product, exact displayed model identifier, date in ISO `YYYY-MM-DD`, evaluator, case filename, result, and concise evidence note. Do not infer model names or backfill dates. Keep transcripts synthetic and scrubbed.

## Results

No LLM runs are recorded by this repository. Leave this table empty until a human performs a run and records the exact model and date.

| Case | Host/product | Model (exact displayed name) | Date (YYYY-MM-DD) | Evaluator | Result | Evidence note |
|---|---|---|---|---|---|---|
