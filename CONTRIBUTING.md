# Contributing to AI Tools

Thanks for helping keep this list useful. Please read this before opening a pull request.

## What belongs here

- The tool is **AI-powered** at its core, not a regular product with an AI checkbox.
- It is **publicly available** (free, freemium, paid, or open source) and has a working website or repository.
- It is **not already listed**. Search the README for the name and the domain first.

## How to add a tool

1. Pick the **one** category that fits best. Don't list the same tool in several categories.
2. Add a single line at the **end** of that category, in this exact format:

   ```markdown
   - **[Tool Name](https://example.com)** - One-sentence, neutral description of what it does.
   ```

3. Keep the description short (one sentence, under 300 characters), factual, and written in English.
   No marketing claims ("best", "revolutionary", "#1"), no emoji, no pricing details that will go stale.
4. Use the tool's canonical URL. **No tracking or referral parameters** (`utm_*`, `ref`, affiliate links).
5. **One tool per pull request.** Title it `Add <Tool Name> to <Category>`.
6. Don't edit the tool counts or badges. They are regenerated automatically after merge.

## Checking locally

Before opening a pull request, run:

```bash
python3 scripts/readme_stats.py --check
```

It flags formatting problems, duplicate names or URLs, and tracking parameters. The README stats workflow runs the same check on every pull request.

## For maintainers

The tool counts and badge are generated. The README stats workflow regenerates them on `main` after each merge. To refresh them by hand, for example when the workflow is disabled, run the script without flags and commit the result:

```bash
python3 scripts/readme_stats.py
```

## Other changes

Fixing a dead link, an outdated description, or a tool in the wrong category is just as welcome as adding new ones. If you're the maker of a tool, say so in the pull request description.

Maintainers may decline entries that don't fit the list, even if they follow the format.
