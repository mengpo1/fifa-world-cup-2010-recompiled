# A request to the upstream author about the disc his port was built from

**Draft. Never sent, and not to be sent.** The owner decided on 2026-12-07 that neither upstream is
contacted (`docs/DECISIONS.md` F-043). What follows is kept as history, as it was written on
2026-12-06, and none of it is an instruction to anyone.

**It was moot before that**, since F-016 and F-020: the question it asks was answered from a public
source and the purchase it prepared was withdrawn. The two SDK findings it offered in exchange were
verified again on 2026-12-07; they are in `docs/UPSTREAM_REPORTS.md`, an internal record.

## Why it is worth sending before anything is bought

`docs/LOT-01_EXECUTABLE_COMPARISON.md` establishes that our copy and his are **the same game built
twice**. Of the thirteen instructions another project published from its own image, eleven are
byte-identical in ours at `+0x600` and the two remaining are the same branch with a shifted target,
one by `+0x600` and one by `+0x20`. What does not transfer is the addresses — seven entry points
named in prose all land inside our function bodies — and his repository publishes only two SHA-256
values about his copy: no title id, no media id, no version. So a listing for a used disc cannot be
judged before buying it.

Four of the six items below would change that. They cost him a minute with his own `tools/xexinfo.py`.

## The message

> Subject: the exact disc edition `fifa-world-cup-2010-recompiled` was built from
>
> Hello,
>
> I am working on a Linux and macOS port of your recompilation, as a fork that keeps your history,
> your BSD 3-Clause licence and your credits. The host side of your project turned out to need very
> little: three files touch a Windows API, and the ReXGlue SDK already builds for `linux-x64` and
> `mac-arm64`.
>
> My own disc is a different European SKU from yours. Both of my module hashes differ from the two
> your launcher checks. The load geometry agrees exactly — `default.xex` at `0x82000000` with an
> image of `0x1F0000`, so ending at the `0x821F0000` your `config/default.toml` comment names, and
> `fifadllzf.xex` at `0x82300000` — and the code agrees too: of thirteen instructions another
> project published from its own copy, eleven are byte-identical in mine and the other two are the
> same branch with a shifted target. But the addresses do not transfer. The displacement is not
> constant: `+0x600` in one neighbourhood, `+0x20` for a branch into the import thunks. Seven
> functions your `boot_fixes.cpp` and that project's notes name by address all land a few hundred
> bytes inside a function body in my image rather than at its start. So `pc/config/*_pointers.toml`
> does not apply to my copy, and I would rather not re-derive 17 024 pointers than risk a
> configuration nobody can maintain.
>
> Rather than re-derive 17 024 code pointers, I would like to buy the exact edition yours was built
> from. Your repository publishes the two SHA-256 values, which settle the question once a disc is
> in hand, but not what would let me judge a listing beforehand. Could you share, for both
> `default.xex` and `fifadllzf.xex` where it applies:
>
> 1. the **title id** and the **media id** from the XEX header (`tools/xexinfo.py` prints both);
> 2. the **executable version** and minimum version fields;
> 3. the **commercial reference and barcode** on the sleeve, and the publisher's catalogue number if
>    it is printed;
> 4. the **region** as the header's region flags, and the **languages** as the sleeve lists them;
> 5. how the two **SHA-256** values were computed — over the file exactly as your `disc.py` extracts
>    it, I assume, but a one-line confirmation would avoid a false negative on my side;
> 6. whether you know of **other discs** that produce the same two hashes, which would widen the
>    search.
>
> For reference, here is my own copy, so the two can be told apart immediately:
>
> | | |
> |---|---|
> | Disc | XGD2, PAL |
> | Title id | `454108E4` |
> | Media id | `6CCD3565` |
> | Version | `0.0.0.3` |
> | Region flags | `0x00FF0000` — every PAL bit, no NTSC bit |
> | `default.xex` | load `0x82000000`, image `0x1F0000`, SHA-256 `DCE08CE3…E287` |
> | `fifadllzf.xex` | mapped `0x82300000`, image `0x1850000`, SHA-256 `788474D3…6485` |
>
> I am asking for no game file and no dump of anything — only these header and sleeve fields.
>
> Two findings of mine may be worth something to you in exchange. First, the SDK commit you pin
> reads a texture fetch's exponent adjust from fetch-constant **word 4** instead of **word 3** in
> its SPIR-V translator, so on Vulkan every fetch is scaled by `2^(LOD-bias bits)`; another project
> reported a character rendering black and geometry vanishing from it. Your Direct3D 12 build is
> unaffected — the DXBC translator already read word 3 — and upstream fixed it in `71275d3`, two
> weeks after your pinned commit. Second, that SDK's PowerPC instruction tests ship binutils that
> cannot run on NixOS, and four of its time-conversion tests fail on any platform whose
> `std::chrono::system_clock` ticks in nanoseconds, the NT epoch being outside int64 nanosecond
> range; neither affects Windows.
>
> Thank you for the work, and for publishing it under a licence that makes this possible.

## Where to publish it

| | |
|---|---|
| Channel | a **GitHub issue** on the upstream repository. Issues are enabled (0 open); Discussions are not |
| Exact link | **https://github.com/CalinGraphics/fifa-world-cup-2010-recompiled/issues/new** |
| Template | the only template is *Problem report*, which does not fit; there is no `config.yml`, so **blank issues are allowed** and the link above opens one |
| Title | `Which disc edition was this built from? (title id, media id, version, barcode)` |
| Labels | none to set; the project uses no label scheme |

**Why not sent from here.** Opening an issue needs a GitHub API token. The deploy key of this
repository grants git access over SSH and nothing else, and no token exists in this environment. So
the message above is for the owner to publish, or for whoever holds an account on the project.

One courtesy worth observing: their issue template opens with *"Please don't ask for game files
here: those requests get closed."* The message asks for no file, and says so explicitly in its last
paragraph — that sentence should stay in whatever is posted.

## Answering rules

- **No file** is to be requested, accepted or stored: no XEX, no image, no dump, no save.
- If he offers one, it is declined, and the reason is stated plainly.
- His answer is recorded in `docs/LOT-01_EXECUTABLE_COMPARISON.md` §5.2 with its date and its source,
  separating what he measured from what he remembers.
- **No purchase** before the owner's agreement, whatever the answer.
