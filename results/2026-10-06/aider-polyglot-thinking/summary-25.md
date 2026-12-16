Common prefix: **25 exercises** (cpp 3, go 4, java 5, javascript 6, python 4, rust 3)

| Model | pass@1 | pass@2 | malformed replies | exceptions | output tok/exercise | wall s/exercise | scored total |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3.8-q6 THINK | 8/25 (32%) | **20/25 (80%)** | 0 | 0 | 4826 | 186 | 25 |
| flash-next THINK | 4/25 (16%) | **13/25 (52%)** | 0 | 0 | 5078 | 505 | 25 |
| flash-next off | 7/25 (28%) | **11/25 (44%)** | 0 | 0 | 2009 | 287 | 50 |
| 3.8-q8 off | 5/25 (20%) | **10/25 (40%)** | 0 | 0 | 2216 | 442 | 50 |
| 3.6-27b-abl off | 6/25 (24%) | **16/25 (64%)** | 0 | 0 | 1759 | 278 | 50 |
| 3.6-35b-a3b off | 4/25 (16%) | **13/25 (52%)** | 1 | 0 | 2660 | 88 | 50 |

**pass@2 by language** (passed/attempted on the common prefix)

| Model | cpp | go | java | javascript | python | rust |
|---|---:|---:|---:|---:|---:|---:|
| 3.8-q6 THINK | 3/3 | 3/4 | 4/5 | 4/6 | 4/4 | 2/3 |
| flash-next THINK | 3/3 | 2/4 | 2/5 | 3/6 | 3/4 | 0/3 |
| flash-next off | 2/3 | 1/4 | 1/5 | 3/6 | 3/4 | 1/3 |
| 3.8-q8 off | 2/3 | 1/4 | 1/5 | 3/6 | 2/4 | 1/3 |
| 3.6-27b-abl off | 2/3 | 2/4 | 2/5 | 4/6 | 3/4 | 3/3 |
| 3.6-35b-a3b off | 3/3 | 2/4 | 1/5 | 4/6 | 2/4 | 1/3 |

**Paired comparison (exact McNemar, pass@2)**: row passed & column failed / reverse, p

| | 3.8-q6 THINK | flash-next THINK | flash-next off | 3.8-q8 off | 3.6-27b-abl off | 3.6-35b-a3b off |
|---|---|---|---|---|---|---|
| 3.8-q6 THINK | — | 7/0 p=0.02 | 9/0 p=0.00 | 10/0 p=0.00 | 6/2 p=0.29 | 9/2 p=0.07 |
| flash-next THINK | 0/7 p=0.02 | — | 3/1 p=0.62 | 4/1 p=0.38 | 2/5 p=0.45 | 4/4 p=1.00 |
| flash-next off | 0/9 p=0.00 | 1/3 p=0.62 | — | 3/2 p=1.00 | 0/5 p=0.06 | 2/4 p=0.69 |
| 3.8-q8 off | 0/10 p=0.00 | 1/4 p=0.38 | 2/3 p=1.00 | — | 1/7 p=0.07 | 2/5 p=0.45 |
| 3.6-27b-abl off | 2/6 p=0.29 | 5/2 p=0.45 | 5/0 p=0.06 | 7/1 p=0.07 | — | 5/2 p=0.45 |
| 3.6-35b-a3b off | 2/9 p=0.07 | 4/4 p=1.00 | 4/2 p=0.69 | 5/2 p=0.45 | 2/5 p=0.45 | — |

Passed by every model: 6. Passed by none: 2.
