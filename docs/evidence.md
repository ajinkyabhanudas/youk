# Give your agent your users, not more instructions

Twelve tests taught us this. Asked to build from a request and the code alone, agents missed most of what the owners later regretted, and more instructions
helped only a little. With usage data, complaints and team notes beside the code, a plain mid-size agent found the real problem in 10 of 10 invented products,
even though the owner had asked for something else. Nobody told it to look.

*"No-shows doubled, people forget, add a reminder."* The agent built the reminder, and opened its message with the real cause: since a November change,
people moved up from the waitlist were booked in without being asked, and half of them never came.

## Do this in your own repository

```
data/              raw usage: one row per account, session or order, with dates
support/tickets.md what customers wrote, in their words
notes/             short dated notes: releases, meetings, what you tried and how it went
```

1. **Say in the README that these folders exist.** One line each.
2. **State the goal and its number in your request:** "28% to 18% since October", not only the feature.
3. **Keep raw rows, not averages.** In most of the ten cases the average hid the cause.
4. **Write down failed experiments.** One agent refused to switch on a feature because a note and old data showed it had failed before.
5. **Remove names, emails and phone numbers first.** Never commit customer data to a public repository.

If your agent can already query your analytics and support tools directly, that may do the same job. We have not compared the two.

## How sure are we?

Not very, yet. The products were invented, their evidence was tidy, and each was tried once with one model. [The cases, answers and limits](../next/eval/outcome/PROTOCOL.md)
are published. A real product is the next test, and the only one that counts.
