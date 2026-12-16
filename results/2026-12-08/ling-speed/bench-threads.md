| model                          |       size |     params | backend    | ngl | threads |  fa |         lm |       fitt |        fitc |            test |                  t/s |
| ------------------------------ | ---------: | ---------: | ---------- | --: | ------: | --: | ---------: | ---------: | ----------: | --------------: | -------------------: |
| bailingmoe3 124B.A5.1B IQ3_S mix - 3.66 bpw |  55.64 GiB |   124.41 B | CUDA       |  -1 |       3 |   1 |       none |       1024 |      131072 |           pp512 |        161.19 ± 0.45 |
| bailingmoe3 124B.A5.1B IQ3_S mix - 3.66 bpw |  55.64 GiB |   124.41 B | CUDA       |  -1 |       3 |   1 |       none |       1024 |      131072 |           tg128 |         21.41 ± 0.10 |
| bailingmoe3 124B.A5.1B IQ3_S mix - 3.66 bpw |  55.64 GiB |   124.41 B | CUDA       |  -1 |       4 |   1 |       none |       1024 |      131072 |           pp512 |        162.21 ± 3.50 |
| bailingmoe3 124B.A5.1B IQ3_S mix - 3.66 bpw |  55.64 GiB |   124.41 B | CUDA       |  -1 |       4 |   1 |       none |       1024 |      131072 |           tg128 |         22.46 ± 0.07 |
| bailingmoe3 124B.A5.1B IQ3_S mix - 3.66 bpw |  55.64 GiB |   124.41 B | CUDA       |  -1 |       5 |   1 |       none |       1024 |      131072 |           pp512 |        162.26 ± 0.04 |
| bailingmoe3 124B.A5.1B IQ3_S mix - 3.66 bpw |  55.64 GiB |   124.41 B | CUDA       |  -1 |       5 |   1 |       none |       1024 |      131072 |           tg128 |         23.04 ± 0.16 |
| bailingmoe3 124B.A5.1B IQ3_S mix - 3.66 bpw |  55.64 GiB |   124.41 B | CUDA       |  -1 |       6 |   1 |       none |       1024 |      131072 |           pp512 |        163.96 ± 2.03 |
| bailingmoe3 124B.A5.1B IQ3_S mix - 3.66 bpw |  55.64 GiB |   124.41 B | CUDA       |  -1 |       6 |   1 |       none |       1024 |      131072 |           tg128 |         23.70 ± 0.02 |
| bailingmoe3 124B.A5.1B IQ3_S mix - 3.66 bpw |  55.64 GiB |   124.41 B | CUDA       |  -1 |       8 |   1 |       none |       1024 |      131072 |           pp512 |        162.43 ± 3.04 |
| bailingmoe3 124B.A5.1B IQ3_S mix - 3.66 bpw |  55.64 GiB |   124.41 B | CUDA       |  -1 |       8 |   1 |       none |       1024 |      131072 |           tg128 |         23.66 ± 0.08 |
| bailingmoe3 124B.A5.1B IQ3_S mix - 3.66 bpw |  55.64 GiB |   124.41 B | CUDA       |  -1 |      12 |   1 |       none |       1024 |      131072 |           pp512 |        161.01 ± 0.22 |
| bailingmoe3 124B.A5.1B IQ3_S mix - 3.66 bpw |  55.64 GiB |   124.41 B | CUDA       |  -1 |      12 |   1 |       none |       1024 |      131072 |           tg128 |         22.25 ± 0.18 |

build: a274a39 (1)
