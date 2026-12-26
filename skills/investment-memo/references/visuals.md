# Visuals

The test: someone who skips the text should understand the problem from one picture and the solution from the next. If a picture needs a paragraph to decode, redraw it.

## The set

1. **The problem as an object.** What does it look like when it goes wrong? Show the root cause, not the symptom.
2. **The solution as the same object.** Same object, same camera, same scale. Only what the product changes is different, and that part is the one lit element. The comparison does the explaining.
3. **The why chain** is a working tool. Use it to think. It goes in the memo only if the labels are rewritten as statements a newcomer understands, without "Why?" or "Ruled out".
4. **Before and after steps** of one job, with real times.
5. Charts from `model.py`: market driver, price ladder, valuation views, returns.

Not every memo needs all five. One and two are expected. Every picture has a source line and one message, stated in its caption.

## Pictures 1 and 2: the object

If a skill for drawing objects is installed, such as `anatomy` (isometric SVG figures), load it and follow it. Otherwise draw a simple SVG of the object, or use picture 4. For a memo:

- Choose size **Figure**. Build both states from one module with a switch, such as `state: "problem" | "solution"`, so camera and object match exactly.
- Use the **light** theme: the memo page is white.
- **Physical product:** draw the real thing. For a robot cell: the arm, the fixture, the part. Problem: the new part sits a few millimetres off and the gripper misses. Solution: no fixture, and the arm follows the part.
- **Software or a service:** find an object whose working *is* the mechanism; never floating boxes. A voice agent for banks could be a switchboard where most calls drop to the floor. A code index could be a parts cabinet: the problem is drawers without labels, the solution one drawer sliding out.
- Truth first: counts, sizes and times come from the ledger. In a printed memo, add at most four short callouts a side, outside the object.
- **Layout that works:** the same object drawn twice at the same size. One colour marks what causes the cost, another marks what replaces it, and everything else is grey. Export the problem and the solution as two separate full-width images: side by side, the callouts fall below 10pt on a Word page.
- The memo is paper, so the still image must work alone. Capture each state as PNG, at least 1,600 pixels wide. Look at it at the size it will have on the page.
- Save sources in `visuals/` and keep the interactive HTML beside the memo.

If the object idea is weak after an honest try, use picture 4 instead. Plain steps beat a pretty riddle.

## Pictures 3 and 4: the script

```bash
python3 scripts/visuals.py chain model/why_chain.json visuals/why_chain.png
python3 scripts/visuals.py steps model/steps.json visuals/before_after.png
```

Formats are at the top of the script. Keep each box to 15 words. In `steps`, set `"assumed": true` unless every time has a source. Then in the memo: `![Caption that states the message. Source: ...](visuals/why_chain.png)`.

Look at every image at page size before using it.
