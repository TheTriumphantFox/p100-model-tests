| model                          |       size |     params | backend    | ngl | type_k |     sm |  fa |            test |                  t/s |
| ------------------------------ | ---------: | ---------: | ---------- | --: | -----: | -----: | --: | --------------: | -------------------: |
| deepseek2 30B.A3B Q6_K         |  23.11 GiB |    29.94 B | CUDA       | 999 |    f16 |  layer |   1 |          pp2048 |        350.99 ± 1.20 |
| deepseek2 30B.A3B Q6_K         |  23.11 GiB |    29.94 B | CUDA       | 999 |    f16 |  layer |   1 |           tg128 |         41.47 ± 0.01 |
| deepseek2 30B.A3B Q6_K         |  23.11 GiB |    29.94 B | CUDA       | 999 |    f16 |  layer |   1 | pp2048 @ d16384 |        105.15 ± 0.02 |
| deepseek2 30B.A3B Q6_K         |  23.11 GiB |    29.94 B | CUDA       | 999 |    f16 |  layer |   1 |  tg128 @ d16384 |         28.70 ± 0.00 |
