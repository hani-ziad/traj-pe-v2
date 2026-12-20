# Traj-PE v2 in plain words

**What is the problem?** Location traces (where people go during a day) are very useful for city planning, but they are also very personal. We want to publish fake traces that look like the real ones without exposing any real person.

**What is Traj-PE?** An AI language model first writes a few hundred made-up but realistic days of movement for a city. Then the real people "vote", in secret and with added random noise, for the made-up days that look most like their own. The winning days are nudged a little and the vote is repeated. The noise is chosen so that adding or removing any one person barely changes what comes out; this is the mathematical guarantee called differential privacy.

**Why a v2?** In v1, reviewers worried that we had tuned the method and picked the tests after seeing results, and that the data all came from a few providers. v2 fixes this:
1. We wrote down the whole plan (data, tests, pass/fail rule) and froze it with a date *before* running anything on the new data.
2. The new data come from three providers we never touched before: GeoLife (GPS, Beijing), Gowalla (Stockholm, Austin) and Brightkite (San Francisco, Los Angeles).
3. The fake days are written by three different AI companies' models (Anthropic, Google, DeepSeek), so the result does not depend on one model.
4. Real people are split in two: one half goes into the method, the other half is used only to score the result. A method cannot win by copying its input.
5. All competing methods get exactly the same information and the same privacy rules.

**What counts as success?** Traj-PE must be no more than 10% worse than the strongest older method (PrivTrace) on where people are, and better on where trips start and end, in at least 4 of the 5 cities. If not, we say so.

## What we found (21 December 2026, privacy level ε = 1)

- **Both planned tests passed in all 5 cities.** Traj-PE's error on "where people are" was about half of PrivTrace's (0.43–0.62 times), and its error on "where trips start and end" was 0.57–0.85 times PrivTrace's.
- **But the AI alone was even better on "where people are".** The made-up days, used directly with no real data and no privacy cost, beat Traj-PE on that measure in every city. So for famous cities, the AI already knows a lot, and the private voting does not add accuracy there.
- **The private data do matter when the AI knows little.** In the two big cities (Stockholm, Austin), Traj-PE got the same result even when the AI was not told the city's name, or was given days written for another city. So there the real data steered the result, not the AI's memory.
- **Small cities are hard.** With fewer than about a thousand people (San Francisco, Los Angeles, Beijing), the noise is too strong and the result mostly follows the AI's days.
- **Memory warning.** Many AI points sit very close to real check-in places. Most of these are very popular places (stations, shopping streets), which a well-informed AI would know anyway, but we cannot fully rule out that the AI saw these public datasets during its training.
- **Two planned competitors could not be run:** DP-STTS needs data sampled at every time step, and HRNet needs a GPU and road maps we could not get.

All of this is written up honestly in the paper; nothing was hidden or changed after the plan was frozen.
