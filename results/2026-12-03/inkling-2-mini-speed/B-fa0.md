# B-fa0  2026-12-03 12:42 PM
args: -ts 42/6 -ot blk\.([0-9]|1[01])\.ffn_.*_exps=CUDA1 -fa 0
| model                          |       size |     params | backend    | ngl |  fa | ts           | ot                    |            test |                  t/s |
| ------------------------------ | ---------: | ---------: | ---------- | --: | --: | ------------ | --------------------- | --------------: | -------------------: |
| inkling2_loop ?B Q8_0          |  16.41 GiB |    26.07 B | CUDA       |  99 |   0 | 42.00/6.00   | blk\.([0-9]|1[01])\.ffn_.*_exps=CUDA1 |           pp512 |        230.16 ± 0.03 |
| inkling2_loop ?B Q8_0          |  16.41 GiB |    26.07 B | CUDA       |  99 |   0 | 42.00/6.00   | blk\.([0-9]|1[01])\.ffn_.*_exps=CUDA1 |           tg128 |         22.32 ± 0.12 |
[New LWP 1163094 (id 2)]
[New LWP 1163093 (id 3)]
[New LWP 1163092 (id 4)]
[New LWP 1163091 (id 5)]
[New LWP 1163090 (id 6)]
[New LWP 1162923 (id 7)]
[New LWP 1162922 (id 8)]
[New LWP 1162921 (id 9)]

This GDB supports auto-downloading debuginfo from the following URLs:
  <https://debuginfod.archlinux.org>
  <https://debuginfod.cachyos.org>
Enable debuginfod for this session? (y or [n]) [answered N; input not from terminal]
Debuginfod has been disabled.
To make this setting permanent, add 'set debuginfod enabled off' to .gdbinit.
[Thread debugging using libthread_db enabled]
Using host libthread_db library "/usr/lib/libthread_db.so.1".
[Switching to thread 1 (Thread 0x7fe0f57fd000 (LWP 1162920))]
0x00007fe0f58b61b2 in ?? () from /usr/lib/libc.so.6
#0  0x00007fe0f58b61b2 in ?? () from /usr/lib/libc.so.6
#1  0x00007fe0f592e512 in wait4 () from /usr/lib/libc.so.6
#2  0x00007fe0f5b051c3 in ggml_print_backtrace () from /home/hm/llama-cuda12-inkling/lib/libggml-base.so.1
#3  0x00007fe0f5b0536b in ggml_abort () from /home/hm/llama-cuda12-inkling/lib/libggml-base.so.1
#4  0x00007fe0eb1183b7 in ggml_cuda_error(char const*, char const*, char const*, int, char const*) () from /home/hm/llama-cuda12-inkling/lib/libggml-cuda.so.1
#5  0x00007fe0eb133c01 in ggml_cuda_pool_vmm::alloc(unsigned long, unsigned long*) () from /home/hm/llama-cuda12-inkling/lib/libggml-cuda.so.1
#6  0x00007fe0eb126552 in ggml_cuda_mul_mat_cublas(ggml_backend_cuda_context&, ggml_tensor const*, ggml_tensor const*, ggml_tensor*) () from /home/hm/llama-cuda12-inkling/lib/libggml-cuda.so.1
#7  0x00007fe0eb128eef in ggml_cuda_mul_mat(ggml_backend_cuda_context&, ggml_tensor const*, ggml_tensor const*, ggml_tensor*) () from /home/hm/llama-cuda12-inkling/lib/libggml-cuda.so.1
#8  0x00007fe0eb12ef7e in ggml_backend_cuda_graph_compute(ggml_backend*, ggml_cgraph*) () from /home/hm/llama-cuda12-inkling/lib/libggml-cuda.so.1
#9  0x00007fe0f5b25c4a in ggml_backend_sched_graph_compute_async () from /home/hm/llama-cuda12-inkling/lib/libggml-base.so.1
#10 0x00007fe0f4ea701c in llama_context::graph_compute(ggml_cgraph*, bool) () from /home/hm/llama-cuda12-inkling/lib/libllama.so.1
#11 0x00007fe0f4eaa70d in llama_context::process_ubatch(llama_ubatch const&, llm_graph_type, llama_memory_context_i*, ggml_status&) () from /home/hm/llama-cuda12-inkling/lib/libllama.so.1
#12 0x00007fe0f4eb5236 in llama_context::decode(llama_batch_ext const&) () from /home/hm/llama-cuda12-inkling/lib/libllama.so.1
#13 0x00007fe0f5f59437 in test_prompt(llama_context*, int, int, int) () from /home/hm/llama-cuda12-inkling/lib/libllama-bench-impl.so
#14 0x00007fe0f5f68bc7 in llama_bench(int, char**) () from /home/hm/llama-cuda12-inkling/lib/libllama-bench-impl.so
#15 0x00007fe0f5827c8e in ?? () from /usr/lib/libc.so.6
#16 0x00007fe0f5827dcb in __libc_start_main () from /usr/lib/libc.so.6
#17 0x000055e0150402a5 in _start ()
[Inferior 1 (process 1162920) detached]
exit 134
