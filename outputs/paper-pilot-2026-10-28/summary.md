# Exploratory paper pilot — 28/10/2026

Reused synthetic data; not an independent test set. Cosine uses untuned inherited thresholds. Timings are three-run observations, not a speed guarantee.

| Method | TP | FP | FN | F1 % | Auto links | Review | Unresolved | Similarity calls | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| EXACT_GUARDED | 126 | 0 | 240 | 51.22 | 126 | 0 | 261 | 0 | 7.18 |
| TOKEN_TITLE_ONLY | 336 | 0 | 30 | 95.73 | 336 | 27 | 24 | 23220 | 471.79 |
| TOKEN_GUARDED | 327 | 0 | 39 | 94.37 | 327 | 36 | 24 | 13410 | 489.67 |
| TFIDF_TITLE_ONLY | 15 | 0 | 351 | 7.87 | 15 | 351 | 21 | 23220 | 17.98 |
| HYBRID | 327 | 0 | 39 | 94.37 | 327 | 36 | 24 | 6030 | 188.44 |
| HYBRID_NO_CROSSWALK | 327 | 0 | 39 | 94.37 | 327 | 36 | 24 | 9630 | 362.67 |
| HYBRID_NO_BOOK_GUARDS | 327 | 0 | 39 | 94.37 | 327 | 36 | 24 | 8460 | 247.15 |
| HYBRID_NO_IDENTITY_REVIEW | 336 | 0 | 30 | 95.73 | 336 | 27 | 24 | 6030 | 331.78 |
| HYBRID_NO_MARGIN | 327 | 0 | 39 | 94.37 | 327 | 36 | 24 | 6030 | 290.86 |
