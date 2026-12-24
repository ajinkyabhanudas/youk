# First yes

**The pick.** People who sell made-to-order work do not mainly lose money to extra requests. They lose the job. So the product is the few minutes between "here is what I need" and "yes": the client's words go in, they touch a first version,
they point, it changes, the price follows, and the agreement writes itself.

**Why this and not the quote page.** In three 2026 surveys of agency owners, finding or winning clients was the top problem (30%, 53% and 74% of those asked, worded differently each time); scope creep was named by 16% in a fourth.
Many tools write proposals and many make prototypes. A short search found none that joins the client's words, something to touch, the price and the yes.
**What it takes from youk.** Build for the moment of use, not the request. Name the choices the client may regret before they are built. In test 14, "show it, let them react, correct exactly that" was never rejected (0 of 60 marks), on invented clients.
**What the tests say.** Judges playing twelve invented clients compared it with a plain "build a prototype" and a written proposal (`test/PROTOCOL.md`). Our own prompt failed twice, the second time by one mark, so `MAKE.md` is now the plain sentence with a fixed reply format and no made-up prices.
Once every seller gave a real price and date, a plain prototype only tied with a good written proposal. So the seller's facts go in at the start, and web and software sellers come first: that is where showing did best, in a very small sample.
**What is not known.** Whether it wins more work. No real client has used it. The page counts quotes sent and won, and says to stop after ten if yes does not come at least half as often again. Ten quotes can still move by luck.

- `MAKE.md` makes the first version, `CHANGE.md` corrects it. `page/index.html` carries a copy of both; `tests/test_first_yes.py` keeps them the same.
- `page/example.json` is one real output of an earlier `MAKE.md`, from an invented dog groomer's message, written by a mid-size model in one go.

## The web app

The page in `page/` keeps everything on the seller's screen. `app/` lets the client open a link on their own phone, with no account: they use it, change it and say yes, and nothing can be agreed while a change has no price. Python standard library only.

```bash
cd next/first-yes/app
FY_URL=http://localhost:11434/v1 FY_MODEL=your-model python3 server.py
```

It works with any model: `FY_API=openai` (the default) for any compatible endpoint, or `FY_API=anthropic`. `FY_KEY` holds the key. To host it, build the `Dockerfile`, keep `/data`, and put HTTPS in front.

- **Each version and each change is a model call that the host pays for.** Limits: 8 changes for a client per job (`FY_CLIENT_CHANGES`), 20 more a day per seller (`FY_OWNER_DAY`), 200 a day for the whole site (`FY_DAY_CALLS`). There is no sign-up, so the last one is what protects the bill.
- A made page runs boxed in: its own script, no network, no storage, no way into the app.
- **Known gaps.** A seller is known only by a cookie, so clearing it loses their jobs. The typed name is a record of a yes, not a legal signature. No email, no payment.
- The score counts yes before and after, extras agreed before starting, and clients who went on to start a job of their own.
