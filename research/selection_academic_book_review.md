# academic_book_review

## Selection rule

Sample the H-Net legacy advanced-search listings at https://www.h-net.org/reviews/review_search.php?revlist={id}&revdate={year}&submit=Advanced+Search. Use rendered result order. Inspect up to the first 14 unique review IDs per listing and record their original one-based result positions. Skip IDs repeated across entries for multiple books and entries with no book author or editor. A fetched review needs a named reviewer, a visible matching publication year, and an identifiable book in its bibliographic block. Require a complete English review body that passes the study exclusions and has 800–1,500 whitespace-delimited words. Use 1,325 as the tighter sampling ceiling for the 26,000-word budget. During selection, flag English provisionally by requiring at least 12% of ASCII alphabetic tokens to match the fixed function-word list (the, and, is, of, that, with, in, for, its, his, her, this, which). Confirm English prose, body boundaries and disallowed patterns by inspection. Take the first two eligible reviews per year, subject to the 26,000-word running cap and a maximum of two reviews per reviewer, reviewed-book author, or explicitly identified book series. Stop at 24. The first pass uses the following year/network pairs in order. 1997 H-German (18), 1999 H-AfrLitCine (60), 2001 H-AfrArts (58), 2003 H-Sci-Med-Tech (71), 2005 H-Education (116), 2007 H-Environment (7), 2009 H-German (18), 2011 H-AfrArts (58), 2013 H-Education (116), 2015 H-Sci-Med-Tech (71), 2017 H-Southern-Lit (416), 2019 H-Environment (7). Then fill unfilled years from the following ordered fallback pairs, skipping years already at quota. 2001 H-Diplo (15), 2003 H-Environment (7), 2005 H-Law (27), 2013 H-Urban (49), 2017 H-Sci-Med-Tech (71), 2017 H-Film (16), 2019 H-AfrArts (58), 2001 H-Law (27), 2003 H-Diplo (15), 2005 H-Environment (7), 2013 H-Sci-Med-Tech (71), 2015 H-Environment (7), 2019 H-Sci-Med-Tech (71), 2019 H-Diplo (15), 1999 H-Environment (7). Manifest titles are the reviewed book titles printed in the page bibliographic headers. The byline supplies the reviewer. Both rebuild runs used the supplied verbatim driver in a local Beautiful Soup virtual environment, with a process-local urllib shim sleeping 1.05 seconds before each GET.

## Totals

24 reviews by 24 reviewers. 25,938 total words. Minimum 815, maximum 1,322, mean 1,080.75. Review publication years 1997–2019, 12 distinct years, two reviews per year. The corpus spans history, literary studies, art history and visual culture, international relations, environmental studies, legal studies, urban studies, and science and technology studies. Both live driver passes verified 24 rows. Checked the opening and closing 200 characters of every regenerated text and inspected five complete texts.

## Note for analysts

The reviews have distinct named reviewers and distinct reviewed books, with no repeated series identified in the book headers. All reviews come from H-Net, so shared editorial practices, network assignments, and overlapping historical subject matter can induce dependence even across reviewers. The deterministic year and network quotas and length and budget screens condition this sample. The retained bodies exclude bylines, publication and commissioning credits, display titles, notes, and site boilerplate. H-Net retains hidden tracked-change remnants on one source page, outside the extracted body. One review covers a published exhibition catalog alongside its associated exhibition. No retained review was identified as a translation. Some review bodies discuss non-English books and retain brief foreign terms or quoted phrases. Paired straight or curly double quotation marks enclose 1,815 words (7.0% overall and up to 35.8% in a review). This proxy counts quoted titles and scare quotes and misses unmarked or single-quoted passages.

## Rejected / failed

Notre Dame Philosophical Reviews 2019 archive returned HTTP 403 and was dropped. The initial H-Net landing-page probe hit a redirect loop. Its curl preflight followed redirects automatically before paced collection began. The H-Net pilot IDs 3000, 6000, 9000, 12000, 15000, 18000, 21000, 24000, 27000, 30000, 33000, 36000, 39000, 42000, 45000, 48000, 51000, 54000 and layout example ID 1 were outside the fixed sample. ID 1 also displays a January 1970 placeholder inconsistent with a 2002 book and is in German. Other archive pages used for discovery did not supply sampled reviews. The following selection exclusions use H-Net review IDs, resolved as https://www.h-net.org/reviews/showrev.php?id={id}.
H-German 1997 #2 1556: 716 words
H-German 1997 #3 1548: 1426 words, above the 1,325-word sampling ceiling
H-German 1997 #4 1547: 798 words
H-AfrLitCine 1999 #1 3660: 2332 words
H-AfrLitCine 1999 #2 3662: 797 words
H-AfrLitCine 1999 #3 14894: listing provides no book author or editor
H-AfrLitCine 1999 #5 3600: 2078 words
H-AfrLitCine 1999 #6 14945: listing provides no book author or editor
H-AfrLitCine 1999 #7 3531: 2114 words
H-AfrLitCine 1999 #8 14959: listing provides no book author or editor
H-AfrArts 2001: listing contains no reviews
H-Sci-Med-Tech 2003: listing contains no reviews
H-Education 2005 #1 15466: listing provides no book author or editor
H-German 2009 #1 25889: 1462 words, above the 1,325-word sampling ceiling
H-German 2009 #2 25821: listing repeats review ID across multiple books
H-Education 2013 #1 37066: 1785 words
H-Sci-Med-Tech 2015 #2 44824: 1545 words
H-Sci-Med-Tech 2015 #3 44825: 1513 words
H-Southern-Lit 2017: listing contains no reviews
H-Diplo 2001 #2 5688: 1963 words
H-Diplo 2001 #3 5672: 1492 words, above the 1,325-word sampling ceiling
H-Diplo 2001 #4 5194: 1790 words
H-Diplo 2001 #5 5087: 3147 words
H-Diplo 2001 #6 5084: 2560 words
H-Environment 2003 #1 8577: 1578 words
H-Law 2005 #1 11002: 738 words
H-Law 2005 #2 11007: 1602 words
H-Law 2005 #3 11013: 2187 words
H-Law 2005 #4 10900: 2072 words
H-Law 2005 #5 10855: 666 words
H-Law 2005 #6 10856: 1640 words
H-Law 2005 #7 10794: 1476 words, above the 1,325-word sampling ceiling
H-Law 2005 #8 10795: 662 words
H-Law 2005 #9 10796: 2077 words
H-Law 2005 #11 10491: 1644 words
H-Law 2005 #12 10391: 3333 words
H-Urban 2013 #2 39276: 1857 words
H-Sci-Med-Tech 2017 #1 49927: 2014 words
H-Sci-Med-Tech 2017 #2 48443: 2068 words
H-Sci-Med-Tech 2017 #3 49976: 1627 words
H-Sci-Med-Tech 2017 #4 49932: 2074 words
H-AfrArts 2019: listing contains no reviews
H-Environment 2015 #1 44195: 753 words
H-Sci-Med-Tech 2019 #1 53250: total word cap
H-Sci-Med-Tech 2019 #2 53889: 3951 words
H-Sci-Med-Tech 2019 #3 53821: 2222 words
H-Sci-Med-Tech 2019 #4 53453: total word cap
H-Sci-Med-Tech 2019 #5 53254: total word cap
H-Sci-Med-Tech 2019 #6 53195: 2114 words
H-Sci-Med-Tech 2019 #7 53445: total word cap
H-Sci-Med-Tech 2019 #8 52918: 2477 words
H-Sci-Med-Tech 2019 #9 52804: 1432 words, above the 1,325-word sampling ceiling
H-Sci-Med-Tech 2019 #10 52833: 1826 words
H-Diplo 2019 #1 54609: total word cap
H-Diplo 2019 #2 54712: 2327 words
H-Diplo 2019 #3 54310: 1446 words, above the 1,325-word sampling ceiling
H-Diplo 2019 #4 54486: 1666 words
Both driver passes completed with zero failures.
