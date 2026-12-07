# The request about the disc edition that was never sent — an internal note

**State: closed. Nothing was sent, and nothing is to be sent.**

This file used to hold a letter to the author of the port this fork was made from, and the
instructions for posting it. **Both were removed on 2026-12-07.** The owner had decided that day
that neither upstream is contacted (`docs/DECISIONS.md` F-043), and confirmed it in these words
(F-044):

> Aucune communication externe avec CalinGraphics ou ReXGlue. Conserver uniquement la documentation
> interne.

What remains is the history of a question this project once meant to ask, for its own record. It
is addressed to no one, and none of it is an instruction to anyone. The file keeps its name because
older documents refer to it.

## 1. What the request was for

Written on 2026-12-06 (F-011), when the plan was still to **buy the exact disc** the port had been
built from. `docs/LOT-01_EXECUTABLE_COMPARISON.md` had just established that our copy and that one
are the same game built twice, with addresses that do not transfer; and the port's repository
publishes two SHA-256 values about its copy and nothing a listing for a used disc could be judged
on beforehand.

The request would have asked for six things, **all of them metadata**:

1. the title id and the media id from the XEX header;
2. the executable version and minimum version;
3. the commercial reference and barcode on the sleeve;
4. the region flags and the sleeve's languages;
5. how the two SHA-256 values were computed;
6. whether other discs were known to give the same two hashes.

**No file** was to be requested, and one offered would have been declined.

## 2. Why it was never needed

| | |
|---|---|
| The question was answered elsewhere | the media id and the version it asked for were found in a public repository, and the two builds were measured against each other (F-016) |
| The purchase was abandoned | the owner kept our own 0.0.0.3 copy, and its configuration was rebuilt against it with upstream's own tools (F-017, F-020, F-022 to F-026) |
| Nothing records that it was sent | not this repository, not its history. On 2026-12-07 the owner settled the rest: it is not to be |

So the request was moot within a day of being written, and a first match was played on the copy
the project already had (F-028).

## 3. What it offered in exchange, and where that went

The draft offered two findings about the SDK both projects pin: the fetch exponent read from the
wrong word on Vulkan, and the tests that cannot run or that fail on Linux. They were verified again
on 2026-12-07 against the SDK's head, where all of them are already corrected or handled. That
verification is `docs/UPSTREAM_REPORTS.md`, findings 1, 3 and 5 — an internal record too.

## 4. What stays in force

Two rules the draft carried do not depend on anyone being contacted, and still hold:

- **no file from a copy of the game** is requested, accepted or stored from anyone: no XEX, no
  image, no dump, no save;
- **no purchase** without the owner's agreement.

And the decision itself: no issue, no pull request, no comment and no message goes to the port's
author or to the SDK's developers, on any channel. Reopening that is the owner's decision alone.
