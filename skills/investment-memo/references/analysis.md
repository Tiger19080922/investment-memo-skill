# Analysis

## Market

Build from buyers or units, times use, times price, times the share that moves. Never "1% of a large market". Keep three sizes separate: everyone who could buy, those this product serves now, and what this company could win by the exit year, with the number of customers that implies.

Write `model/market.json` and run `python3 scripts/model.py market model/market.json model`. Give inputs a low, base and high. The script shows which input moves the answer most: name it in the memo and defend it. Compare with outside forecasts and explain the gap. End by saying whether the market can carry the exit the return needs.

## Price and return

Read `valuation.md`. It covers what to pay, why not more or less, and how much to invest. Then run the return cases with `python3 scripts/model.py returns model/returns.json model`, using the same scenarios and dilution as `model/valuation.json`. The input format is at the top of the script.

- Set `round_size` when others invest beside the fund. Leaving it out overstates ownership.
- Include the case where the money is lost. Probabilities are judgement: say so.
- Take the exit multiple from companies with similar margins and delivery. Services-like margins get services-like multiples.
- Convert each exit into customers and price: "$300M means N banks paying $X". Do that many banks exist?
- State the exit that returns the cheque, the exit that returns the fund, and what the company must look like then.

## The case against

- **Strongest objection**, written so well that a rival investor would sign it.
- **Failure story**: it is three years later and the company is dead. Give the three likeliest causes, each with an early warning sign.
- **If we pass**: who funds it, and what would we regret?
- **Risks**: work them out with `timing-landscape-risk.md`.

## Questions that decide

A diligence question earns its place only if a good answer and a bad answer lead to different decisions. Write both answers beside it. "How many errors per million?" collects a fact. "What must it prove before you put it on thirty lines, and if it does, will you commit to the next ten?" decides the deal. Build each one as: the big question, the assumptions it rests on, then the question that tests the weakest assumption. Choose who to ask by who knows the truth, which is usually the customer.

## Decision

Invest, pass, or wait. Give the amount, price and ownership when investing, and up to three conditions tied to findings, such as a named hire or a customer check. For wait, give the trigger and the date. State confidence and the facts it rests on.
