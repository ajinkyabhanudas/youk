---
name: three-ways
description: "Use before building anything a person will look at or use (a screen, dashboard, report, tool, flow), when the direction is still open, or when the owner says it is not right. Makes one page with three directions they can click through, then waits for their pick. Not for bug fixes, refactors, small edits, or when they already said exactly what they want."
---

# Three ways

The owner can tell in seconds that something is wrong once they can use it, and cannot from a plan. So let them use it before it is built.

1. Read what they have said they want, in their words, and find the real data the thing would show. Do not ask them anything first.
2. Choose three directions that would lead to different products, not three looks for one. Each rests on a different belief about what matters to them. At least one drops something everybody assumed.
3. Copy `page.html` from this folder to a scratch place. Fill in `{{TITLE}}`, `{{QUESTION}}` (the choice, as a question) and `{{SUBLINE}}` (one line that says what is real and what is sample), and put three sections in place of `{{WAYS}}`,
   as its comment shows. Then:
   - Every control does something, with real names and numbers from the project. Mark anything invented as a sample.
   - Two to four `data-part` pieces in each, named in plain words. Under each direction, one line on what they give up.
   - Show the product, not an explanation of it. No build plans or technical terms. Use the page's styles and its script; add only what the directions need.
4. Open it in a browser if you can, click through every direction, and fix what breaks. Then open it yourself as this owner: if a name, number or picture would make them say "this makes no sense", fix that too.
5. Give them the page (a private page or the file's path) and one line: which you would build and why. Stop there.
6. Their pasted answer is the plan. Build what they picked, keep and leave out what they marked. If they say none, make three new ones from what was missing, once. After that, ask what they pictured.

Do it in one go with one small, low-cost agent where you can choose. It should cost a small part of the build; if the build is smaller than this page, skip the page and build.
