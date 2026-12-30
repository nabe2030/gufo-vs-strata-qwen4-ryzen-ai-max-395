# All measurements

Generated 2026-12-14 10:06 JST. † marks FAST: a configuration whose output differs from off. EXACT is a configuration whose output is bit-identical to off.

## Common conditions (unless stated otherwise)

| Item | Value |
|---|---|
| Machine | GMKtec EVO-X2 (Ryzen AI Max+ 395, Radeon 8060S gfx1151, VRAM 96 GiB / RAM 30 GiB), Ubuntu 26.04, Kubernetes pod |
| Strata | v0.2.30 (68d642db), engine 0.1.79 hip-halo (bda53046), Control 0.1.79 |
| Gufo | 0.42.0 (4c07096a), official runtime image |
| GGUF form | Unsloth UD-Q4_K_XL. Strata uses engine `strata` (Engine A), MTP mtp-rt `--spec 3 --spec-min-p 0.5`. All experts in VRAM (`--no-prefill-borrow --mmap-experts`, `STRATA_UMA_RESERVE_GIB=0`). Conversation cache 0 |
| .strata formats | Compact v3 / Balanced v3 / Ultra (HF strata-engine/Qwen4-35B-A3B-Strata 7075570a), PLE-Q4, engine `strata-q4-lite` (Engine B), MTP.strata `--spec 2` (Control default). Expert placement left at the engine default (shown in the results) |
| Measurements through the server | Context 262,144, KV fp16, thinking off, cache_prompt false. All sampling parameters sent explicitly for the speed runs (0.7 / 0.8 / 20 / presence 1.5 / min_p 0 / rep 1.0 / freq 0), vllm bench serve (with a small fix to its SSE parsing), 200 ShareGPT prompts, seed 0, 1 warm-up, c=1. The server was restarted before each configuration |
| Engine-only measurements | `strata-q4-lite --prompts` (the method in the author's HANDOFF.md), --max-ctx 32768, --gen 128, temperature 0 (greedy), MTP K=2. Prompts: 4,090 tokens ×3 and 16,377–16,378 tokens ×3 (ShareGPT text) |

## 1. c=1 speed (through the server, vllm bench serve)

| Format | Engine | Configuration | Runs | Output tok/s | Content TTFT median/mean ms | TPOT median/mean ms | Completed | Output tokens | Empty/TTFT0/ITL0 |
|---|---|---|---|---|---|---|---|---|---|
| GGUF | Strata | off | 1 | 60.72 | 487.7 / 577.3 | 14.29 / 14.44 | 200/200 | 44129 | 0/0/0 |
| GGUF | Strata | EXACT | 1 | 58.45 | 495.8 / 593.2 | 14.69 / 15.12 | 200/200 | 44060 | 0/0/0 |
| GGUF | Strata | FAST † | 1 | 62.92 | 419.5 / 451.4 | 14.30 / 14.49 | 200/200 | 44477 | 0/0/0 |
| GGUF | Strata default settings (reference) | off | 1 | 44.01 | 675.4 / 837.1 | 19.23 / 19.74 | 200/200 | 44064 | 0/0/0 |
| GGUF | Gufo 0.42.0 | — | 1 | 82.90 | 157.2 / 190.4 | 13.12 / 18.51 | 200/200 | 43717 | 0/0/0 |
| .strata Compact | Strata | off | 2 | 58.30 / 58.22 | 262.6 / 373.3 ; 262.4 / 373.3 | 16.46 / 17.34 ; 16.48 / 17.34 | 200/200 ; 200/200 | 44955 ; 44752 | 0/0/0 ; 0/0/0 |
| .strata Compact | Strata | EXACT | 1 | 63.38 | 218.9 / 330.1 | 15.01 / 16.01 | 200/200 | 44366 | 0/0/0 |
| .strata Compact | Strata | FAST † | 2 | 71.73 / 71.04 | 149.7 / 207.9 ; 149.3 / 208.6 | 13.77 / 14.53 ; 13.79 / 14.59 | 200/200 ; 200/200 | 44708 ; 44422 | 0/0/0 ; 0/0/0 |
| .strata Balanced | Strata | off | 1 | 49.88 | 277.4 / 498.4 | 18.58 / 18.97 | 200/200 | 44391 | 0/0/0 |
| .strata Balanced | Strata | off (--vram-budget 60) | 1 | 53.19 | 289.1 / 518.6 | 17.09 / 17.50 | 200/200 | 43793 | 0/0/0 |
| .strata Balanced | Strata | EXACT | 1 | 59.62 | 246.2 / 352.9 | 16.19 / 16.82 | 200/200 | 44298 | 0/0/0 |
| .strata Balanced | Strata | FAST † | 1 | 65.34 | 169.8 / 234.0 | 14.97 / 15.73 | 200/200 | 44399 | 0/0/0 |
| .strata Ultra | Strata | off | 1 | 48.97 | 283.1 / 509.8 | 18.85 / 19.39 | 200/200 | 44355 | 0/0/0 |
| .strata Ultra | Strata | off (--vram-budget 60) | 1 | 51.81 | 294.6 / 528.2 | 17.69 / 18.12 | 200/200 | 44574 | 0/0/0 |
| .strata Ultra | Strata | EXACT | 1 | 58.13 | 247.4 / 355.0 | 16.72 / 17.34 | 200/200 | 44118 | 0/0/0 |
| .strata Ultra | Strata | FAST † | 1 | 63.93 | 175.8 / 237.8 | 15.67 / 16.27 | 200/200 | 45104 | 0/0/0 |

- Rows with 2 runs were measured back to back on the same server (1st run ; 2nd run). Content TTFT is TTFT plus the first ITL (Gufo sends a role-only event before the content).
- "Strata default settings" is the GGUF form started with Control's defaults (KV int8, `--expert-cache auto` so experts go to host RAM, conversation cache on). Its conditions differ from the main configuration; reference only.
- An earlier run (v1, presence_penalty not sent) is kept for reference (GGUF: Strata off 59.72 / EXACT 58.06 / FAST† 62.34 / Gufo 83.49).

## 2. Prompt processing (through the server, c=1, max_tokens 1, temperature 0, 3 runs per length, client-side time, median (min–max))

| Format | Engine | Configuration | ~3K tokens tok/s | ~13K | ~59K |
|---|---|---|---|---|---|
| GGUF | Strata | off | 741 (736–773) | 722 (720–723) | 692 (692–692) |
| GGUF | Strata | EXACT | 745 (740–761) | 738 (736–738) | 724 (724–724) |
| GGUF | Strata | FAST † | 1,536 (1,461–1,561) | 1,610 (1,605–1,611) | 1,574 (1,572–1,574) |
| GGUF | Strata default settings (reference) | off | 417 (416–419) | 390 (389–390) | 372 (372–373) |
| GGUF | Gufo 0.42.0 | — | 3,183 (3,006–3,194) | 3,196 (3,187–3,356) | 3,155 (3,146–3,156) |
| .strata Compact | Strata | off | 751 (744–763) | 718 (716–720) | 673 (673–674) |
| .strata Compact | Strata | EXACT | 811 (802–825) | 770 (768–772) | 752 (750–752) |
| .strata Compact | Strata | FAST † | 1,721 (1,680–1,723) | 1,491 (1,484–1,492) | 1,458 (1,457–1,458) |
| .strata Balanced | Strata | off | 554 (553–565) | 534 (534–535) | 507 (506–507) |
| .strata Balanced | Strata | off (--vram-budget 60) | 531 (529–541) | 514 (513–516) | 490 (489–490) |
| .strata Balanced | Strata | EXACT | 786 (778–806) | 752 (752–752) | 734 (733–734) |
| .strata Balanced | Strata | FAST † | 1,679 (1,654–1,680) | 1,454 (1,449–1,455) | 1,429 (1,427–1,429) |
| .strata Ultra | Strata | off | 543 (542–552) | 524 (524–525) | 497 (496–498) |
| .strata Ultra | Strata | off (--vram-budget 60) | 521 (520–529) | 506 (506–506) | 482 (482–482) |
| .strata Ultra | Strata | EXACT | 787 (776–806) | 754 (753–757) | 735 (734–736) |
| .strata Ultra | Strata | FAST † | 1,680 (1,654–1,685) | 1,458 (1,457–1,459) | 1,433 (1,432–1,434) |
| .strata Balanced | Strata (off, --vram-budget 60 and --chunk 1024, i.e. the same chunking as EXACT) | off | 743 | 706 | — |
| GGUF | Strata (the author's Engine A arguments: KV int8, context 32,768, `--prefill 4096`, all experts in VRAM) | off | 550 | 492 | — |

- Reference (earlier isolation runs, 2 each): GGUF Strata off with KV int8 and experts in VRAM, 3K 546–569 / 13K 491; with the default placement (host RAM, KV int8), 3K 413–420 / 13K 359–392.

## 3. Engine only (same method as the author's HANDOFF.md) and the author's Windows numbers

| Format | KV | Configuration | 4K prompt processing tok/s | 16K prompt processing | 4K plain generation tok/s | 16K plain generation | 4K MTP K=2 | 16K MTP K=2 | Experts VRAM/host |
|---|---|---|---|---|---|---|---|---|---|
| Compact | fp16 | off | 840 | 796 | 48.17 | 48.23 | 68.93 | 64.61 | 10240/0 |
| Compact | fp16 | EXACT | 885 | 840 | 49.89 | 49.34 | 75.30 | 69.27 | 10240/0 |
| Compact | fp16 | FAST † | 1,676 | 1,682 | 50.22 | 49.77 | 73.25 | 77.43 | 10240/0 |
| Compact | int8 | off | 833 | 788 | 48.60 | 48.01 | 68.31 | 64.10 | 10240/0 |
| Compact | int8 | EXACT | 878 | 832 | 49.78 | 49.37 | 74.10 | 66.98 | 10240/0 |
| Compact | int8 | FAST † | 1,718 | 1,744 | 50.21 | 49.80 | 71.99 | 75.59 | 10240/0 |
| Balanced | fp16 | off | 614 | 585 | 47.62 | 47.23 | 54.82 | 53.24 | 10157/83 |
| Balanced | fp16 | off (--vram-budget 60) | 588 | 562 | 46.24 | 45.87 | 59.22 | 57.62 | 10240/0 |
| Balanced | fp16 | EXACT | 859 | 822 | 47.34 | 46.88 | 57.96 | 63.37 | 10240/0 |
| Balanced | fp16 | FAST † | 1,643 | 1,646 | 47.64 | 47.26 | 63.03 | 73.01 | 10240/0 |
| Ultra | fp16 | off | 600 | 571 | 45.98 | 45.78 | 49.46 | 55.40 | 8451/1789 |
| Ultra | fp16 | off (--vram-budget 60) | 574 | 548 | 44.60 | 44.47 | 52.93 | 58.76 | 10240/0 |
| Ultra | fp16 | EXACT | 856 | 820 | 45.51 | 45.24 | 58.02 | 60.34 | 10240/0 |
| Ultra | fp16 | FAST † | 1,643 | 1,649 | 45.63 | 45.48 | 58.56 | 67.19 | 10240/0 |

Each cell is the median of 3 prompts. With temperature 0, MTP output matched plain generation (all configurations). MTP speed depends on the acceptance rate (the content of the text), so it varies a lot from prompt to prompt.

**The author's Windows numbers (HANDOFF.md, f77e333b2, Windows 11, median of 3, off → EXACT → FAST)**

| Format | 4K prompt processing | 16K prompt processing | 4K plain generation | 16K MTP K=2 |
|---|---|---|---|---|
| Compact | 835 → 927 → 1,680 | 810 → 894 → 1,808 | 42.88 → 50.56 → 50.76 | 70.96 → 86.07 → 94.98 |
| Balanced | 834 → 924 → 1,698 | 801 → 889 → 1,818 | 40.31 → 47.11 → 48.06 | 64.85 → 78.05 → 82.02 |
| Ultra | 831 → 910 → 1,677 | 797 → 880 → 1,804 | 38.28 → 45.72 → 45.24 | 61.83 → 75.54 → 79.47 |
| UD-Q4_K_XL (Engine A) | 1,708 → 1,699 → 1,738 | 1,787 → 1,792 → 1,838 | 47.89 → 47.02 → 48.99 (mean of 10 prompts) | MTP spec=4: 63.29 → 63.35 → 64.57 |

The author's table does not state the KV format or context length (engine defaults are KV fp16, --max-ctx 8192). We measured both fp16 and int8 (the Control default).

**Time per verification window (engine only, `--bench-window`, Compact, KV fp16, --max-ctx 32768, continuing a 4,090-token prompt, 20 windows each, ms per window)**

| Configuration | Plain generation, 1 step | N=2 | N=3 (MTP K=2 window) | N=4 | N=6 | N=8 | N=12 | N=16 |
|---|---|---|---|---|---|---|---|---|
| off | 20.66 | not available | not available | not available | not available | not available | not available | not available |
| EXACT | 20.15 | 25.19 | 29.64 | 37.01 | 42.50 | 48.99 | 64.65 | 97.17 |
| FAST † | 20.04 | 23.79 | 26.93 | 30.21 | 35.86 | 40.63 | 56.77 | 68.94 |
| Author's Windows FAST † (HANDOFF.md, Stage 3) | 18.55 (N=1) | 22.12 | 24.49 | 30.33 | 35.46 | 40.27 | 52.88 | 62.87 |

- With off, the engine reports "window N=… not available" (the graph's verification window is a path available only with STRATA_HALO_Q4). One measurement each (mean over 20 windows).

**Output match between EXACT and off (temperature 0)**

| Method | Compact | Balanced | Ultra |
|---|---|---|---|
| Engine-only greedy (`--ids-file`, 256 tokens, no MTP, KV fp16, `--vram-budget 60` to align placement, prompts of 4,090 and 16,377 tokens) | 2/2 match | 2/2 match | 2/2 match |
| Through the server, first 300 JamC-QA questions (262K, KV fp16, MTP) | 300/300 | 298/300 | 297/300 |
| Same, off with all experts in VRAM (`--vram-budget 60`) vs default off | — | 300/300 | 300/300 |
| Same, EXACT 1st run vs 2nd run | — | 300/300 | — |
| Same, off with all experts in VRAM and chunk 1024 (`--vram-budget 60 --chunk 1024`, same chunking as EXACT) vs EXACT | — | **300/300** | — |

- Through the server, Balanced and Ultra with off read the prompt 256 tokens at a time (the chunk shrinks because free VRAM is estimated as "free host RAM − 6 GiB"). EXACT reads 1024 at a time. Compact uses 1024 in both. With the off chunk set to 1024, it matched EXACT 300/300, so the EXACT ≠ off difference through the server comes from the different chunking (EXACT's bit-identity holds). Ultra was not tested with off at chunk 1024 (presumed to behave the same).
- Engine-only comparison is based on the "ids:" lines of the engine output.

## 4. JamC-QA (test, 2,309 questions, dev 3-shot, max_tokens 8, temperature 0, thinking off)

| Format | Engine | Configuration | Questions | Correct | Accuracy | Mean s/question | Guards (empty / length / thinking leaked / reasoning) | Predictions 0/1/2/3/-1 |
|---|---|---|---|---|---|---|---|---|
| GGUF | Strata | off | 2309 | 1247 | 54.01% | 0.652 | 0 / 1 / 0 / 0 → FAIL | 898 / 523 / 406 / 481 / 1 |
| GGUF | Strata | EXACT | 2309 | 1247 | 54.01% | 0.650 | 0 / 1 / 0 / 0 → FAIL | 898 / 523 / 406 / 481 / 1 |
| GGUF | Strata | EXACT (first 300) | 300 | 154 | 51.33% | 0.637 | 0 / 1 / 0 / 0 → FAIL | 122 / 69 / 52 / 56 / 1 |
| GGUF | Strata | FAST † | 2309 | 1248 | 54.05% | 0.475 | 0 / 2 / 2 / 0 → FAIL | 900 / 521 / 415 / 472 / 1 |
| GGUF | Gufo 0.42.0 (--think off) | — | 2309 | 1234 | 53.44% | 0.232 | 0 / 2 / 6 / 0 → FAIL | 916 / 513 / 411 / 468 / 1 |
| .strata Compact | Strata | off | 2309 | 1224 | 53.01% | 0.507 | 0 / 17 / 83 / 0 → FAIL | 913 / 574 / 410 / 411 / 1 |
| .strata Compact | Strata | EXACT (first 300) | 300 | 155 | 51.67% | 0.433 | 0 / 2 / 7 / 0 → FAIL | 127 / 77 / 52 / 44 / 0 |
| .strata Compact | Strata | FAST † | 2309 | 1214 | 52.58% | 0.304 | 0 / 5 / 59 / 0 → FAIL | 931 / 560 / 411 / 406 / 1 |
| .strata Balanced | Strata | off | 2309 | 1259 | 54.53% | 0.659 | 0 / 2 / 0 / 0 → FAIL | 898 / 532 / 409 / 468 / 2 |
| .strata Balanced | Strata | off (--vram-budget 60, first 300) | 300 | 163 | 54.33% | 0.667 | 0 / 0 / 0 / 0 → PASS | 111 / 71 / 55 / 63 / 0 |
| .strata Balanced | Strata | EXACT (first 300) | 300 | 165 | 55.00% | 0.467 | 0 / 0 / 0 / 0 → PASS | 109 / 71 / 55 / 65 / 0 |
| .strata Balanced | Strata | EXACT (first 300, 2nd run) | 300 | 165 | 55.00% | 0.465 | 0 / 0 / 0 / 0 → PASS | 109 / 71 / 55 / 65 / 0 |
| .strata Balanced | Strata | off (--vram-budget 60 and --chunk 1024, first 300) | 300 | 165 | 55.00% | 0.529 | 0 / 0 / 0 / 0 → PASS | 109 / 71 / 55 / 65 / 0 |
| .strata Balanced | Strata | FAST † | 2309 | 1276 | 55.26% | 0.346 | 0 / 0 / 0 / 0 → PASS | 887 / 549 / 404 / 469 / 0 |
| .strata Ultra | Strata | off | 2309 | 1268 | 54.92% | 0.672 | 0 / 2 / 3 / 0 → FAIL | 869 / 524 / 427 / 488 / 1 |
| .strata Ultra | Strata | off (--vram-budget 60, first 300) | 300 | 162 | 54.00% | 0.676 | 0 / 0 / 0 / 0 → PASS | 110 / 71 / 55 / 64 / 0 |
| .strata Ultra | Strata | EXACT (first 300) | 300 | 162 | 54.00% | 0.467 | 0 / 0 / 0 / 0 → PASS | 108 / 72 / 57 / 63 / 0 |
| .strata Ultra | Strata | FAST † | 2309 | 1272 | 55.09% | 0.349 | 0 / 3 / 6 / 0 → FAIL | 881 / 528 / 424 / 476 / 0 |

- Expert placement: with .strata off (default), 436 experts for Balanced and 2,047 for Ultra are on the host (through the server, 262K). "off (--vram-budget 60)" puts all of them in VRAM. EXACT and FAST put all of them in VRAM.
- A guard FAIL is triggered by even a single length cutoff (e.g. culture-00157, common to both engines). EXACT (first 300) responses were compared against the first 300 off responses of the same format (see "Output match between EXACT and off" in section 3).

## 5. Can short queries get through while one long request is running? (c=2)

One request with a 515K-token ledger (asking for values at 3 places, thinking high, max 1,024 tokens) is sent; starting 5 seconds later, a short query (thinking off, max 32 tokens) is sent every 30 seconds ([`scripts/mixed.py`](../scripts/mixed.py)). Context 524,288, KV fp16. One run each.

| Format | Configuration | Long request correct | Long request s | Short queries during prompt reading | Their content TTFT median (min–max) | Short-query TTFT during generation |
|---|---|---|---|---|---|---|
| GGUF | Gufo 0.42.0 (`--sessions 2`) | 3/3 | 213.6 | 7 | 0.65 s (0.12–1.73) | 0.18 s (1 query) |
| GGUF | Strata off (`--batch 2 --batch-mtp`, Control 0.1.79) | 3/3 | 1,359.6 | 45 | 634.9 s (0.93–1,306.4) | 15.2–18.9 s (2 queries) |
| GGUF | Strata off (same, Control patched with `YIELDS_MAX` 2→1000000) | 3/3 | 1,683.9 | 56 | 18.2 s (0.95–782.4) | 15.3 s (1 query) |
| .strata Compact | Strata off (strata-q4-lite `--parallel 2`, MTP K=2, Control 0.1.79) | 3/3 | 1,417.9 | 47 | All waited until the long prompt was fully read (30.0–1,413.1 s) | 4.9 and 9.8 s (2 queries) |

- With the GGUF form, Control's `YIELDS_MAX = 2` allows yielding at most twice. With the .strata form, the engine (q4-lite) does not yield during a prefill that started alone (it drops BYIELD), so removing the limit changes nothing (confirmed in the source).

## 6. How large a context can be started (GGUF form)

| Configuration | 524,288 | 1,048,576 (official limit) | 2,097,152 |
|---|---|---|---|
| Gufo 0.42.0 (1 session) | Started (2 sessions with c=2) | Started (answers to a fixed 8-question check same as at 262K) | Not tested (beyond the official limit) |
| Strata off (KV fp16, all experts in VRAM) | Started (free VRAM 58,394 MiB) | Started (free 46,160 MiB) | Started (free 21,692 MiB). Quality not checked |
| Strata EXACT (same) | — | Started (free 45,350 MiB). Fixed 8 questions: 8/8 match with off at 1M | — |
| Strata FAST † (same) | — | Started (free 47,166 MiB). Fixed 8 questions: 6/8 match with off at 1M | — |

- Strata off gave the same answers to the fixed 8 questions at 524K, 1M and 2M (KV fp16). They differ from KV int8 at 262K in 3 questions (due to the KV format).
- The .strata form started with c=2 at 524,288 (Compact, 2 slots). Starting at 1M was not tested.
- Above 262,144, Strata warns that the context exceeds the training length, but Qwen4's official limit is 1,048,576 (the warning is incorrect).

## 7. Number of runs

- c=1 speed: 1 run per configuration. Only Compact off and FAST were run twice on the same server (differences 0.1% and 1.0%). The 4 GGUF configurations each have one more run under v1 (earlier conditions with slightly different sampling); the difference from v2 is 0.7–1.7% (not a strict repeat).
- Prompt processing: 3 runs per length (the table shows median and range).
- Engine only: median of 3 prompts (different texts) per length. The verification window is one measurement of the mean over 20 windows.
- JamC-QA: 1 run per configuration (temperature 0). EXACT was compared with off on the first 300 questions (for GGUF, on all questions too).
- c=2 and maximum context: 1 run each.

## 8. GGUF form plus the 12 settings from Strata #9633 (2026-12-14, engine 0.1.79)

Main configuration (262,144, all experts in VRAM, conversation cache 0, MTP spec 3). The 12 settings are STRATA_HIP_WMMA, PA_FAST, SELECT_WMMA, PF_GEMM, HC_UPMIX, PF_FUSED, PF_F16=2, PF_DM16, PF_P1A, PF_P1A_L2, DFLASH_WMMA, HIP_FAST_DEC (same values as in #9633). On Linux gfx1151 they are enabled by default only with FAST (arch_defaults.cpp). **This configuration changes the output** (278/300 match with off on the first 300 JamC-QA questions).

| Configuration | KV | Prompt processing 3K / 13K / 59K tok/s (median of 3) | c=1 output tok/s (1 run) | Content TTFT median / TPOT median ms | Fixed 8 questions | JamC-QA first 300 |
|---|---|---|---|---|---|---|
| off (baseline, same day) | fp16 | 774 / 734 / 697 | (Dec 13: 60.72) | (Dec 13: 487.7 / 14.29) | — | (first 300 of the Dec 13 full run: 154) |
| off + settings † | fp16 | 1,370 / 1,296 / 1,253 | 63.03 | 423.9 / 14.13 | 8/8 with off | 159/300, 278/300 match with off |
| EXACT + settings † | fp16 | 1,337 / 1,355 / 1,297 | 60.73 | 432.2 / 14.85 | 8/8 with off | 159/300, 300/300 match with off + settings |
| FAST + settings † (settings on by default) | fp16 | 1,573 / 1,621 / 1,580 | (Dec 13 FAST: 62.92) | — | 8/8 with Dec 13 FAST | — |
| off | int8 | 549 / 492 / 466 | — | — | — | — |
| off + settings † | int8 | 1,583 / 1,543 / 1,527 | — | — | — | — |

- † Configurations whose output changes. EXACT + settings is bit-identical to "off + settings" (not to plain off).
- [Strata #9632](https://github.com/Niko1221/Strata/issues/9632): in every configuration, all solutions from the hipBLASLt tuning table (1248–1251, 2539) were rejected and the prompt GEMMs fell back to hipBLAS (STRATA_HIPBLASLT_VERBOSE=1, 0 "Lt solution=" lines).
- The engine for the .strata formats (strata-q4-lite) does not use arch_defaults, and has no comparable settings that are off by default on Linux (engine-only speed matches Windows, section 3).
