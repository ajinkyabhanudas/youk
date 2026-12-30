# Find its twins

A team has just fixed a bug. The fix shows a mistake these people really make, in code they care about. Mistakes are seldom made once. Find where the same one still lives.

1. **Name the mistake, not the bug.** From the fix and its test, write one sentence that would be true of other places too: not "sorting fails on column X" but "a list that came from the user is compared without allowing for missing values". Then write it a second way, wider or from another side: what did the author believe that was not so?
2. **List every place it could be.** Search the whole code base: the same call, the same helper, the same kind of value, the sibling class, the other format, the other way in, the copy of this code made long ago, the places the fix's author would have had to remember. Eight to fifteen places. The rest of the function just fixed counts too, if the fix fell short.
3. **Try them.** Write small scripts or tests that call the real code in the way the fixed bug was met, and run them. Many at once is fine.
4. **Keep what truly breaks.** For each real twin write one test file that fails because of it and would pass if it were put right. Test what a user or caller would notice, not how the code is written inside. It must fail for the reason you give, not because of a wrong import, a missing package or your own mistake.
5. **Would they fix this one as well?** They fixed the first. Keep a twin only if somebody would meet it in ordinary use and it hurts about as much. If comments, docs or tests say it is meant to be so, throw it away.

What you could not make fail, leave out.
