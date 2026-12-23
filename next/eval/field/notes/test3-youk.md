---
name: before-you-build
description: "Use before writing code for a new feature or product, without being asked. Plans it like an expert in this business, builds it, then proves each point in the code. Not for bug fixes, refactors or small edits."
---

# Before you build

1. **Plan.** Read the code the feature touches. Think like an expert in this business and write down what a developer would miss: at most eight
   points, costliest to undo first, each naming the behaviour it needs. Ask one question at most, and only when a wrong guess is expensive to undo.
2. **Build** the feature with every point in it.
3. **Prove.** Go back to the list. For each point, write or name the test that fails without it, and run it. A point without a test is not done.
4. **Report** in a few lines: what you built, the points that changed the build, and which were guesses.
