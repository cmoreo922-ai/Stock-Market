# Module 15: Where Should My Money Go?

This is the method for questions like "is this a good place for my money
given the news?" It ends in a direction, odds, a risk rating, and what would
change the answer. Use the same steps each time so that answers can be
compared and scored.

## Step 1: When do you need the money?

This decides more than any forecast does.

| You need it in | It belongs mostly in | Why |
|---|---|---|
| Any time (emergency fund) | High-yield savings | You can't be forced to sell at a low |
| Under 3 years | T-bills, CDs, savings | Stocks lost money in about 1 in 4 one-year periods |
| 3 to 7 years | A mix | Stocks won 85–90% of the time, with ugly exceptions |
| 10 years or more | Mostly broad stock funds | Won 97% of ten-year periods, 89% after inflation |

Two things come first: high-interest debt (paying off a 22% card is a
certain 22% return) and any employer retirement match.

## Step 2: What does safe money pay today?

Look up today's yields for savings, a one-year T-bill, the 10-year Treasury
and 10-year TIPS (Treasury bonds that pay a set amount above inflation).
**Every risky idea has to beat this number.** When safe money pays 5%, a
risky idea with a 6% expected return is a bad deal.

## Step 3: Start from the base rate

Begin with how often this kind of thing works, before reading any news.

- **US stock index:** run `python tools/market_odds.py today`.
- **One company:** worse than the index. Most individual stocks have
  returned less than T-bills over their lifetimes, and about 4% of companies
  created all the net wealth
  ([Bessembinder](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2900447)).
- **A hot theme:** see Module 14's list. The technology can win while its
  shareholders lose.

## Step 4: Adjust for the news, but only a little

For each piece of news, ask four questions:

1. **Is it already in the price?** If it's on the front page, mostly yes.
   Only the *surprise* moves prices.
2. **Which lever does it pull?** Profits, interest rates, or fear. Fear alone
   usually fades. Damage to profits or higher rates can last.
3. **How long does it last?** Weeks, or years?
4. **What happened the last few times?** Name the cases, including the ones
   that disagree.

**Limit: all the news together moves one-year odds by 10 points at most.**
Beyond that you need a named, tested reason. This limit comes from testing.
Replaying every month since 1920, the long-run average scored 0.191 for
one-year calls (a coin flip is 0.250, lower is better). Adding price level
and trend improved that only to 0.189.

## Step 5: Check it against people betting real money

Compare with prediction markets, bond yields and analyst targets. If you
disagree by more than about 10 points, write down what you know that they
don't. Analyst targets lean optimistic, so give them the least weight.

## Step 6: Size the damage in dollars

"−50%" is abstract. "$10,000 becomes $5,000 and may take 5 years to return"
is not.

| Risk | Example | A bad stretch looks like |
|---|---|---|
| 1 Very low | Insured savings, T-bills | Inflation outruns you |
| 2 Low | 5 to 10 year Treasuries, TIPS | Prices drop when rates rise. Held to maturity, you get what was promised |
| 3 Medium | Stock and bond mix | −25% to −35% |
| 4 High | Broad stock index | −50%, five years or more to recover |
| 5 Very high | One stock, one sector, gold, crypto | −70% or worse, and it may never return |

Gold belongs in row 5 on history: from January 1980 it took 26 years to get
back to even, and that is before inflation.

## Step 7: Give the answer in this form

> **Verdict:** good / fair / poor place for this money, for this time frame
> **Direction and odds:** e.g. 70% chance it is higher in 12 months
> **Likely range:** bad case, middle, good case, in dollars
> **Risk:** 1 to 5
> **Versus safe money:** what it has to beat today
> **Why:** two or three reasons, with sources
> **What would change my mind:** specific and checkable
> **Alternative:** the simplest option that does the same job

Then log it in [`journal/FORECASTS.md`](../journal/FORECASTS.md) and score
it when it comes due. A 70% call *should* miss three times in ten. If 70%
calls come true half the time, the method needs fixing.

## Warning signs that end the analysis

- "Guaranteed" returns above the T-bill rate
- You can't explain how it makes money
- You can't get out when you want to
- Someone is rushing you
- You would have to borrow to do it

## Checkpoint

- You need a house deposit in 18 months. Why doesn't the stock forecast matter?
- Bad news breaks and the index falls 3% that morning. What is left to trade on?
- Your odds are 85% and the prediction market says 60%. What do you do?
- Why is a 70% forecast that failed not proof of a bad forecast?

**Back to:** [README](../README.md) · [Module 7 – Building a Strategy](07-building-a-strategy.md)
