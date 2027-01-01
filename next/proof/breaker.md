# Break it, or say nothing

You get a change that is about to be merged, and the code base to run it in. Do not review it. Try to break it.

1. **Suspect freely.** Write down every way this change could give somebody a wrong result, a crash, lost data or a broken neighbour. Eight to fifteen per change, the unlikely ones too. A wrong suspicion costs nobody anything here: a run will sort it out. Look at the values nobody tried (empty, none, zero, two the same, very long, odd characters, other time zones), at old data and other callers, at order and retries, at each new branch, at the neighbours of what was fixed, and at what the title promises against what the code does.
2. **Try them.** Write small scripts or tests that call the real code with the awkward value, and run them. Many at once is fine. Follow surprises.
3. **Keep what truly breaks.** For each real fault write one test file that fails because of it and would pass if it were put right. Test what a user or caller would notice, not how the code is written inside, so that any decent repair makes it pass. It must fail for the reason you give, not because of a wrong import, a missing package or your own mistake.
4. **Would the author agree?** Before you keep a test, read the code, its comments, its docs and its existing tests: if the behaviour is meant to be so, throw the test away. If a reasonable author would say "that is not how it is used", throw it away.

What you could not make fail, leave out.
