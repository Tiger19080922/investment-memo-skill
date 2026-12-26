# Contributing

**Report a weak memo.** Open an issue with the sentence that failed, why, and what a good one would say. Remove anything confidential first.

**Change the skill.**

1. Edit the files in `skills/investment-memo/`.
2. Do not add real company, fund or founder names. Examples must be invented.
3. Explain why a rule exists, not only what it is.
4. Run the checks:

```bash
python3 -m pip install -r requirements.txt
```

```bash
python3 skills/investment-memo/scripts/model.py valuation skills/investment-memo/assets/valuation_example.json /tmp/memo-check
```

```bash
claude plugin validate .
```

5. If you changed the writing guides, also run the test cases. They use your own Claude plan:

```bash
claude plugin eval . --allow-tools Write Edit
```
