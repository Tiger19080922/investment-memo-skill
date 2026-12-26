# Valuation: what to pay and how much to put in

Contents: the idea · step 1 facts · step 2 five views · step 3 the price ladder · step 4 cheque · step 5 writing it · benchmarks

## The idea

An early startup has no single true value. Cash flows are guesswork, so a discounted cash flow gives false precision. Price is a negotiated number between two limits:

- **The ceiling** is what the fund can pay and still earn its return if things go as honestly expected. It comes from exits, odds and dilution.
- **The market** is what others would pay for a company like this now. It comes from comparable rounds and normal ownership.

If the market sits under the ceiling, there is a deal. If it sits above, pass or wait, however good the company is. This matches practice: in a survey of about 900 VCs, 86% said expected exit matters to price, 80% comparable companies, 63% the ownership they want. Among early-stage firms 63% set price from round size and target ownership ([published survey](https://leeds-faculty.colorado.edu/bhagat/vc-decisions.pdf)).

Run everything with `python3 scripts/model.py valuation model/valuation.json model`. The input format is at the top of the script; `assets/valuation_example.json` is a worked case.

## Step 1. Clean the facts first

- **Revenue type.** One-time sales, or sales that include bought-in hardware, are not ARR. Set `"metric": "revenue"` in the valuation file, count only what the company keeps after bought-in parts, and use comparables that sell the same way. Show the recurring version as a separate case with what would prove it.
- **Revenue quality.** Real ARR is signed, live, recurring and paid. Take out pilots, one-off set-up fees, signed-not-live contracts, pass-through costs and monthly peaks times twelve. If only a headline exists, value the cleaned guess and show both.
- **Gross margin.** A dollar at 25% margin is not a dollar at 80%. Buyers pay for gross profit in the end. Either choose comparables with the same margin or adjust the multiple down.
- **Growth** over the last 6 and 12 months, and retention.
- **Terms.** Pre or post-money? Is the option pool added before the round (this lowers the real price)? Do SAFEs or notes convert? Any preference above 1x? Compare real prices only.

## Step 2. Five views of the price

1. **Ownership.** Post-money = round size ÷ share sold. At 15% to 25% sold, what does this round imply? This is convention, not worth. It mostly tells you what the founder expects to hear.
2. **Comparable rounds.** At least four, same stage, from the last 18 months, similar model and margin, preferably same country. For each: date, round, pre-money, ARR at that time, growth, source. Use the middle of the range, never the top. Then adjust with named reasons ("margin half of peers: minus 25%"), at most 50% in total. Without revenue, compare pre-money directly by team and proof stage. **Bias warning:** announced rounds are winners, so the public median runs high, and press figures often give post-money.
3. **Return ceiling.** Take every exit case with its probability, multiply by the share left after dilution, and divide by the return needed. This gives the highest post-money the fund can pay. Set the need as a probability-weighted multiple. Suggested: 5x at seed, 4x at Series A, 3x at Series B. A fund aiming to return 3x after fees needs about 4x on what it invests, and estimates tend to be hopeful. This is a rule of thumb, so change it when the fund states its own.
4. **Next round.** What ARR can they reach on this money, and what would the next investor pay for that then? Divide by the step-up you need (usually 2x to 3x for the risk of the next 18 months). If today's price already includes the next milestone, a merely good year brings a flat round, which hurts staff options and founder control.
5. **Proof stage.** Mainly for pre-revenue. What risks have been removed: technology works, someone uses it, someone pays, it repeats without the founders, unit margin is positive? Pay for risks removed, not for risks described. This sets where in the comparable range the company belongs; it is not a separate number.

Views 1 and 2 show the market. View 3 is the limit. View 4 protects the next round. When they disagree, the reason for the gap is the most useful thing in the section.

## Step 3. The price ladder: why this price and not a higher one

The tool prints one row per price: ownership, share at exit, multiple of ARR, weighted return, exit needed to return the fund, ARR needed for a healthy next round, and **how much more likely success must be than you believe**. Write the argument from those rows:

- *Why not lower?* What evidence justifies more than the last comparable? Would the founder take it, given other offers? Would they keep enough shares after later rounds to stay motivated?
- *Why not higher?* What would you have to believe at each step up? "At $60M, the good outcomes must be 1.6 times as likely as I think" is a sentence a partner can argue with.
- *Which input decides it?* Usually the odds of the good case, the exit multiple or later dilution. Show what the ceiling becomes when it is wrong.

Then give three numbers: **opening offer, fair price, walk-away price**, and the evidence that would move the walk-away price up. When the fund falls in love with a deal, the walk-away price is the discipline, so write it down before the negotiation.

If a small move in the odds swings the ceiling from $30M to $90M, say the price is not knowable to within 2x and lean on the comparables, a smaller cheque, or payments tied to milestones. False precision is worse than a range.

**Check the odds.** In a study of 21,000 US financings (2004 to 2013), about 65% returned less than the money invested, 10% returned 5x or more, and 4% returned 10x or more ([summary](https://sethlevine.com/archives/2014/08/venture-outcomes-are-even-more-skewed-than-you-think.html)). This covers all stages and is old, but it is the best simple anchor. If your cases give 20% odds of 10x, explain what this company has that five times as many others lacked. The tool also prices the deal at those base rates.

## Step 4. How much to invest

Four limits. The smallest one wins, and the memo names which it was.

1. **What the company needs:** money to reach the next round's proof, plus six months. Monthly burn × (months to milestone + 6). More than that is dilution without purpose; less means raising from weakness.
2. **The ownership the fund wants:** target share × post-money. The survey above found 20% on average for early-stage firms in 2016. The authors' 2026 update puts the all-stage average at 13%, down from 23% ([summary](https://ilyastrebulaev.substack.com/p/vcs-decide-faster-own-less-and-do)). Use the fund's own target if known.
3. **What the fund can risk on one name:** first cheque plus reserves, often capped near 10% of the fund.
4. **What moves the fund:** in the good case, does this cheque return a meaningful part of the fund? A great company with 2% ownership does not matter to a $1B fund.

Then **reserves**: the cost of keeping the same share in the next round, and the condition for spending it ("only if two of the three banks renew"). Decide lead or follow. For real doubt with a real upside, consider a smaller cheque with a right to invest more, and state what that costs.

## Step 5. Write it for someone who does not do valuations

The method, the names of the views and the tool's warnings stay in the appendix. The page explains the price as a person would across a table. Open with the answer: "I would pay up to $X pre-money, open at $Y, and put in $Z for W%." Then market, ceiling, ladder, cheque. Use the two charts. Explain pre-money, post-money and dilution once, in a sentence each. Keep inputs in the appendix. Never write "fair valuation" without the price at which you would stop.

## Benchmarks: look them up on every run

Published medians go stale in a quarter, so none are given here. Search for the latest median pre-money and round size for this stage, country and sector, and write the date and dataset beside each. Large cap-table and venture datasets cover the US well; elsewhere, build comparables from announcements and share filings instead of trusting an average, because guides disagree widely. AI rounds run above the median. A US median is no reason to pay a US price for a company whose revenue is elsewhere, unless its customers and exit are American.
