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
