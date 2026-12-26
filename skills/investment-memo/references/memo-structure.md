# Memo structure

Main memo: usually 14 to 25 pages, 5,000 to 9,000 words. About a third of it goes to the problem, the solution and rivals together. Length must come from depth of reasoning, not from more facts. Appendices have no limit. Section order can change to put the deciding question earlier. Every topic is covered, but a topic where nothing material was found gets a sentence or two, not an invented page. Headings are plain questions or nouns.

```markdown
# <Company>: Investment Memo
*<Author> · <Month Year> · Prepared for <fund>*

What it does, for whom. Status in one line. **I recommend <fund> lead/join/pass ... with $X at $Y pre-money, for Z%.** The reason in one sentence. The strongest objection in one sentence.

## <Company> at a glance
:::stats
2022 | FOUNDED
City | HEADQUARTERS
$3M | RAISED TO DATE
20 | CUSTOMERS (CLAIMED)
:::
:::timeline
Mar 2024 | Pre-seed, $300K | One line on why it mattered.
:::

## Investment Summary
:::summary
Q1 | Is the market large enough for a big return?
1.1 | Is there a problem? | **Yes.** ...
1.2 | How many have it? | ...
1.3 | What would they pay? | ...
1.4 | How big is it? | ...
1.5 | Why now? | The verdict, including "not yet" or "it is not about timing"
Q2 | Can <Company> win the share needed?
2.1 | Is the team placed to win? | ...
2.2 | Does the product work? | ...
2.3 | Is there real demand? | ...
2.4 | Can rivals be beaten? | ...
2.5 | What is the moat? | Name the mechanism, or say there is none yet
Q3 | Do we earn a strong return at this price?
3.1 | What do we pay, and why not more? | ...
3.2 | How much dilution? | ...
3.3 | What is the exit? | ...
3.4 | How much do we put in? | ...
3.5 | What kills it? | ...
:::
```

Then these sections. The table lists what the reader must learn, not subheadings to copy. Each section opens with its answer and leads into the next. Research method, gaps and doubts do not appear here: those that affect the decision go under "What to check before signing", the rest in the appendices.

| Section | Must contain |
|---|---|
| Is there a problem? | The problem in brief; who faces it, who pays; what happens on the day; how often and what it costs, with the sum; what they do today and where it stops working. Picture of the problem. See `problem-solution.md` |
| Why this solution? | What it is; the same event with the product; before and after in the same units; why it works where today's options stop; what is proved and the level it must reach; limits; value proposition in one sentence. Picture of the solution, same object. See `problem-solution.md` |
| How big is it? | Bottom-up sum in prose, the one assumption that drives it, range, outside check, chart |
| Why now? | What changed, when, and which step it unlocked; or an honest "years ago", "not yet", "timing is not the point" or "unclear". See `timing-landscape-risk.md` |
| Landscape | Only the outside forces that move this business: policy, law, environment, technology, money, labour. Each with date, status, the line it moves, for or against. See `timing-landscape-risk.md` |
| Is the team placed to win? | **Founders:** the peak in one sentence, proof, turning points, why it fits the hardest part of this problem, compared with the best rival team. **Team:** who does the critical work, who joined and left, the empty seat that matters. "My founder call". No list of titles. See `team.md` |
| Does the product work? | Shipped against promised, code findings when code is public, dependencies |
| Traction | Customers with who-says-so, evidence strongest first, the number to weight, the number to discount |
| Business model and unit economics | Price, contract, delivery work, margin today and later, cash needs |
| Can rivals be beaten? | What customers do today and why they like it; the companies that matter, how each wins and loses; who could enter; where to compete; where this company loses. If there is no direct rival, why. See `competition-moat.md` |
| What is the moat? | The mechanism as a chain, attacked four ways, what is not the moat, one of three plain verdicts in a `:::box` |
| What is it worth, and how much do we put in? | Open, fair and walk-away price; market against ceiling; the price ladder; the cheque and the limit that decides it; reserves. Two charts. See `valuation.md` |
| Do we earn a strong return? | Return cases, exit that returns the fund, what the company must look like then, chart |
| What could go wrong | The risk that could kill it, at full strength, then only the others that are real. For each: mechanism, where it stands, cost to the return, early sign, what settles it. See `timing-landscape-risk.md` |
| What to check before signing | Ranked. Each item: question, who can answer, the answer that would change the decision |
| Sources | Primary and secondary, with access date |

Appendices, used when they hold something real:
- **Appendix A: Evidence ledger** for critical claims, with links (the full ledger stays in its file)
- **Appendix B: People**, one block each with dated career
- **Appendix C: Video and podcast log**, with timestamps
- **Appendix D: Code review**, with repo table, claims against code, file references
- **Appendix E: Customer evidence**
- **Appendix F: Market model** and **Appendix G: Return model**, pasted from `model/*.md`
- **Appendix H: Rival profiles**
- **Appendix I: Reference-call questions**
- **Appendix J: Not found and conflicting**, with places searched

Call notes: `:::call From the call · Company executive · Date`, then a normal paragraph starting **My read:**. Keep what they said apart from what you think.
