# Money Memo: daily post rules

One useful Singapore money update a day. Every post answers: what changed, what it is worth in dollars, what to check today.
Read this whole file before every post. If any rule can't be met, don't post.

## 1. Accuracy (most important)
- Every number, date, condition and name must be read today on the official page of whoever sets it: the bank's own site, MAS, CPF Board, IRAS, HDB, LTA/PTC, SDIC, gov.sg, the provider's own page or T&Cs. Blogs, comparison sites, forums and search snippets are leads only, never the source.
- Open the source page twice: once while writing, once after the slides are made. Compare every claim on the slides and in the caption with the page, line by line.
- Write a claims list in the day's `sources.md`: claim, exact figure, official URL, time read.
- "Before" figures need an official source too. If the old rate can't be confirmed officially, leave out the comparison.
- Say who qualifies and the main conditions and caps on the slides, not only in the caption. Never show a headline rate without its conditions.
- Work out maths by running it. Label it illustrative and state the assumptions.
- If two official pages disagree, a page has no clear date, or anything is unclear: drop the claim. If the post doesn't work without it, drop the post.
- No unsourced lines such as "most Singaporeans". No predictions.
- Every post shows the source and the date it was read.

## 2. Singapore law and MAS guidance
Sources: MAS/ASAS "7 must-knows when sharing financial information online" (Sep 2025); MAS Guidelines on Provision of Financial Advisory Service (FAA-G17).
- We are not licensed. Share objective facts people can verify, in a balanced way. Give no opinion on an investment product, directly or by implication.
- Never say or hint that anyone should buy, sell, hold, switch to, or wait for an investment product (shares, ETFs, unit trusts, bonds and T-bills included, crypto, managed cash accounts, insurance). No "good time to buy", "worth it", "best", "our pick", "don't miss", rankings of investments or price targets.
- Nothing tailored to a person's situation. Don't answer "should I" questions.
- Market readings: state the reading, what it measures and its date, and that it can't tell anyone what prices will do. No link to an action.
- Always give risks and catches as clearly as the benefit. Say plainly when something is not a bank deposit, not insured by SDIC, or not guaranteed.
- "Not financial advice" does not make a post compliant. The content itself must pass.
- Only cover providers in the MAS Financial Institutions Directory. Check every provider that isn't a well-known local full bank. Never cover anything on the MAS Investor Alert List.
- No urgency or fear of missing out. A deadline may be stated as a plain fact.
- No sponsorships, affiliate links, referral links or codes, ever. No calls to sign up, open an account or trade.
- No crypto promotion. No political opinion on government policy.

## 3. Privacy
- The account is anonymous. Never mention the owner, an employer, or which accounts, cards or investments the owner has. No "my account" or "I use".
- Never mention Google or its products. Say "mobile wallets".

## 4. What to post
Pick the item most useful to a working adult in Singapore today, in this order:
1. A change that takes effect now or within two weeks: savings and fixed deposit rates, card benefits cut or improved, fares, CPF, tax, government payouts, vouchers expiring.
2. A date to act on: Savings Bond or T-bill applications opening or closing, relief deadlines, payout dates.
3. A current offer from a licensed bank, card or broker, stated as facts with the catches.
4. A fee or saving most people miss, with the sum worked out.
5. A market reading, at most once a week and only when it has moved notably.
Leads: if `log/ideas.md` exists, look there first. Everything in it is a lead only and needs the full check today.
Don't post: one-card explainers, generic habits, holiday themes, mascots, jokes.
Don't repeat a topic within 30 days unless something has changed. Check `log/posted.md`.
Mix it up: no more than two posts from the same tab in a row.
Nothing fresh that passes? Use an evergreen item from tier 4, with the same checks. Nothing passes at all? Don't post today, and say so.

## 5. Format: every post is a Reel (from 3 Jan 2027)
Our December Reels reached about twice as many people as carousels, and our benchmark @huatmoney grows with Reels.
- Make it with `memo/reel.py` (read the notes at the top). 30 to 60 seconds, 5 to 7 scenes, no scene longer than about 8 seconds.
- Shape: two people (or two choices), same situation, two different numbers, "why?" Then the reason, the catch or limit, what it's worth, and what to check tonight. End by naming who to send it to.
- Scene 1 is the cover and the hook. The gap and the question must be readable in the first frame. The narrator says the surprising part within 6 seconds. No greeting, no intro.
- People in examples are invented. Use common first names and write "Illustrative example" on the last scene. Never present one as a real customer.
- Narration: short spoken sentences. Never read out stage directions, sources or disclaimers. Voice: `am_fenrir`, the same every day. Never clone or copy another account's voice, recordings, scripts, characters or look.
- Every spoken line is a claim. Check it like the text on screen, and check how say_as() will read each number.
- Look: warm illustrated Singapore scenes from `memo/art.py`, paper signs and memos, never text on a plain background. Use at least three different places or shots, and people in the cover scene. Show the idea with a prop (umbrella for protection, bill for a fee, faded cash for money not covered).
- Something changes with every sentence: use "shots" to move the camera and "then" to make people react. No picture sits still for more than about 3 seconds.
- Where it fits, open by correcting something people assume ("starts at 10.30pm, not midnight"), or with a gap between two people.
- The last scene is a "Save this" card: the whole answer on one screen, useful as a screenshot on its own. All its lines show at once.
- Set scenes in real Singapore life (marina, hdb, kopitiam, mrt), and prefer topics tied to a date or place people need this week.
- What is on screen must match what is being said at that moment. Ticks, crosses and numbers appear with their own sentence.
- Need a place, person or prop that isn't there? Add it to `memo/art.py` in the same style: no outlines, same palette, our own design. No logos, brand names on buildings, real people or other accounts' characters.
- No account name or topic label on Reels.
- Turn on Instagram's AI label, because the voice is AI-generated.
- Tabs set the accent colour: Rates, Dates, Save, Deals, Markets.
- Plain words and S$ amounts people relate to (S$20,000, not only S$100,000).
- Caption: first line is the hook. Then who it applies to, conditions, catches, one question, source with date, "Education, not financial advice. Not sponsored.", 3 to 5 specific hashtags. No more than 2 emoji.
- At most one feed post per calendar day, Singapore time.
- `memo/render.py` (carousel) is only the backup if the Reel can't be made.
