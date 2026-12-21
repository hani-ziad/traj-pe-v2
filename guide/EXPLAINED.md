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

## After the first reviews (21 December 2026)
- We checked every AI-written set of days on its own. The ones that know the city are already good; the ones that don't (no city name, or another city's days) are much worse alone, and Traj-PE's private voting brings them up to the good level in the big cities. Voting with random fake people instead makes things worse. So the private data really do the work when the AI's picture is rough.
- We repeated the main comparison on five more random ways of splitting the people: Traj-PE won every time.
- We tested the privacy audit by breaking the method on purpose: with 10 times too little noise the audit catches it; with half the noise it does not. So the audit only catches big mistakes.
- The two missing competitors still could not be run as published (one needs data at every time step; the other's public code copies the start of real trips when it generates).

## After the second reviews
- Even with no AI at all (random starting days), Traj-PE beats PrivTrace in the two big cities. So there the private voting itself is the main reason it wins; the AI adds a bit more. In the small cities the AI does almost all the work.
- Moving the AI's days 12 km away from the city centre does not fool the big-city result: voting still finds the right places.
- About a fifth of Traj-PE's points in San Francisco land in the bay, because the small random moves ignore the coastline. That is a real weakness we report.

## After revision 2
- We added two more competitors: a small neural network trained with privacy (DP-VAE) and DPTraj-PM. Traj-PE beats both in every city.
- If the small random moves are not allowed to land in water (using a free public land map, no privacy cost), the water problem disappears and San Francisco gets clearly better. This was tried after the reviews, so it is an extra, not the tested method.
- Why stolen memory can't explain the big-city win: it still wins there when the AI is not told the city, its days are moved away from the centre, they come from another city, or are random. None of those can contain real records of the city.

## Target journal and framing (21 Dec 2026)
- Now aimed at MDPI Applied Sciences (Q2). Authors: Hani AbuSharkh (first, corresponding), Azmi Alazzam, Asem Omari, Ghassan Malkawi, Lama Al lbaisi. The code repository is now public, HCT pays the publishing fee, and the package (paper, source, two supplementary zips, cover letter, three suggested reviewers) is ready; only the upload is left.
- New title: "Is the Language Model Doing the Work? A Frozen-Protocol Test of LLM-Seeded Private Evolution for Trajectory Data".
- The main message: Traj-PE beats the other private generators, but the AI's days alone are already very good, so AI-seeded private methods must always be compared with the AI alone.

## Why the neural-network baseline gets worse with more budget
- We checked: with less noise its points bunch up in the city centre, because the privacy clipping lets it learn only the average in the training time we gave it. Without privacy the same network is as good as Traj-PE on density. So this baseline is weak because we did not tune it, and the paper says so.

## A competitor that also gets the AI's days
- We gave PrivTrace the same AI-written days by simply mixing them into its output (half and half). When the AI knows the city, this simple mix is as good as Traj-PE on density (Traj-PE is still better on trips). When the AI is not told the city, the mix is poor and Traj-PE is far better in the big cities. This is the fairest picture of what the private voting really adds.

## A bug found by the last review
- Our own simple Markov competitor added too little noise for the privacy level it claimed (it counted a person's repeated moves several times). We fixed it and reran it; it got slightly worse, and no main result changed.
