"""Plain-language debriefs shown after each round is locked. Numbers are filled in from live results."""

R1 = """**Which charts earned their place?** Four of the eight carry real signal on this data:
the **share of buyers** (only about 1 in 6 leads buys — remember this in Round 4),
**buy rate by subsidy**, **environmental concern by outcome** and **buy rate when income is missing**.
Age, gender, current car and city type are close to flat.

*Business lesson:* an analyst's time is a budget. Look first at the outcome's base rate, then at the
variables you could act on."""

R2 = """**Missing is not random here.** Leads who left income blank bought at **{miss_rate:.1%}**,
against **{fill_rate:.1%}** for those who filled it in. The blank itself is information.

- *Drop rows* throws away {dropped:,} training leads and, next month, leaves leads with blank income
  unscored, so they are never called.
- *Mean / median* fills the gap but hides the pattern.
- *Median + "was missing" flag* keeps the rows **and** lets the model learn from the blank.

*Business lesson:* ask **why** data is missing before choosing how to fill it."""

R3 = """**A question to sit with:** *when* is each column recorded? `Followup_Calls_Logged` is entered by the sales
team **after** a lead has bought or walked away. You will see what that means in Round 6."""

R4 = """**The accuracy paradox.** A model that predicts *nobody buys* is right **{base_acc:.1%}** of the time,
because most leads don't buy, and it earns **₹0** because it never calls anyone.

Accuracy rewards being right about the easy majority. The business earns money on the minority
(the buyers), so judge models by what they help you **do**: AUC tells you how well a model ranks leads;
profit tells you what that ranking is worth."""

R5 = """**Why 0.5 is the wrong default.** A wasted call costs ₹12,000; a missed buyer costs ₹36,000 of margin.
Missing a buyer is three times worse, so you should call people even when they are *less* than 50% likely to buy.

Elkan's (2001) rule gives the break-even probability: **cost ÷ margin = 12,000 ÷ 48,000 = 0.25**.
On validation, your model's profit peaked at **{best:.2f}**; you chose **{chosen:.2f}**.

*Business lesson:* the threshold is a business decision, set by costs, not a statistical convention."""

R6_LEAK = """**Leakage.** `Followup_Calls_Logged` looked like your strongest predictor, but it is recorded *after*
the outcome. Next month, no follow-up calls have happened yet, so the column is blank, and the model
loses the signal it leaned on. Validation promised {val_profit}; reality delivered {next_profit}.

*Business lesson:* for every feature ask, "would I know this **at the moment I decide**?" """

R6_CLEAN = """**No leakage.** You left out `Followup_Calls_Logged`, which is recorded after the outcome, so your
validation promise held up next month. That discipline is worth more than any algorithm choice."""
