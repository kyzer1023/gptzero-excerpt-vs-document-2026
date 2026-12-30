# ngo_report

## Selection rule

Chose ngo_report because Carnegie Endowment's public archive provided reliably retrievable English HTML, a visible publication date, named-person Article metadata, and a separate body. The Met returned HTTP 429. The Carnegie sampling frame was the four linked Carnegie posts sitemaps at https://carnegieendowment.org/sitemaps/posts-{0,1,2,3}.xml, fetched in this session. Deduplicate the exact loc strings matching https://carnegieendowment.org/posts/YYYY/MM/SLUG with one slug segment and no query or fragment. For each year 2008 through 2019 in ascending order, sort the UTF-8 URLs by ascending SHA-256 bytes, breaking ties by URL. Use the first two qualifying pages among the first 45 ranks. Require exact English URL and visible date with corresponding Article metadata, matching publication year, named person bylines, and policy prose in the archive's article, commentary, opEd, oped, legacyinthemedia, analysis, opinion, or blog types. Exclude transcript turns, lists, tables, block quotations, embedded documents, unsupported layouts, and residual editorial matter. Do not rank by subject or apparent detector behavior. Across years, cap each bylined person at two and reject repeated titles. Use 800–1,366 words for the first annual slot and 800 to min(1,500, 2,166 minus the first count) for the second. This gives a maximum of 25,992 words at 24 articles. The numeric suffix is the one-based URL rank within its year. Fetch with curl as the User-Agent. The local hook research/.ngo-work/sitecustomize.py used for the verbatim driver sleeps 1.1 seconds before each GET and stops requests to a host following HTTP 403 or 429.

## Totals

24 documents, 23,697 words, 805 min, 1292 max, 987.38 mean, 2008–2019, 12 years, 25 distinct named authors. Live --fill and live verification each reported 24 ok, 0 failed.

## Note for analysts

Two articles per year are a quota sample from one archive, predominantly syndicated policy commentary, with shared topic and editorial-venue effects and repeat bylines ['Michael Pettis', 'Lina Khatib', 'C. Raja Mohan']. Treat author and original outlet as possible clusters. Front-page decks, syndication credits, figures, captions, and site material were excluded while original prose, headings, and embedded quotations were kept. The archive explicitly credits originals in another language for ngo-2012-14 (Arabic), ngo-2014-04 (Arabic), ngo-2015-07 (Arabic). Publication languages elsewhere are uncertain. A simple double-quote heuristic marked 1.52% of words overall and at most 10.47% in one document, including scare quotes. Exact body hashes and long paragraphs were unique. The visible page dates attest publication. The hashes reflect the live archive as fetched in this session.

## Rejected / failed

Source probes dropped after HTTP 429 from www.metmuseum.org (sitemap.xml, timeline-of-art-history, abstract-expressionism) and HTTP 403 from www.chathamhouse.org (sitemap.xml). www.hrw.org/sitemap.xml returned HTTP 404. Verification driver: 24 ok, 0 failed.
Screened candidate exclusions (year-rank, Carnegie post path, reason):
2008-01 2008/05/carnegie-announces-major-additions-to-china-program-appoints-douglas-paal-in-washington-and-two-leading-scholars-in-beijing — Archive content type: pressRelease
2008-03 2008/01/a-hunger-for-america — The archived body ends with an embedded contributor bio and a notice of a longer version.
2008-04 2008/03/breaking-the-suicide-pact-us-china-cooperation-on-climate-change — Archive content type: other
2008-05 2008/01/pakistans-iranian-shadow — 60 words, annual slot range 800–1309
2008-06 2008/08/evaluating-the-olympics — 175 words, annual slot range 800–1309
2008-07 2008/11/the-presidents-role-in-national-security-teams — 1727 words, annual slot range 800–1309
2008-08 2008/05/obama-and-the-college-educated-vote — 314 words, annual slot range 800–1309
2008-09 2008/08/the-september-12-paradigm — 5070 words, annual slot range 800–1309
2008-10 2008/11/mumbai-attacks — 95 words, annual slot range 800–1309
2008-11 2008/08/historys-back-ambitious-autocracies-hesitant-democracies — 3022 words, annual slot range 800–1309
2009-01 2009/12/the-afghanistan-decision — Archive content type: questionAnswer
2009-02 2009/04/rose-gottemoeller-confirmed-as-us-assistant-secretary-of-state-for-verification-and-compliance — Archive content type: pressRelease
2009-03 2009/06/no-meddling — 225 words, annual slot range 800–1366
2009-04 2009/10/a-small-step-on-the-road-to-reconciliation-between-turkey-and-armenia — Archive content type: questionAnswer
2009-05 2009/01/the-new-disarmament-discussion — 212 words, annual slot range 800–1366
2009-06 2009/06/setting-the-scene-irans-presidential-selections — Archive content type: questionAnswer
2009-07 2009/11/why-countries-resort-to-trade-protectionism — 587 words, annual slot range 800–1366
2009-08 2009/06/financial-crisis-to-top-agenda-of-g8-summit — 439 words, annual slot range 800–1366
2009-09 2009/09/whats-the-right-strategy-for-afghanistan — 304 words, annual slot range 800–1366
2009-10 2009/11/us-should-launch-broad-dialogue-with-middle-east-on-universal-rights — Archive content type: pressRelease
2009-11 2009/04/what-lies-ahead-for-convicted-journalist-roxana-saberi — 173 words, annual slot range 800–1366
2009-12 2009/03/qanda-where-are-the-leaders — 4180 words, annual slot range 800–1366
2009-13 2009/06/muslims-loved-obamas-words-but-are-waiting-for-actions — Contains table, list, block quotation, or embedded document
2009-15 2009/11/a-strategy-for-success-in-afghanistan — Archive content type: pressRelease
2009-16 2009/12/airstrike-in-yemen-targets-terror-operatives — 1834 words, annual slot range 800–1349
2009-17 2009/07/who-needs-a-g-2-here-comes-the-sanded — Contains table, list, block quotation, or embedded document
2009-18 2009/03/rose-gottemoeller-nominated-as-assistant-secretary-of-state-for-verification-and-compliance — Archive content type: pressRelease
2009-19 2009/05/examining-saudi-arabias-85-most-wanted-list — 137 words, annual slot range 800–1349
2009-20 2009/11/the-myth-of-proliferation-resistant-technology — 171 words, annual slot range 800–1349
2010-02 2010/03/in-the-wake-of-the-moscow-bombings — 311 words, annual slot range 800–1143
2010-03 2010/06/its-not-the-pr-stupid — 605 words, annual slot range 800–1143
2010-04 2010/09/us-russia-relations-cannot-improve-unless-russia-reforms — Archive content type: pressRelease
2010-05 2010/02/book-review-bomb-power — 745 words, annual slot range 800–1143
2010-06 2010/12/the-ghosts-of-abkhazia — 781 words, annual slot range 800–1143
2010-07 2010/12/a-world-without-europe — 699 words, annual slot range 800–1143
2010-08 2010/04/global-zero-an-israeli-vision-of-realistic-idealism — 199 words, annual slot range 800–1143
2010-09 2010/08/5-minutes-with-benjamin-netanyahu — Contains table, list, block quotation, or embedded document
2010-10 2010/09/reaching-consensus-at-the-iaea — Archive content type: questionAnswer
2010-11 2010/11/irans-view-of-the-leaked-cables — 241 words, annual slot range 800–1143
2010-12 2010/01/the-rise-of-al-qaeda-in-yemen — 192 words, annual slot range 800–1143
2010-13 2010/02/europes-testwhat-greeces-debt-crisis-means-for-the-world — Archive content type: questionAnswer
2010-14 2010/10/divide-the-iranian-leadership — 290 words, annual slot range 800–1143
2010-15 2010/01/the-continuing-opposition-movement-in-iran — 1323 words, annual slot range 800–1143
2010-16 2010/08/the-last-chance-to-avoid-a-global-trade-war — Author cap
2010-17 2010/09/constitutional-and-legal-framework-prior-to-the-january-25-revolution — Archive content type: other
2010-18 2010/05/turkey-is-the-only-middle-eastern-country-pointing-toward-the-future — 2221 words, annual slot range 800–1143
2010-19 2010/03/baradeis-campaign-and-the-illusionary-advent-of-a-savior — 1273 words, annual slot range 800–1143
2010-20 2010/10/lebanon — Archive content type: other
2010-21 2010/11/destined-to-fail-us-policy-in-the-middle-east-and-where-it-has-gone-wrong — 3598 words, annual slot range 800–1143
2010-22 2010/05/gaza-and-the-peace-process — 131 words, annual slot range 800–1143
2010-23 2010/07/caucasian-standoff — 1978 words, annual slot range 800–1143
2011-01 2011/11/helsinki-2 — 1688 words, annual slot range 800–1366
2011-02 2011/07/the-most-notable-revolutionaries-of-2011 — 1597 words, annual slot range 800–1366
2011-03 2011/05/military-not-diplomatic-action-needed-to-end-war-in-afghanistan — Archive content type: pressRelease
2011-04 2011/05/did-obama-lay-out-a-cohesive-middle-east-policy — 182 words, annual slot range 800–1366
2011-05 2011/03/islamic-rule-in-yemen — 124 words, annual slot range 800–1366
2011-06 2011/09/how-to-climb-out — 641 words, annual slot range 800–1366
2011-07 2011/02/unrest-in-iran — Transcript or Q&A speaker turns
2011-08 2011/05/no-strategy-please-were-german-the-eight-elements-that-shaped-german-strategic-culture — 204 words, annual slot range 800–1366
2011-09 2011/03/africa-must-improve-investment-climate-to-sustain-its-economic-growth — Archive content type: pressRelease
2011-11 2011/07/lets-global-rise — Archive content type: questionAnswer
2011-12 2011/09/small-risk-of-space-terrorism — 266 words, annual slot range 800–963
2011-13 2011/04/eu-expansion-dead-in-the-water — 779 words, annual slot range 800–963
2011-14 2011/11/the-fireworks-are-still-missing — 268 words, annual slot range 800–963
2011-15 2011/04/one-month-after-tsunami-what-are-japans-biggest-needs — 2053 words, annual slot range 800–963
2011-16 2011/03/nuclear-plant-fears-in-japan — 123 words, annual slot range 800–963
2011-17 2011/06/fresh-faces-for-united-russia — 498 words, annual slot range 800–963
2011-18 2011/02/a-process-of-change-egypt-and-beyond — 3132 words, annual slot range 800–963
2011-19 2011/02/the-struggle-to-define-the-egyptian-revolution — 1540 words, annual slot range 800–963
2012-01 2012/08/the-2012-olympic-games-point-to-the-dilemma-of-chinas-rise — 1721 words, annual slot range 800–1366
2012-02 2012/11/message-of-gaza-violence-hamas-cant-be-ignored — 593 words, annual slot range 800–1366
2012-03 2012/03/china-needs-a-growth-model-not-a-stimulus — Author cap
2012-04 2012/06/syria-and-us-russia-relations — Unrecognized article body element: noscript
2012-05 2012/08/syrias-increasingly-brutal-civil-war — 160 words, annual slot range 800–1366
2012-06 2012/03/in-the-middle-kingdoms-shadow — 638 words, annual slot range 800–1366
2012-07 2012/04/deep-impactfukushima-and-the-future-of-nuclear-power — 322 words, annual slot range 800–1366
2012-08 2012/05/what-will-putin-do-in-foreign-policy — 3005 words, annual slot range 800–1366
2012-09 2012/05/insiders-account-of-irans-nuclear-negotiations — Archive content type: questionAnswer
2012-10 2012/08/capture-the-flag — 1608 words, annual slot range 800–1366
2012-11 2012/11/remembrance-day-lecture — Archive content type: other
2012-12 2012/07/pakistans-sticky-wicket-the-india-saudi-link — 1593 words, annual slot range 800–1366
2013-02 2013/08/syria-is-no-serbia — 383 words, annual slot range 800–1173
2013-03 2013/07/100-days-after-how-to-engage-north-korea — 422 words, annual slot range 800–1173
2013-04 2013/08/not-sure-how-to-feel-about-syria — 2148 words, annual slot range 800–1173
2013-05 2013/10/race-riots-a-wake-up-call-for-russia — 278 words, annual slot range 800–1173
2014-01 2014/12/how-usaids-growing-relevance-could-destroy-it — 733 words, annual slot range 800–1366
2014-02 2014/09/can-isis-be-destroyed — Contains table, list, block quotation, or embedded document
2014-03 2014/06/all-ukrainian-politics-are-local — 692 words, annual slot range 800–1366
2014-05 2014/03/scotland-and-crimea-debating-the-costs-and-benefits-of-secession — 567 words, annual slot range 800–960
2015-01 2015/02/the-muslim-brotherhoods-role-in-syria — Archive content type: other
2015-02 2015/05/national-security-and-the-schoolhouse — 147 words, annual slot range 800–1366
2015-03 2015/03/down-to-the-wire-with-iran — Archive content type: questionAnswer
2015-04 2015/03/riyadh-is-setting-itself-up-as-regions-policeman — 393 words, annual slot range 800–1366
2015-05 2015/03/a-look-ahead-to-emerging-international-financial-institutions — 2305 words, annual slot range 800–1366
2015-06 2015/04/recalibrating-the-rebalance-a-view-from-south-korea — 4682 words, annual slot range 800–1366
2015-08 2015/07/political-union-now — 998 words, annual slot range 800–874
2015-09 2015/10/muslims-in-europe-georgia — Archive content type: other
2015-10 2015/07/no-one-has-an-interest-in-destroying-the-syrian-state — 2059 words, annual slot range 800–874
2015-11 2015/10/turkeys-uncertain-policy-on-syria — Contains table, list, block quotation, or embedded document
2015-12 2015/10/the-deal-with-erdogan-turkish-president-in-brussels — 129 words, annual slot range 800–874
2015-13 2015/09/europe-scrambles-to-benefit-from-chinas-21st-century-silk-road — 1992 words, annual slot range 800–874
2015-14 2015/01/the-art-of-the-deal — 978 words, annual slot range 800–874
2015-15 2015/06/redrawing-the-lines-in-syrias-shatterbelt — 1312 words, annual slot range 800–874
2015-16 2015/01/middle-east-detour-on-chinas-new-silk-road — 1018 words, annual slot range 800–874
2015-17 2015/05/aigun-russia-and-chinas-century-of-humiliation — 1689 words, annual slot range 800–874
2015-18 2015/07/the-aim-of-iaea-verification-in-iran — Archive content type: other
2015-19 2015/04/closing-the-book-on-russian-liberals — 633 words, annual slot range 800–874
2015-20 2015/10/the-debate-on-non-western-democracy — 727 words, annual slot range 800–874
2016-01 2016/04/some-in-bjp-may-stifle-modis-reform-agenda — Archive content type: other
2016-03 2016/04/a-five-year-outlook-for-russian-foreign-policy-demands-drivers-and-influences — Archive content type: other
2016-04 2016/03/the-death-of-our-treaties — 3716 words, annual slot range 800–1326
2016-05 2016/02/the-problem-with-natos-nukes — 1668 words, annual slot range 800–1326
2016-06 2016/11/trump-era-of-us-south-asia-ties-has-good-and-bad-news-for-russia — 669 words, annual slot range 800–1326
2016-07 2016/09/against-everything-russias-new-majority — 748 words, annual slot range 800–1326
2017-02 2017/06/can-china-really-rein-in-credit — Author cap
2017-03 2017/10/russia-has-grand-designs-for-the-international-order — 612 words, annual slot range 800–1154
2017-04 2017/08/what-donald-trump-doesnt-get-about-diplomacy — 1233 words, annual slot range 800–1154
2017-05 2017/03/the-challenge-of-violent-extremism-in-north-africa-the-case-of-libya — Archive content type: testimony
2017-06 2017/03/modis-victory-and-the-bjps-future — 1599 words, annual slot range 800–1154
2019-02 2019/02/who-do-you-trust — Contains table, list, block quotation, or embedded document
2019-03 2019/06/as-putins-authority-dwindles-protests-in-russia-are-newly-effective — 1186 words, annual slot range 800–1112
2019-04 2019/10/bolstering-the-alliance-amid-chinas-military-resurgence — Archive content type: other
2019-05 2019/02/reassessing-the-power-of-regional-security-providers-the-case-of-algeria-and-morocco — Archive content type: other
2019-06 2019/01/why-is-nuclear-entanglement-so-dangerous — Archive content type: questionAnswer
2019-07 2019/03/china-the-reluctant-wto-reformer — 231 words, annual slot range 800–1112
2019-08 2019/05/reshaping-european-democracy-a-year-in-review — Archive content type: other
2019-09 2019/10/might-before-rights-russia-shakes-up-its-human-rights-council — 1200 words, annual slot range 800–1112
2019-10 2019/10/trump-and-pompeo-have-enabled-a-saudi-cover-up-of-the-khashoggi-killing — 101 words, annual slot range 800–1112
2019-11 2019/07/digital-india-an-email-experiment-with-indian-legislators — 123 words, annual slot range 800–1112
2019-12 2019/10/regional-conflicts — Archive content type: other
2019-13 2019/09/israels-do-over-election-deadlocked-again — Archive content type: questionAnswer
2019-14 2019/11/a-russian-view-on-the-fall-of-the-berlin-wall-30-years-on — 771 words, annual slot range 800–1112
2019-15 2019/07/saving-lives-in-libyas-nightmarish-war — 1187 words, annual slot range 800–1112
2019-16 2019/02/where-do-china-eu-relations-stand — Archive content type: other
2019-17 2019/09/transdniestria-today — Archive content type: other
2019-18 2019/12/amid-rumors-of-aliyevs-succession-a-new-generation-comes-of-age-in-azerbaijan — 200 words, annual slot range 800–1112
Earlier layout scout fetches beyond the final stop ranks, excluded by rank: 2010-25, 2010-26, 2011-21, 2011-22, 2011-23, 2011-24, 2011-25, 2011-26, 2012-15, 2012-16, 2012-17, 2012-18, 2012-19, 2012-20, 2012-21, 2012-22, 2012-23, 2012-24, 2012-25, 2012-26, 2012-27, 2012-28, 2012-29, 2012-30, 2012-31, 2012-32, 2012-33, 2012-34, 2012-35, 2012-36, 2012-37, 2012-38, 2012-39, 2012-40, 2012-41, 2012-42, 2012-43, 2012-44, 2012-45, 2013-07, 2013-08, 2013-09, 2013-10, 2013-11, 2013-12, 2013-13, 2013-14, 2013-15, 2013-16, 2013-17
