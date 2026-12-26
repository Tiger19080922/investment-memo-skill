# Problem and solution

Contents: two layers · problem file · problem section · solution file · solution section · handing over between them

These two sections carry the memo. A partner who has never seen this industry should finish the problem section able to explain it to someone else: who has it, what happens to them, how often, what it costs, why it is still there.

## Two layers, never mixed

**The working file** (`research/problem.md`, `research/solution.md`) is where you question, doubt, rule out and note gaps. **The memo section** is what the reader sees. It states what is true and why, in an order that a newcomer can follow.

"Would a camera fix it?" is a good question for the working file. In the memo it becomes a finding, placed where the reader needs it: "Factories already add cameras to their robots. A camera corrects the position of a part the robot has been taught. It cannot supply the steps for a part it has never handled." Same thinking, but the reader is being told something and not watching you think.

## Working file: understand the problem completely

Fill every block before drafting. Mark each answer as sourced, estimated or missing.

**1. Who has it.** Describe the customer by the conditions that create the problem, not only by industry. "Plants that make many variants in short runs" says more than "automotive". Then the people:

| Person | Find out |
|---|---|
| **User**: lives with it | Job, what their day looks like, the worst hour, what they do when stuck, whether they want this product or fear it |
| **Buyer**: pays | Title, the number they are judged on, how this problem moves it, what else competes for the budget |
| **Gatekeeper**: can say no | Quality, IT, security, legal, the end customer. What they check and how long it takes |

One person may play two parts. If the person in pain is not the one who pays, that gap is itself a finding.

**2. What exactly happens.** One event from trigger to finish: what sets it off, each step, who does it, how long, what waits meanwhile. Shadowing notes, operator interviews, manuals and case studies are best. Define the event narrowly. Switching a robot between two parts it already knows can take minutes; a part it has never seen is a different event with a different cost. Mixing the two ruins every number after it.

**3. How often.** Events per line, site or customer in a year, and what makes that number rise. Usually the hardest figure to find and the one most memos leave out. Without a source, build it from something countable (new products a year, variants per line) and show a range.

**4. How painful, against the status quo.**
- Cost of one event = time lost × value of that time + labour + rework or penalties.
- Yearly cost = cost of one event × events a year.
- Compare it with something the buyer knows: the price of the machine, a salary, the line's margin. A bare total means little.
- The break-even: how many events a year before the problem costs more than living with it? This separates customers in real pain from those who shrug.
- Costs that do not show on an invoice: work never automated, orders refused, defects, people leaving.
- Broken or merely tedious? Chronic, or set off by an event such as a recall? Broken and measured gets a budget.

**5. How they cope today.** Every real workaround: people, agency, in-house build, existing tools, ignoring it. For each: what it costs, when it works well, and the exact point at which it stops working. Doing nothing is always on this list.

**6. Why it exists.** Ask why until you reach a mechanism nobody in the chain can simply decide to change: physical, economic, legal or human. Test each step for another cause, and for whether it is still true this year. Use `scripts/visuals.py chain` to see the chain at once.

**7. Why it lasted, and what changed.** What stopped earlier vendors? Often the vendor earns from the pain, or accuracy sat below the level where a tool saves time. Then the dated changes, if any, that make it solvable or urgent now. There may be none, or they may be old.

**8. How far it spreads.** How many customers meet the conditions in block 1? This feeds the market model.

Then challenge the whole file. Who says this is not a problem, and are they right for part of the market? Which number would halve the pain if it were wrong?

## Memo section: Problem

Pick the order that suits the company, but a reader needs these in roughly this sequence, because each answers the question the previous one raises:

1. **The problem in two or three sentences.** What goes wrong, for whom, what it costs. No history, no scene-setting.
2. **Who faces it.** The type of customer, the user, the buyer. Short, concrete, with the number the buyer is judged on.
3. **What happens.** The event, step by step, as it runs today. Picture 1 belongs here.
4. **How often, and what it costs.** The sum shown openly, usually in a small table: frequency × time × cost, low, middle and high. Then the comparison that gives it meaning, and which customers it hurts most. State assumptions once under the table, in one line.
5. **What they do today.** A table works well: the workaround, where it works, where it stops. Close with what all of them leave untouched. That is the root cause, and the reader meets it as a conclusion they can already see.
6. **Hand over.** End on what any answer must do. Outside forces such as labour, regulation or cost curves belong in the "Why now" and "Landscape" sections, introduced as what they are. See `timing-landscape-risk.md`.

Use plain subheadings such as "Who faces it", "How often it happens" and "What it costs". They let a partner find their place. Typical length is 700 to 1,200 words with one or two tables and one picture.

**Depth test.** After reading, could a stranger answer all of these? Who has it? Who pays? What happens on the day? How often? How much per event and per year? Compared with what? What do they do now, and why is that not enough? Why does it exist? Any "no" sends you back to the working file, or to the diligence section if the fact cannot be found.

## Working file: earn the solution

1. **Match to causes.** For each cause and each costly step: what the product does about it, how it works, the proof, how much of the cost goes away. A cause with no answer is "not solved". A feature that answers nothing is dropped.
2. **How it works**, well enough to explain to a newcomer and to survive a technical partner: what goes in, what happens inside, what comes out, which part is hard, which part is bought from others.
3. **The same event with the product.** Same steps, same units, same assumptions as block 2 of the problem. Which steps vanish, shrink, stay, or are new?
4. **When it becomes worth buying.** The level of accuracy, speed or price at which it beats the workaround, worked out from the customer's operation. Example: at one cycle every 10 seconds, 99% success means a stop about every 17 minutes, 99.9% about every 3 hours, and 99.99% about once every 28 hours. That sum says more than "near-100% reliable". Then: where is the product today, and who measured it?
5. **What the customer must do.** Installation, data, training, approvals, changed habits, new risks.
6. **Why this approach.** Other serious ways to attack the same cause, where each is better, and why this one suits these customers.
7. **What it does not do**, and what comes next once it is in.

## Memo section: Solution

1. **What it is, in two sentences**, for someone who has never heard of it.
2. **How it works**, told through the same event as the problem section. The reader already knows the person and the steps, so the change is obvious. Picture 2 belongs here, drawn as the same object.
3. **What changes for the customer.** Before and after in the same units: time, money, people. Tie each gain to the cost it removes, so that the numbers in the two sections meet.
4. **Why this approach works where the others stop.** Pick up the workaround table and answer the gap it ended on.
5. **What has been proved, and by whom.** Shipped, in trial, or promised. The level it must reach and where it is today.
6. **Its limits.** Which jobs and customers it does not suit, and what the customer still has to do.
7. **The value proposition in one sentence:** for [buyer] who [event], it turns [before, with number] into [after, with number], because [mechanism].

Write the solution with the same depth as the problem: usually 600 to 1,000 words. Do not let it shrink to a feature list, and do not leave it out of any version, samples and drafts included.

## Handing over

The end of the problem section states what any answer must do. The solution section opens by doing it. Check three joins: every cost in the problem reappears in the solution as removed, reduced or still there; no benefit appears that had no cost before it; both use the same event, person and units.
