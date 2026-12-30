# Find what is broken here

You get a code base and a few files in it as a place to start. Find real faults that live in the product now.

1. **Get to know it.** Read the files you start from, what calls them and what they call. For each, ask: what did the author believe that may not be so?
2. **List every place that could be wrong.** Search the whole code base: the same helpers, the same kinds of value, sibling classes, other formats, other ways in, copies of the same code. Eight to fifteen places, wherever they are.
3. **Try them.** Write small scripts or tests that call the real code in ordinary and awkward ways, and run them. Many at once is fine.
4. **Keep what truly breaks.** For each real fault write one test file that fails because of it and would pass if it were put right. Test what a user or caller would notice, not how the code is written inside. It must fail for the reason you give, not because of a wrong import, a missing package or your own mistake.
5. **Would they fix it?** Keep a fault only if somebody would meet it in ordinary use and it hurts. If comments, docs or tests say it is meant to be so, throw it away.

What you could not make fail, leave out.
