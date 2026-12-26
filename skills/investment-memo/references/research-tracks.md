# Research tracks

Contents: how to run · 1 Company · 2 LinkedIn and people · 3 Video · 4 Code · 5 Product · 6 Customers and traction · 7 Market · 8 Rivals · 9 Business model · 10 News and community · 11 Legal, policy and landscape · 12 Private material

## How to run

Groups for subagents in a Full run, six at most: **A** 1+11 · **B** 2 · **C** 3+10 · **D** 4+5 · **E** 6+9 · **F** 7+8. You handle track 12 yourself, because private material must not reach a search query. You also handle LinkedIn in Chrome, because agents would share the user's browser.

Give each agent: company, website, today's date, the deciding questions from `brief.md` with nothing private in them, its section of this file, the full text of `evidence-rules.md`, and the path of its output file. Ask it for a summary under 700 words, ledger rows without ids, contradictions, gaps with places searched, and the three findings that matter most.

WebSearch: `standard` first; `extended` for people, private-company figures and very recent events. Send independent searches together. Open pages rather than trusting snippets. Search in the founders' and customers' languages too.

## 1. Company

Site, every product page, pricing, docs, blog, careers, changelog, trust or security page. Old versions through `web.archive.org/web/2024*/domain`: what did they sell before? Rounds, dates, amounts, leads, angels. Legal entity, incorporation, directors, charges, filed revenue (India: MCA data through a filings site such as Tofler or Zauba Corp; US: state register, SEC Form D). Build the dated timeline here, pivots and departures included.

## 2. LinkedIn and people

Cover every founder, everyone senior, key technical hires, and people who left. For each: roles with dates, what they built there, education, prior companies and how those ended, public work, gaps in the timeline.

Order of methods:
1. Public search: `site:linkedin.com/in "Name" "Company"`, `site:linkedin.com/company <name>`, `site:linkedin.com/posts "Name"`. Snippets carry titles and dates. Record them as snippet only.
2. Other public sources: podcasts, conference bios, alumni pages, press, papers (Google Scholar), patents, personal sites, GitHub, X.
3. The user's material: they can save a profile with LinkedIn's "Save to PDF", or paste it. This is the cleanest route.
4. The user's signed-in browser, only after a yes for this run. Say first that LinkedIn's terms restrict automated reading and can lead to limits on the account, and that profile owners may see the visit. Then agree the list: about ten pages, such as founders, leaders, the company page and its People tab. Read one page at a time with `get_page_text`. No scrolling through employee lists, no exports, no clicks on Connect, Follow or Message. At a login page, warning or CAPTCHA, stop and use methods 1 to 3.

Read `team.md` and collect for it: the peak, turning points, who joined or invested and what that person knew. Then answer:
- Founder and market: what do they know here that others do not? Look for a fact that could prove it wrong.
- Is each an exact fit? Name the gap plainly ("no engineering background and has never run a bank").
- Who really holds the core technical skill, and how many such people are there?
- Which senior seats are empty for the next round? Compare with open jobs.
- Who left, when, and is the reason public? Do founding dates and "co-founder" titles agree across sources?
- Hiring over time, by function, from dated profiles or job posts. State the measure.

## 3. Video

```bash
python3 scripts/yt_research.py search videos/candidates.json "<Company> <founder>" "<founder> podcast" "<founder> interview" "<Company> demo" "<Company> <investor>" "<Company> customer" "<main rival> founder interview"
python3 scripts/yt_research.py fetch videos VIDEO_ID VIDEO_ID
```

**If `fetch` prints BLOCKED**, or the transcript tool is not installed, read the transcript from the video page, as a viewer would:
1. In a browser tool, open `https://www.youtube.com/watch?v=ID`. No sign-in is needed.
2. Run the contents of `scripts/page_transcript.js` in that tab. It presses the page's own "Show transcript" button and returns the text with times. Two or three videos can go in one batch of browser calls.
3. If the browser tool saved a long result to a file, run `python3 scripts/save_page_transcripts.py RESULT_FILE videos`. It writes one file per video and warns when the text stops before the video ends. If the result came back directly, read it there.

Open only the videos you will read, one after another. `no_transcript_button` means no captions: use the show notes, or log it as not covered. If YouTube asks for a sign-in or a robot check, stop and tell the user. Do not use proxies, borrowed cookies or a CAPTCHA solver.

Pick by title and channel; results include unrelated videos. Read each relevant transcript in full: the useful line is often forty minutes in. Also search the web for podcasts that are only on Spotify, Apple or a fund's site, and use the show notes. For demos, read the transcript, then open the video and take screenshots at key moments: is it live or edited?

Log per video in `research/video.md`: title, link, channel, date, speakers, five to ten findings with timestamps, and anything that conflicts with other sources. Link claims to the moment: `https://www.youtube.com/watch?v=ID&t=754s`.

Listen for: how the first customers came, pricing, what failed, sales cycle, why someone left, what they say about rivals, numbers given casually, and how the story changed between interviews.

## 4. Code

Find the account from the company's site, docs or package pages. Do not guess from a matching name.

```bash
python3 scripts/github_audit.py <owner> github --deep 3 --pypi <package> --npm <package>
```

Look up founders' personal accounts and key engineers too. Then read the cloned code, starting from README, entry point, core modules, tests and dependency files. Answer:
- **Whose code is it?** Companies often publish a renamed copy of an open-source project without GitHub showing a fork. The audit prints "Check origin" when it sees signs; also read NOTICE, UPSTREAM and the top authors. In a renamed copy, most commits and tests belong to the original authors. Measure only what the company added: compare with the upstream version.
- What is really built here, and what is a thin layer over someone else's model, API or open-source project? Name the files that show it.
- Which hard part did they solve? Point to `file:line`.
- Does the code support the site's claims? List each claim as supported, contradicted or not visible.
- Are tests meaningful? Do benchmark scripts and raw results exist, and could an outsider rerun them?
- Who writes it: one person or several? Steady work or bursts before launches?
- Do outsiders use it: issues, pull requests, dependants, downloads? Stars are weak evidence, and GitHub no longer returns star dates, so bursts cannot be checked.
- Licence risks, committed secrets (report that they exist, never copy or use them), abandoned repos.
- How long would a strong team, or a general AI agent, need to copy the visible part?

Read only. If the core is private, say so: public repos may be only plug-ins, and quality there does not prove quality in the product. No public code at all: record that, then use docs, SDKs, API references, papers, patents, engineering posts and job adverts for the stack.

## 5. Product

Who uses it, what they did before, and one worked example from start to finish. Trace what is shipped, in beta and promised, using dated release notes. Dependencies: whose models, clouds, channels? Reviews on G2, app stores, Product Hunt. Look at a free public demo if it needs no sign-up. State why this became possible now and not two years ago. Find the level of accuracy or speed at which buyers start to trust it, and who measured where it is.

## 6. Customers and traction

For each named customer: who says so (customer or company), what is used, size, date, live or pilot. Search the customer's own site, press releases, annual reports, job adverts and executives' posts. Search tenders for government buyers. Then usage, revenue, retention, concentration, and pilot-to-paid conversion. Rank evidence strongest first. Pick one number to weight and one to discount, with reasons. Draft questions for three reference calls.

## 7. Market

**The problem first.** Fill the eight blocks of the working file in `problem-solution.md` and give the agent that file. How often it happens and what one event costs are the hardest to find, so search for them separately and longest. Sources: operator accounts of the bad day, teardowns of where the cost sits, engineering papers or manuals that explain the mechanism, earlier tools that failed and why, and the price of today's workaround. Search for people who say it is *not* a problem.

Then the market. Who pays, from which budget, how many such buyers, what they pay today for the old way, and what they pay per unit for this. Collect inputs for the bottom-up model, each with a source and a range. Find two outside forecasts to compare, after checking that they count the same thing. Buyer behaviour: sales cycle, procurement rules, who can veto. Timing goes to track 11.

## 8. Rivals

`competition-moat.md` sets what this track must answer; give the agent that file too. Collect:
- **What customers do today**, before any company name: section 1 of that file says how to find it. Spend as long on this as on all the companies together. User interviews, field studies, local-language forums and videos, trade bodies, reviews that begin "earlier we used to".
- **What buyers choose between when they do buy:** case studies, tenders, partner directories, job adverts naming tools, forum threads, "we switched from" posts. Include the integrator, agency or in-house team.
- **For the three to five that matter:** how they sell and through whom, price, set-up time, proof shown, customers with links, complaints, and what their design cannot do.
- **For those who could enter** (model makers, chip makers, platforms, the customer's existing vendor): latest launches, papers, partnerships, hires and customer sites from the last 90 days. Search `"<big player>" <this job>` and `"<big player>" <this customer type>`. Report anything that breaks the easy story that they do not compete.
- **Evidence on whether general tools reach the needed level:** independent tests on similar tasks, with who ran them.
- Won and lost deals, both ways. Failed companies in this space and the cause.
- For the moat: contract terms on data, certificates needed, switching steps, cost per deployment over time.

## 9. Business model

**First settle how customers pay today:** one-time purchase, yearly fee, usage, or a mix, and who says so. Look in founder interviews, customer accounts and contracts, not only the website. Market size, returns and price all rest on it, so mark it `critical` and never fill a gap with "a yearly fee per customer" because software companies usually have one.

Price, contract shape, who does the delivery work, cost to serve, gross margin, sales cost and payback, cash needs. For AI companies: model and compute cost per unit, how much human work sits behind the service, and what happens when model prices fall. For the valuation: four or more comparable rounds with date, price and ARR at that time, monthly burn, planned use of funds, and terms. Indian rounds rarely publish a price: try startup news sites and MCA share filings, and otherwise mark it implied. Where nothing is disclosed, build a range from public prices and label it. Compare with listed or acquired companies whose delivery looks similar.

## 10. News and community

News from the last 24 months, X, Reddit, Hacker News, Product Hunt, Glassdoor or AmbitionBox, industry forums. Use any installed skills for these where they work; Reddit often blocks, so say when it did. Look on purpose for the negative: `"<company>" complaint OR lawsuit OR layoffs OR fraud OR "shut down"`. A single anonymous post is a lead, not a finding.

## 11. Legal, policy and landscape

Read `timing-landscape-risk.md` for what counts. For each force: what changed or is proposed, date, status, whom it affects, who benefits, what could reverse it. Search for headwinds as hard as tailwinds. For "why now", collect dated before-and-after figures and the earlier companies that tried the same thing.

Licences needed, data rules, sector regulator (India: RBI, TRAI, IRDAI, DPDP Act), who is liable when the product is wrong. Litigation, trademark conflicts, IP ownership, open-source duties, limits on foreign ownership or exports. Give the date of each rule: many are drafts.

## 12. Private material

Read the deck, data room and call notes in full. List each claim with its page. Check them against public evidence through generic searches only. Note what the deck leaves out: churn, burn, definitions, a named rival. Call notes become CALL rows and appear in `:::call` boxes, followed by "My read".
