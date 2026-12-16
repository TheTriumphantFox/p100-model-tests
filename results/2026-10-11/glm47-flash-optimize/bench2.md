== -sm layer -ctk q8_0 -ctv q8_0 -d 0,16384 -p 2048 -n 128 -ub 512 -r 2
| model                          |       size |     params | backend    | ngl | type_k | type_v |  fa |            test |                  t/s |
| ------------------------------ | ---------: | ---------: | ---------- | --: | -----: | -----: | --: | --------------: | -------------------: |
| deepseek2 30B.A3B Q6_K         |  23.11 GiB |    29.94 B | CUDA       | 999 |   q8_0 |   q8_0 |   1 |          pp2048 |        350.80 ± 1.12 |
| deepseek2 30B.A3B Q6_K         |  23.11 GiB |    29.94 B | CUDA       | 999 |   q8_0 |   q8_0 |   1 |           tg128 |         40.53 ± 0.00 |
| deepseek2 30B.A3B Q6_K         |  23.11 GiB |    29.94 B | CUDA       | 999 |   q8_0 |   q8_0 |   1 | pp2048 @ d16384 |        105.15 ± 0.07 |
| deepseek2 30B.A3B Q6_K         |  23.11 GiB |    29.94 B | CUDA       | 999 |   q8_0 |   q8_0 |   1 |  tg128 @ d16384 |         26.41 ± 0.04 |
== -sm row -ctk f16 -ctv f16 -d 0,16384 -p 2048 -n 128 -ub 512 -r 2
llama_bench: error: failed to load model '/home/hm/models/glm-4.7-flash_q6_k.gguf'
| model                          |       size |     params | backend    | ngl |     sm |  fa |            test |                  t/s |
| ------------------------------ | ---------: | ---------: | ---------- | --: | -----: | --: | --------------: | -------------------: |
== -sm layer -ctk f16 -ctv f16 -d 16384 -p 2048 -n 0 -ub 256,1024,2048 -b 2048 -r 1
| model                          |       size |     params | backend    | ngl | n_ubatch |  fa |            test |                  t/s |
| ------------------------------ | ---------: | ---------: | ---------- | --: | -------: | --: | --------------: | -------------------: |
| deepseek2 30B.A3B Q6_K         |  23.11 GiB |    29.94 B | CUDA       | 999 |      256 |   1 | pp2048 @ d16384 |         94.35 ± 0.00 |
| deepseek2 30B.A3B Q6_K         |  23.11 GiB |    29.94 B | CUDA       | 999 |     1024 |   1 | pp2048 @ d16384 |        116.02 ± 0.00 |
| deepseek2 30B.A3B Q6_K         |  23.11 GiB |    29.94 B | CUDA       | 999 |     2048 |   1 | pp2048 @ d16384 |        120.11 ± 0.00 |
BENCH2_DONE
