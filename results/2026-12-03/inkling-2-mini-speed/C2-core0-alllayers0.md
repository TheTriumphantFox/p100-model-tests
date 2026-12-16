# C2-core0-alllayers0  2026-12-03 12:56 PM
args: -ts 1/0 -ot blk\.([0-5]|1[89]|2[0-3])\.ffn_.*_exps=CUDA1 -fa 1
| model                          |       size |     params | backend    | ngl |  fa | ts           | ot                    |            test |                  t/s |
| ------------------------------ | ---------: | ---------: | ---------- | --: | --: | ------------ | --------------------- | --------------: | -------------------: |
| inkling2_loop ?B Q8_0          |  16.41 GiB |    26.07 B | CUDA       |  99 |   1 | 1.00         | blk\.([0-5]|1[89]|2[0-3])\.ffn_.*_exps=CUDA1 |           pp512 |        321.74 ± 0.14 |
| inkling2_loop ?B Q8_0          |  16.41 GiB |    26.07 B | CUDA       |  99 |   1 | 1.00         | blk\.([0-5]|1[89]|2[0-3])\.ffn_.*_exps=CUDA1 |           tg128 |         28.14 ± 0.13 |
| inkling2_loop ?B Q8_0          |  16.41 GiB |    26.07 B | CUDA       |  99 |   1 | 1.00         | blk\.([0-5]|1[89]|2[0-3])\.ffn_.*_exps=CUDA1 |  pp512 @ d32768 |        257.89 ± 1.28 |
| inkling2_loop ?B Q8_0          |  16.41 GiB |    26.07 B | CUDA       |  99 |   1 | 1.00         | blk\.([0-5]|1[89]|2[0-3])\.ffn_.*_exps=CUDA1 |  tg128 @ d32768 |         25.21 ± 0.05 |

build: 89a6a47 (1)
exit 0
