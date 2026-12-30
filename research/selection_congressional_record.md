# congressional_record

## Selection rule

Use the GovInfo CREC yearly sitemaps and each day's published MODS table of contents. Anchors in chronological order: 1995-02-15, 1998-03-15, 2001-04-15, 2004-05-15, 2007-06-15, 2010-07-15, 2013-09-15, 2016-11-15, 2019-11-15. The original 2016-10-15 anchor yielded two pro forma issues with zero named floor candidates, so use 2016-11-15 for that stratum. For each anchor use the first two issue dates on or after it, sorted by ISO date. Use the issued floor HTML (numeric PgH or PgS) for MODS entries classified as ALLOTHER or CASTATEMENT with a named individual. Exclude titles marked as tributes, honors, remembrances, recognitions, congratulations, birthdays, anniversaries, appointments, adjournments, corrections, reservations, unanimous-consent matters, orders of business, morning business, schedules or recesses. Within each year and chamber, rank one named individual and two printed pages first, one named individual and three pages second, one named individual and four or five pages third, and multiple named individuals and two to sixteen pages fourth. Break ties by issue date and MODS entry order. Within a granule inspect named turns in print order. Screen for a clear speaker match to the MODS, a printed issue date, an English continuous speech of 800 to 1,500 words, and the required content exclusions. Screen through the first two mechanically qualifying granules at or below 1,250 words per year and chamber or stop when the ranked list is exhausted. Keep 1,251 to 1,500-word qualifying turns encountered as reserves. Use the listed qualitative exclusions for ceremonial or dependent speeches and ambiguous transcript formatting. First take the first qualifying turn at or below 1,250 words from each year and chamber in chronological year order, House before Senate. For additional coverage of the upper end of the length range, make two chronological passes taking one extra in the 1,200–1,500-word band per year per pass, alternating the preferred chamber by year starting with the House and reversing that pattern for the second pass. Repeat those two passes with the 800–1,250-word band and then, if needed, perform the full sequence with the 800–1,500-word band. Use at most one turn per granule, two per member and four per volume, reserve at least 800 words for each remaining slot, and stop at 24 documents or before crossing the 26,000-word cap. A nonempty body_slice is the one-based index among named turns in the granule.

## Totals

24 documents and 24,112 words. Length range 800–1,450 words, mean 1,004.7. Year range 1995–2019 across 9 sampled years. 11 House, 13 Senate. 24 named members. Both driver runs passed all 24 rows. All 24 texts had their first and last 200 characters checked, and five were read in full.

## Note for analysts

The 24 texts cluster in 19 sitting-date/chamber groups, with shared topics, floor address formulas and Congressional Record editorial conventions. A member's credited floor remarks can reflect prepared or staff-assisted drafting and the Record's edits. Models of detector error should account for sitting or topic clusters. Editorial introductions, pagination and separately typeset inserts were omitted. The retained prose is English. A marker-based count of paired Record-style and curly quotation marks found 293 visibly quoted words (1.22%). The largest marked quote share was 16.1% in David E. Bonior's speech. Unmarked quotations, paraphrases and short translated phrases fall outside that count. The highest pairwise five-word Jaccard overlap was 0.44%. The fixed issue and granule filters define the sampling frame and limit generalization to other congressional sessions or formal prose genres.

## Rejected / failed

Congress.gov returned HTTP 403 for its 2019-01-04 Senate section and was dropped. Initial GovInfo guesses for 2019-01-03 PgH1 and PgS1, the daily HTML rendition and metadata, and 2019-01-04 PgH1, issue HTML and alternate MODS rendition returned Page Not Found redirects. Discovery then used granule links published in the daily MODS listings.
cr-1995-02-16-pt1-PgS2774:1 — Anniversary commemoration and military tribute, outside the regular debate scope.
cr-1995-02-16-pt1-PgH1903:1 — Indented spoken dialogue follows an explicit lead-in and crosses a page boundary. The indentation rule would remove part of the spoken argument.
cr-1998-03-16-pt1-PgS1968-4:1 — Tribute to a retiring senator, with quoted verse.
cr-2001-04-24-pt1-PgH1532-2:1 — A second same-sitting speech at the Armenian Genocide commemoration, dependent on the earlier speech at that event.
cr-2007-06-18-pt1-PgH6586:7 — Memorial speech praising an individual, delivered in debate on an honorary resolution.
cr-2010-07-15-pt1-PgH5658-7:1 — Individual military memorial tribute, outside the regular debate scope.
cr-2010-07-19-pt1-PgS5977-8:1 — Long indented passages are introduced as spoken quotations. Stripping them would omit part of the spoken turn.
cr-2019-11-18-pt1-PgH8914:31 — The member resumes the same closing remarks under a repeated speaker label after an inserted letter. The indexed turn would omit his closing.
cr-2007-06-15-pt1-PgS7798-6:3 — The member reads indented passages from the National Academy in the spoken turn. Removing them would omit spoken material.
cr-2013-09-17-pt1-PgH5576-4:3 — The member reads an indented Roosevelt quotation. Removing it would omit spoken material.
cr-2016-11-15-pt1-PgS6326-2:1 — The member reads indented Obama and Reagan quotations. Removing them would omit spoken material.
cr-2013-09-17-pt1-PgH5576-4:15 — The member reads an indented Roosevelt quotation. Removing it would omit spoken material.
114 screened granules had no verified eligible turn or could not be fetched. These entries give the observed turn lengths or fetch/metadata failure.
1995-02-15-pt1-PgH1763-8 — no eligible turn (Mr. JOHNSTON of Florida (160))
1995-02-15-pt1-PgH1764-7 — no eligible turn (Mr. CHABOT (161))
1995-02-15-pt1-PgH1765-6 — no eligible turn (Mr. KNOLLENBERG (201))
1995-02-16-pt1-PgH1891-2 — no eligible turn (22)
1995-02-16-pt1-PgH1892-6 — no eligible turn (121)
1995-02-16-pt1-PgH1894-3 — no eligible turn (Mr. KIM (791))
1995-02-16-pt1-PgH1895-2 — no eligible turn (Mr. SALMON (691))
1995-02-15-pt1-PgS2677-4 — no eligible turn (Mr. HATFIELD (199), 37)
1995-02-15-pt1-PgS2756-2 — no eligible turn (Mr. DASCHLE (614))
1995-02-15-pt1-PgS2768-2 — no eligible turn (none)
1998-03-17-pt1-PgH1170-2 — no eligible turn (Mr. BLUMENAUER (753))
1998-03-17-pt1-PgH1171-2 — no eligible turn (Mr. WEYGAND (303))
1998-03-17-pt1-PgH1172-2 — no eligible turn (120, 25, Mr. HAYWORTH (227), Mr. HAYWORTH (257))
1998-03-17-pt1-PgH1173-10 — no eligible turn (Mr. HOYER (156))
1998-03-17-pt1-PgH1174-7 — no eligible turn (Mr. ALLEN (193))
1998-03-17-pt1-PgH1175-6 — no eligible turn (Mr. KNOLLENBERG (169))
1998-03-17-pt1-PgH1218 — no eligible turn (Ms. JACKSON-LEE of Texas (494), Ms. JACKSON-LEE of Texas (713))
1998-03-17-pt1-PgH1176-2 — no eligible turn (42, Mr. BALLENGER (651), 75, 22, Mr. GOODLING (469), 17, Mr. KLINK (568), 18, 18)
1998-03-17-pt1-PgH1177 — no eligible turn (26, Mr. BALLENGER (717), Mr. OWENS (174), Mr. ROEMER (240), Mr. UNDERWOOD (402), 10, 10)
1998-03-16-pt1-PgS1997-4 — no eligible turn (none)
1998-03-17-pt1-PgS2136 — no eligible turn (Mr. KEMPTHORNE (536))
1998-03-17-pt1-PgS2138-2 — no eligible turn (Mr. CONRAD (547))
1998-03-17-pt1-PgS2141-3 — no eligible turn (none)
1998-03-17-pt1-PgS2142 — no eligible turn (none)
1998-03-17-pt1-PgS2143-4 — no eligible turn (none)
1998-03-17-pt1-PgS2145-2 — no eligible turn (Mr. HARKIN (1209), Mr. HARKIN (724)). Mr. HARKIN had a procedural or inserted-text pattern
1998-03-17-pt1-PgS2084-2 — no eligible turn (Mr. CLELAND (3191), 15, 61, 4)
1998-03-17-pt1-PgS2086 — no eligible turn (Mr. KERRY (1999), 13, Mr. KERRY (322), Mr. COVERDELL (605), Mr. FRIST (1678), Mr. COVERDELL (1787), Mr. TORRICELLI (1704), 113, Ms. COLLINS (263), 92, 48, 3, 97, 121, 42, 9, 60, 70, 60, 96, Mr. THOMAS (679), Mr. COVERDELL (598))
1998-03-17-pt1-PgS2096-4 — no eligible turn (Mrs. HUTCHISON (785), Mr. FAIRCLOTH (408), 15, 15)
1998-03-17-pt1-PgS2097 — no eligible turn (Ms. MOSELEY-BRAUN (3896), 27)
1998-03-17-pt1-PgS2099 — no eligible turn (Mr. ROBERTS (787), 9, 29)
2001-04-24-pt1-PgH1501-5 — no eligible turn (Mr. GUTKNECHT (205))
2001-04-24-pt1-PgH1515 — no eligible turn (23)
2001-04-24-pt1-PgH1524 — no eligible turn (Mr. DAVIS of Illinois (427))
2001-04-24-pt1-PgH1525-3 — no eligible turn (Mr. SWEENEY (760))
2001-04-24-pt1-PgH1530-2 — no eligible turn (Ms. WOOLSEY (393))
2001-04-24-pt1-PgH1531-5 — no eligible turn (Mr. SOUDER (779))
2004-05-17-pt1-PgH3019-4 — no eligible turn (Mr. ROHRABACHER (696))
2004-05-17-pt1-PgH3020-2 — no eligible turn (Mr. McDERMOTT (586))
2004-05-17-pt1-PgS5529-3 — no eligible turn (Mr. REED (563))
2004-05-17-pt1-PgS5530 — no eligible turn (Mr. DURBIN (557))
2004-05-17-pt1-PgS5553-6 — no eligible turn (none)
2004-05-18-pt1-PgS5559-6 — no eligible turn (Mr. FRIST (765))
2004-05-18-pt1-PgS5563 — no eligible turn (Mr. DURBIN (1665))
2004-05-18-pt1-PgS5601-2 — no eligible turn (Mr. SMITH (164))
2004-05-18-pt1-PgS5603-3 — no eligible turn (none)
2004-05-18-pt1-PgS5604-3 — no eligible turn (none)
2004-05-18-pt1-PgS5726-2 — no eligible turn (28, 36)
2004-05-18-pt1-PgS5596 — no eligible turn (Mr. ALLARD (2220))
2007-06-18-pt1-PgH6632-3 — no eligible turn (Ms. WOOLSEY (549))
2007-06-18-pt1-PgH6633-3 — no eligible turn (Mr. GINGREY (593))
2007-06-18-pt1-PgH6634-3 — no eligible turn (Ms. KAPTUR (722))
2007-06-15-pt1-PgH6480-3 — no eligible turn (21, 12, 44, 96)
2007-06-15-pt1-PgH6518-5 — no eligible turn (Mr. WELCH of Vermont (782), 72)
2007-06-15-pt1-PgS7790 — no eligible turn (Mr. BIDEN (506))
2010-07-15-pt1-PgH5619-8 — no eligible turn (Mrs. DAHLKEMPER (155))
2010-07-15-pt1-PgH5620-7 — no eligible turn (Mr. NEUGEBAUER (181))
2010-07-15-pt1-PgH5659-4 — no eligible turn (Mr. JONES (680))
2010-07-15-pt1-PgH5660-4 — no eligible turn (Mr. POLIS (549))
2010-07-19-pt1-PgH5679-10 — no eligible turn (Mr. WILSON of South Carolina (205))
2010-07-19-pt1-PgH5691-4 — no eligible turn (15)
2010-07-19-pt1-PgH5693-9 — no eligible turn (Mr. McDERMOTT (170))
2010-07-19-pt1-PgH5695-5 — no eligible turn (Mr. POE of Texas (701))
2010-07-15-pt1-PgH5668 — no eligible turn (Mr. GOHMERT (6321))
2010-07-15-pt1-PgS5953-2 — no eligible turn (Mr. BARRASSO (455))
2010-07-15-pt1-PgS5954-2 — no eligible turn (Ms. SNOWE (667))
2010-07-15-pt1-PgS5959-4 — no eligible turn (none)
2013-09-17-pt1-PgH5555-10 — no eligible turn (143)
2013-09-17-pt1-PgH5572-6 — no eligible turn (19)
2013-09-17-pt1-PgH5574-2 — no eligible turn (35)
2013-09-17-pt1-PgH5575-6 — no eligible turn (Ms. JACKSON LEE (206))
2013-09-17-pt1-PgH5562 — no eligible turn (59, 31, Mr. ROYCE (754), Mr. MEEKS (202), 32, Ms. ROS-LEHTINEN (278), 8, 81, 9, 24, Mr. CHABOT (343), 9, 37, Mr. COLLINS of Georgia (272), Mr. MEEKS (197), Mr. ROYCE (188), 145, 16)
2013-09-17-pt1-PgH5564 — no eligible turn (40, 37, Mr. ROYCE (388), Mr. MEEKS (481), 47, Mr. WOLF (658), 24, Ms. ESHOO (383), 10, Ms. ESHOO (250), 9, Mr. MEEKS (214), 94, Ms. SCHAKOWSKY (341), Mr. VAN HOLLEN (289), 16)
2013-09-17-pt1-PgH5567 — no eligible turn (31, 31, Mr. MEEKS (356), Mr. MEEKS (282), 39, Ms. ROS-LEHTINEN (306), Mr. MEEKS (241), Ms. ROS-LEHTINEN (186), 16)
2013-09-17-pt1-PgH5569 — no eligible turn (27, 25, Mr. GUTHRIE (451), Ms. WILSON of Florida (744), 39, Mr. KLINE (287), Mr. GUTHRIE (165), 16)
2013-09-17-pt1-PgS6477-9 — no eligible turn (Mr. REID (433))
2013-09-17-pt1-PgS6478 — no eligible turn (Mr. REID (1915))
2013-09-17-pt1-PgS6479-6 — no eligible turn (Mr. DURBIN (604))
2013-09-17-pt1-PgS6483 — no eligible turn (Mr. THUNE (156), Mr. THUNE (1527))
2013-09-17-pt1-PgS6509-3 — no eligible turn (Mr. LEAHY (428))
2013-09-17-pt1-PgS6510-3 — no eligible turn (Mr. HATCH (612))
2013-09-17-pt1-PgS6480 — no eligible turn (Mr. DURBIN (2524))
2013-09-17-pt1-PgS6511-2 — no eligible turn (Mr. GRASSLEY (2418))
2013-09-16-pt1-PgS6473-8 — no eligible turn (Mr. McCONNELL (220), 94)
2013-09-17-pt1-PgS6482-2 — no eligible turn (Mr. LEVIN (1578), 13)
2016-11-15-pt1-PgH6183-8 — no eligible turn (Mr. EMMER of Minnesota (167))
2016-11-15-pt1-PgH6184-6 — no eligible turn (Mr. LaHOOD (188))
2016-11-16-pt1-PgH6243-3 — no eligible turn (Mr. JONES (655))
2016-11-16-pt1-PgH6245-8 — no eligible turn (Mr. MURPHY of Pennsylvania (233))
2016-11-16-pt1-PgH6246-5 — no eligible turn (147)
2016-11-16-pt1-PgH6247-6 — no eligible turn (Mr. WESTERMAN (196))
2016-11-16-pt1-PgH6254-4 — no eligible turn (16)
2016-11-16-pt1-PgH6267 — no eligible turn (Mr. GALLEGO (421), 55, Mr. GALLEGO (618), Mr. GALLEGO (162))
2016-11-16-pt1-PgH6265-3 — no eligible turn (Mr. GRAYSON (3072))
2016-11-15-pt1-PgH6217 — no eligible turn (Ms. JACKSON LEE (4714))
2016-11-15-pt1-PgH6185-2 — no eligible turn (38, 25, Mr. ROYCE (563), Mr. ENGEL (540), 33, Mr. SMITH of New Jersey (644), 28, Ms. BASS (419), 9, Mr. ENGEL (252), Mr. ROYCE (412), Ms. JACKSON LEE (331), 16)
2016-11-15-pt1-PgH6189 — no eligible turn (41, 29, Mr. ROYCE (549), Mr. ENGEL (395), 19, Mrs. NOEM (379), 23, Ms. SCHAKOWSKY (431), 9, Mr. ENGEL (182), Mr. ROYCE (229))
2016-11-15-pt1-PgS6317-6 — no eligible turn (22)
2019-11-15-pt1-PgH8884-6 — no eligible turn (Mr. JOHNSON of South Dakota (157))
2019-11-15-pt1-PgH8905-5 — no eligible turn (130)
2019-11-15-pt1-PgH8906-6 — no eligible turn (Ms. SCHRIER (236))
2019-11-18-pt1-PgH8911-5 — no eligible turn (Mr. COSTA (604))
2019-11-18-pt1-PgH8939-3 — no eligible turn (15)
2019-11-18-pt1-PgH8942-7 — no eligible turn (Mr. BALDERSON (172))
2019-11-18-pt1-PgH8943-6 — no eligible turn (Mr. LaMALFA (191))
2019-11-18-pt1-PgH8926 — no eligible turn (55, 31, Mr. GREEN of Texas (222), Mrs. WAGNER (223), 26, Mr. HECK (590), 19, 147, 11, 31, 139)
2019-11-18-pt1-PgH8927 — no eligible turn (37, 31, Mr. GREEN of Texas (323), Mrs. WAGNER (327), 25, Mr. MEEKS (508), 9, 28, Mrs. CAROLYN B. MALONEY of New York (357), 28, 28, 16)
2019-11-18-pt1-PgH8929 — no eligible turn (46, 31, Mr. GREEN of Texas (260), Mrs. WAGNER (406), 18, Mr. McADAMS (484), 12, Mr. McADAMS (230), 12, Mr. McADAMS (151), 12, 33, 29, Mr. HUIZENGA (540), 9, 30, 32, Mrs. CAROLYN B. MALONEY of New York (255), 7, 17, 52, 16)
2019-11-18-pt1-PgH8932 — no eligible turn (29, 31, Ms. WATERS (363), Mr. McHENRY (685), 62, Mrs. CAROLYN B. MALONEY of New York (261), 56, 9, 24, Mr. MEEKS (447), 19, Mr. ZELDIN (329), Ms. WATERS (169), Mr. CLAY (256), Mr. McHENRY (596), Ms. WATERS (256), 16)
2019-11-18-pt1-PgH8937 — no eligible turn (35, 31, 140, Mrs. WAGNER (281), 22, Ms. DEAN (409), 17, Mr. TURNER (461), 10, 85)
2019-11-18-pt1-PgS6619-4 — no eligible turn (none)
2019-11-18-pt1-PgS6620-2 — no eligible turn (Mr. VAN HOLLEN (251))
2019-11-18-pt1-PgS6628-2 — no eligible turn (20, 29)
2019-11-18-pt1-PgS6616-3 — no eligible turn (Mr. SCHUMER (1665), 15)
Screened reserves outside the final quota or one-turn-per-granule rule: cr-2001-04-23-pt1-PgS3783:1 (858), cr-2004-05-17-pt1-PgH3022-2:1 (1007), cr-2004-05-17-pt1-PgS5505-2:4 (1328), cr-2004-05-17-pt1-PgS5505-2:6 (1018), cr-2004-05-17-pt1-PgS5510:3 (1343), cr-2004-05-17-pt1-PgS5515:3 (1274), cr-2004-05-17-pt1-PgS5515:13 (1028), cr-2004-05-17-pt1-PgS5515:15 (1423), cr-2004-05-17-pt1-PgS5515:18 (1063), cr-2004-05-17-pt1-PgS5515:22 (825), cr-2004-05-17-pt1-PgS5515:44 (856), cr-2007-06-18-pt1-PgS7801-7:1 (1265), cr-2010-07-15-pt1-PgH5621-6:7 (1060), cr-2013-09-17-pt1-PgH5556-9:13 (852), cr-2013-09-17-pt1-PgS6487-5:1 (1321), cr-2016-11-15-pt1-PgH6192-3:3 (822), cr-2016-11-15-pt1-PgH6192-3:4 (818), cr-2019-11-18-pt1-PgH8949:29 (1326).
No retained row failed either driver run.
