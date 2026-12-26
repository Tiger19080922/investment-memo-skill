<h1 align="center">Investment Memo Skill for Claude</h1>

<p align="center"><b>Give Claude a startup's name. Get a sourced venture capital investment memo that makes a clear call: invest, pass or wait.</b></p>

<p align="center">
  <a href="LICENSE"><img alt="MIT licence" src="https://img.shields.io/badge/licence-MIT-1A56DB"></a>
  <a href="https://github.com/Tiger19080922/investment-memo-skill/actions/workflows/check.yml"><img alt="Checks" src="https://github.com/Tiger19080922/investment-memo-skill/actions/workflows/check.yml/badge.svg"></a>
  <a href="https://github.com/Tiger19080922/investment-memo-skill/releases"><img alt="Latest release" src="https://img.shields.io/github/v/release/Tiger19080922/investment-memo-skill"></a>
</p>

**Investment Memo is a free, open-source agent skill for Claude that does startup due diligence and writes the memo.** It researches the company, founders, product, customers, rivals and market. It records where every claim came from, works out what to pay, argues against itself, then delivers a Word document and a PDF. It is made for venture capital investors, angels, scouts and students of venture capital.

<p align="center"><img src="docs/assets/sample-memo.png" width="720" alt="First page of a sample investment memo: recommendation, headline numbers and a question-and-answer investment summary"></p>
<p align="center"><i>Output of the skill's own document builder. The company and its numbers are invented.</i></p>

## Quick start

In Claude Code, run these two commands:

```
/plugin marketplace add Tiger19080922/investment-memo-skill
```

```
/plugin install investment-memo@investment-memo-skill
```

Then ask in plain words:

```
Write an investment memo on <company>. We are a $100M seed fund. Use public sources only.
```

Claude asks for anything it still needs, such as your fund size, the round terms or a deck. Then it starts.

[Other ways to install](#install) · [What you get](#what-you-get) · [How it works](#how-it-works) · [Questions](#frequently-asked-questions)

## What you get

| File | What it is |
|---|---|
| `<Company>_Investment_Memo.docx` and `.pdf` | The memo, usually 14 to 25 pages plus appendices |
| `ledger.jsonl` | One row per claim: source, link, date, and whether it is a fact, a press report or the company's own word |
| `model/` | Market size, return cases, price range and cheque size, with charts |
| `research/` | Notes by topic, including what could not be found |
| `brief.md` | The thesis, the strongest case against it, and what would change the decision |

The memo answers fifteen questions: problem, solution, competition, moat, market size, why now, outside forces, founders, team, product, traction, business model, price and amount, returns, and risks.

## Why it is different

Many AI-written memos fill a template and sound positive in every box. This skill is built against that.

- **Nothing is forced.** "No moat yet" and "timing is not the point" are valid answers. So is a memo that says pass.
- **Competition starts with what customers do today.** The real rival is often a habit, a spreadsheet or a phone call, not another startup.
- **A moat must be a mechanism.** "Trust", "brand" and "first mover" do not count unless the memo shows how they stop a better-funded rival.
- **The price is explained.** Why $24M and not $33M, where to walk away, and how much to put in.
- **Sources are graded.** The company's word is never written as a fact. Claims that would change the decision must be opened again before they are used.
- **It attacks its own memo.** A script checks the form. Then Claude scores the memo as a hostile partner and fixes what fails.

<p align="center"><img src="docs/assets/valuation-views.png" width="600" alt="Startup valuation chart comparing five views of pre-money price, with a fair price of $24M and a walk-away price of $33M"></p>
<p align="center"><i>Five views of one price, from the skill's valuation model. Invented inputs.</i></p>

## How it works

```mermaid
flowchart LR
  A[Intake] --> B[Research] --> C[Verify] --> D[Think] --> E[Write] --> F[Attack] --> G[Deliver]
  C -. thin evidence .-> B
  F -. weak section .-> D
```

1. **Intake.** Confirms the company, your fund, the round and any private files. Checks whether your fund already owns a rival.
2. **Research.** Company, people, video, code, customers, rivals, market and law.
3. **Verify.** Opens key sources again, joins copies of one press release, and shows conflicting numbers side by side.
4. **Think.** Problem, competition, timing, risks, team and price, worked through before any writing.
5. **Write.** Plain language for a partner who has seen none of the research.
6. **Attack.** Automatic checks, then a score out of 80 and up to three rounds of fixes.
7. **Deliver.** Word and PDF, with every page looked at.

## Install

### Claude Code, as a plugin

Use the [quick start](#quick-start) commands, or run these in a terminal:

```bash
claude plugin marketplace add Tiger19080922/investment-memo-skill
```

```bash
claude plugin install investment-memo@investment-memo-skill
```

To call it by name, type `/investment-memo:investment-memo`.

### Claude app or claude.ai

1. Download `investment-memo.zip` from the [latest release](https://github.com/Tiger19080922/investment-memo-skill/releases/latest).
2. Upload it where you manage skills in Claude's settings. Your plan or organisation decides whether uploads are allowed.
3. Start a chat and ask for an investment memo.

### Other coding agents

The skill uses the open `SKILL.md` format. The `skills` command-line tool can copy it into the agents it supports:

```bash
npx skills add Tiger19080922/investment-memo-skill --skill investment-memo
```

It has been used in Claude Code only. Other agents may lack some of the tools it expects.

### By hand

```bash
git clone https://github.com/Tiger19080922/investment-memo-skill.git
```

```bash
mkdir -p ~/.claude/skills && cp -R investment-memo-skill/skills/investment-memo ~/.claude/skills/
```

Installed this way, the command is `/investment-memo`.

### Requirements

| Needed for | Install |
|---|---|
| Word file and charts | Python 3 and `python3 -m pip install python-docx matplotlib` |
| PDF and page check | [LibreOffice](https://www.libreoffice.org/) and Poppler (`pdftoppm`) |
| Reading public code (optional) | [GitHub CLI](https://cli.github.com/), signed in |
| YouTube transcripts by script (optional) | `python3 -m pip install youtube-transcript-api` |

Without the optional tools the skill does what it can and lists what it did not cover.

## How to use it

Prompts that work well:

```
Should we invest in <company>? They are raising $5M at $25M pre-money. The deck is in ~/Downloads/deck.pdf.
```

```
Here is my memo on <company>. Check every claim, then rewrite the competition and moat sections.
```

```
Write only the "why now" section for <company>. If timing is not the point, say so.
```

**Tips for a better memo**

- Give your fund size and usual cheque. The price and cheque depend on them.
- Add call notes, customer references or a data room. Public research alone cannot prove demand.
- Choose **solo** research to use less of your plan. **Full** research runs several agents at once and costs much more.
- Read the rows in `ledger.jsonl` marked `critical`. Those carry the decision.

## Privacy and safety

- Deck figures, customer names and call notes are never put into a web search or another website.
- Memos are saved in `investment_memos/`, which the skill hides from git.
- It never sends messages, fills in forms, or gets round logins, paywalls or CAPTCHAs.
- LinkedIn is read in your own browser only if you say yes for that memo. LinkedIn restricts automated reading.
- It reads a startup's public code. It never runs it.

These are instructions the model follows, not a technical lock. Check what it does with sensitive material.

## Limits

- A memo is only as good as its evidence. Early startups publish little, so many figures are the company's own claims.
- AI makes mistakes. Open the sources behind any claim that matters before you act.
- Transcripts made by machine often mishear names and numbers.
- It is not financial, legal or investment advice.

## Test results

Six short writing tasks with invented companies, three runs each, with and without the skill, on 26 December 2026. Another Claude model or a text rule marked each finished section.

| Task | With the skill | Without |
|---|---|---|
| Recommendation for a company with one prototype and no revenue | 19 of 24 | 12 of 24 |
| Competition when the real rival is a habit | 17 of 18 | 13 of 18 |
| No direct rival, and risks special to the company | 19 of 21 | 17 of 21 |
| "Why now" when nothing has changed | 21 of 21 | 14 of 21 |
| Traction when sources disagree | 21 of 21 | 18 of 21 |
| Moat when the pitch says "trust" | 18 of 18 | 18 of 18 |
| **All checks** | **115 of 123** | **92 of 123** |

What this shows: the skill mostly helps a section read as finished, stay short, avoid generic risks and reach a view when there are few facts. On the moat task there was no difference. The early-stage task is the weakest: two of its three memos did not put a number on value that nobody has measured. Results move by a few checks from run to run, the marking is not perfect, and the tests cover single sections. They do not measure a full memo's research, or whether its call was right. The cases are in [`evals/`](evals), so you can run them yourself.

## Frequently asked questions

### What is an investment memo?

An investment memo is a document that explains whether a fund should invest in a company, at what price, and why. It covers the problem, product, market, competition, team, traction, valuation, returns and risks. Partners use it to make and record the decision.

### Can Claude write a venture capital investment memo?

Yes. With this skill installed, ask Claude for an investment memo on a startup. It researches the company, grades each source, builds the valuation and writes a Word and PDF memo. A person should still check the key claims and make the decision.

### How is this different from asking Claude without the skill?

The skill gives Claude a fixed research path, an evidence file, a valuation model, rules for judging competition and moats, and automatic checks. Without it, you need to ask for each of those yourself.

### How does it value an early-stage startup?

It compares several views: the share investors usually buy, similar rounds, the price the next round would need, and the highest price that still earns the fund's target return. It then gives an opening price, a fair price and a walk-away price, and names which limit decides.

### Does it need a pitch deck or an API key?

No. It can work from public sources alone. A deck, call notes or a data room make the memo stronger. You need a Claude plan or other access to Claude, but no separate API key for the research scripts.

### Is my deck kept private?

The skill tells Claude never to put private material into searches or other websites. The files stay in your project folder. Claude itself still processes what you give it, under the terms of your Claude plan.

### Is it free?

Yes. The skill is free under the MIT licence. Your normal Claude usage still applies, and full research uses a lot of it.

### Can I change it to match my fund?

Yes. Edit `references/memo-structure.md` for the sections, `references/scoring.md` for what you value, and `references/valuation.md` for your price rules.

## What is in this repository

```
skills/investment-memo/
  SKILL.md          the workflow
  references/       guides for problem, competition, moat, team, valuation, risks and style
  scripts/          valuation model, memo checker, Word builder, YouTube and GitHub research
  assets/           worked valuation example, invented data
evals/              test cases for Claude's plugin evaluator
examples/           sample output, invented data
```

## Contributing

Issues and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md). The most useful report is a sentence from a memo that was wrong, vague or forced, with what it should have said.

## Licence

[MIT](LICENSE). To cite this project, see [CITATION.cff](CITATION.cff).
