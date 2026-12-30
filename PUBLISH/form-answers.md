# Draft answers: GPTZero bounty form (research option)

Form: https://forms.gle/iuJiJLxWTiqKCmgm7

These are drafts for Kyzer to review. Nothing has been submitted. The form's exact field labels were not checked, so match each answer to the closest field.

## Submission type

Research.

## Title

GPTZero 5.0b excerpt flips on pre-2020 prose came from windows cut mid-sentence

## Author

Kyzer Phneh

## Links

- Write-up (Substack): [SUBSTACK LINK]
- Data and code: https://github.com/kyzer1023/gptzero-excerpt-vs-document-2026
- Model tested: GPTZero 5.0b, API `modelVersion` `2026-11-04-base`

## Summary

I scanned unmodified 300-, 500- and 750-word windows from 269 human-written documents published before 2020 (446,098 words) and compared each window with its parent document. GPTZero 5.0b flagged 2 of 3,935 excerpts (0.051%, Wilson 95% upper bound 0.185%) whose full documents scored human. Both flips were 300-word windows from two literary-criticism articles from one journal, and both windows end mid-sentence. Cut back to the last complete sentence, they scored 0.17% and 3.4% AI instead of 100%. A paired follow-up rescanned windows cut at a sentence end. Of the 9 windows that scored 75% or more when cut mid-sentence, none reached 75% after being trimmed or extended to a sentence end. A size-matched control then cut those same 9 windows at other points that still ended mid-sentence. Those cuts often stayed at or above 75%, and in every pair they scored higher than the completed-sentence window of the same length. So completing the sentence lowered these scores more than a similar-size edit that still ended mid-sentence.

## Key results

- Study flips: 2 of 3,935 eligible windows (0.051%; Wilson 95% upper bound 0.185%). Both are 300-word windows ending mid-sentence.
- Sentence-trimmed controls for the two flips: 100% to 0.17%, and 100% to 3.4%.
- 300-word windows: 2 of 2,094 flips. 500-word windows: 0 of 1,142. 750-word windows: 0 of 699.
- Paired follow-up, score-blind sample (462 windows): 1 of 462 at or above 75% cut mid-sentence; 0 of 462 trimmed and 0 of 462 extended (Wilson upper bound 0.82% each). The mid-sentence score was higher than the trimmed score in 405 of 462 pairs and higher than the extended score in 418 of 462.
- Tail census (38 windows already at 5% AI or more, chosen by score): 8 of 38 at or above 75% cut mid-sentence; 0 of 38 trimmed and 0 of 37 extended. Exact McNemar p = 0.0078 (trimmed) and 0.0156 (extended).
- All pairs pooled: 9 windows at or above 75% cut mid-sentence, from 6 documents; 0 stayed at or above 75% after trimming or extending.
- Size-matched mid-sentence control on those 9 windows: 5 of 9 shorter controls and 4 of 9 longer controls stayed at or above 75%. The trimmed versions: 0 of 9. The extended versions: 0 of 8. The mid-sentence control scored higher than the completed-sentence window of the same length in 9 of 9 shorter pairs and 8 of 8 longer pairs (exact sign tests, p = 0.0039 and 0.0078).
- No trimmed or extended passage reached 75% AI.

## Limits to mention

- The documents are a genre sample, not a random sample of pre-2020 prose.
- The size-matched control covers only the 9 windows already at 75% or more. A small edit that still ends mid-sentence can itself lower a 100% score: 4 of 9 shorter controls and 5 of 9 longer controls fell below 75%.
- The Lehman Brothers control windows did not clear when the sentence was completed (the Q2 2008 window went from 100% to 64% trimmed and 42% extended). They are financial-release boilerplate and are kept out of the claim.
- Some documents in the follow-up's hunt genres are dated 2020 or 2021, or are undated.

## Credits and API usage

- Model: GPTZero 5.0b via the API, `modelVersion` `2026-11-04-base`. About 1 credit per word.
- First wave and expansion 1: 1,094,652 credits of logged prediction words (usage-stats showed 1,098,752 used), before the account was reset to a new 2,000,000-credit sponsored allocation on 4 December 2026.
- Expansion 2: 839,972 credits logged (1,823 predictions), under a 925,000-credit cap.
- Paired follow-up: 268,890 credits for 877 successful predictions (ledger 269,204, counting one failed HTTP 502 attempt), under a 280,000-credit cap.
- Size-matched mid-sentence control: 5,470 credits for 18 predictions, under a 6,000-credit cap.
- Account balance after the last scan: 226,856 credits left.

## Suggested attachments or extra links

- Repository: https://github.com/kyzer1023/gptzero-excerpt-vs-document-2026
- Draft in the repository: `research/DRAFT.md`
