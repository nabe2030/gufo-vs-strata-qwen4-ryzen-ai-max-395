# Gufo 0.42 vs Strata 0.2.30 on Ryzen AI Max+ 395 (Linux): Qwen4-35B-A3B, same GGUF

> **Snapshot as of 2026-12-13.** Both engines ship new releases almost every week, so these numbers describe the versions listed below and may not hold for later releases.
> Japanese version: [Qiita](https://qiita.com/nabe2030/items/92d362fe7bb6d3b53eb2)

We ran the same model, Qwen4-35B-A3B, with the same GGUF file (Unsloth `UD-Q4_K_XL`) on two local inference engines, [Gufo](https://github.com/gufo-org/gufo) and [Strata](https://github.com/Niko1221/Strata), on a GMKtec EVO-X2 (AMD Ryzen AI Max+ 395, Strix Halo / gfx1151) running Ubuntu 26.04. We also tested Strata's own `.strata` model formats and its new Ryzen AI Max+ 395 optimization (`STRATA_HALO_Q4`), which the Strata author had benchmarked only on Windows 11.

## TL;DR

- **Only Gufo stayed responsive while a long request was running.** While Gufo was reading a ~515K-token prompt, short queries sent to the same server got their first token within 2 seconds. With Strata, the first two short queries were answered in seconds, but from the third one on they waited up to about 22 minutes.
- **Gufo 0.42.0 was faster on the same GGUF.** Token generation: 82.9 tok/s for Gufo vs 60.7 tok/s for Strata. Prompt processing: about 3,180 vs 740 tok/s.
- **Strata's Ryzen AI Max+ 395 optimization works on Linux too.** With the `.strata` Compact model it reaches 63.4 tok/s with bit-identical output (EXACT) and 71.7 tok/s if the output may change (FAST). Measured with the engine alone, prompt processing with the optimization off and with FAST matches the author's Windows numbers at 4K tokens. It still does not reach Gufo.
- **Accuracy is a tie.** On a 2,309-question Japanese knowledge benchmark (JamC-QA), the two engines differ by 13 questions on the same GGUF.
- **Strata on Linux needs a few settings checked.** With default settings, part of the experts end up in system RAM even with 87 GB of VRAM free. We reported this and other findings upstream.

## Why this comparison

Our use case is a single mini PC serving a coding harness such as OpenCode. The harness sends long prompts (whole source trees), and while it works, other short requests arrive: title generation, a quick question from another window. So we care about three things: prompt-processing speed, token generation speed, and whether a short request can get through while a long one is still being read.

Strata 0.2.30 added an optimization for the Ryzen AI Max+ 395, with two levels:

- **EXACT**: faster, and the output is bit-identical to the unoptimized path.
- **FAST**: faster still, but the output changes.

The author published Windows 11 results for it on the same machine model. No Linux numbers were available, so we measured them.

## Setup

**Hardware:** GMKtec EVO-X2, AMD Ryzen AI Max+ 395, Radeon 8060S, 128 GB memory split in BIOS as 96 GB for the GPU and 32 GB for the system. Ubuntu 26.04. Both engines ran as Kubernetes GPU pods.

**Versions tested** (both released 2026-12-12, measured 2026-12-13):

| | Gufo | Strata |
|---|---|---|
| Version | 0.42.0 (`4c07096a`), official runtime image | 0.2.30 (`68d642db`), engine 0.1.79, Control 0.1.79 |
| Previous releases | 0.40.0 (12-04), 0.41.0 (12-08) | 0.2.26 (12-04, Qwen4 support), 0.2.28 (12-05), 0.2.29 (12-08) |

**Configurations compared:**

| | Gufo | Strata (GGUF) | Strata (`.strata`) |
|---|---|---|---|
| Engine | `gufo` | `strata` | `strata-q4-lite` |
| Model file | Unsloth `UD-Q4_K_XL` | same file | Compact (~11.5 GB), Balanced (~22.6 GB), Ultra (~28.1 GB) |

Gufo vs Strata (GGUF) is the engine-only comparison: same file, same quantization. The `.strata` formats use a different quantization and a different engine, so treat them as "the other options Strata offers".

Each Strata configuration was measured with the optimization **off**, **EXACT**, and **FAST**.

## Results

### 1. Short queries during a long request

A ~515K-token ledger was sent as one request asking for three values from different places in it (thinking `high`). Five seconds later, and then every 30 seconds, a short query was sent (thinking off). We measured each short query's time to first token. Both engines were configured for two concurrent requests, with a 524,288-token context. Strata was run with the optimization off. The test script is [`scripts/mixed.py`](scripts/mixed.py).

![Long request and short queries](figs/fig4_long_and_short.png)

| Configuration | Long request: correct | Long request: time | Short queries sent while reading | Short query: time to first token |
|---|---|---:|---:|---|
| Gufo 0.42.0 (`--sessions 2`) | 3/3 | 214 s | 7 | 0.12–1.73 s (median 0.65 s) |
| Strata GGUF (`--batch 2`) | 3/3 | 1,360 s | 45 | first 2: 0.9–6 s; remaining 43: 55–1,306 s (median 635 s) |
| Strata Compact (`--parallel 2`) | 3/3 | 1,418 s | 47 | all 47 waited until the long prompt was fully read (30–1,413 s) |

All configurations found all three values. The number of short queries differs only because the long prompt took different times to read.

Strata's GGUF engine can pause a long prefill to let a short request through, but in Control 0.1.79 a single request yields at most twice (`YIELDS_MAX = 2` in `serve/server.py`). After that, new requests wait. Removing the limit in a patched build cut the median wait from 635 s to 18 s, but past roughly 350K tokens of prefill, short queries started waiting again, so the limit is not the whole story. The `.strata` engine (`strata-q4-lite`) does not yield during a prefill at all. Reported as [Strata #9740](https://github.com/Niko1221/Strata/issues/9740).

For reference, Gufo 0.40.0 (the version we tested a week earlier) took 259 s for the same long request, with a 1.23 s median for the short queries.

### 2. Token generation and prompt processing (one request at a time)

![Token generation speed](figs/fig1_decode_c1.png)

| Configuration | off | EXACT | FAST (output changes) |
|---|---:|---:|---:|
| Gufo 0.42.0 (GGUF) | 82.9 tok/s | — | — |
| Strata GGUF | 60.7 | 58.5 | 62.9 |
| Strata Compact | 58.3 | 63.4 | 71.7 |
| Strata Balanced | 49.9 | 59.6 | 65.3 |
| Strata Ultra | 49.0 | 58.1 | 63.9 |

On the same GGUF, Gufo is about 1.4× faster. Strata's optimization pays off with the `.strata` formats: Compact goes from 58.3 to 63.4 tok/s with EXACT (+9%) and 71.7 tok/s with FAST (+23%). With the GGUF, EXACT is slightly slower than off and FAST adds only 4%.

The Balanced and Ultra "off" numbers need a caveat. With the optimization off, Strata's memory estimate put some experts in system RAM and shrank the prefill chunk from 1,024 to 256 tokens. The gap to EXACT therefore includes the effect of expert placement and chunk size, not just the optimization.

![Prompt processing speed](figs/fig2_prefill.png)

| Configuration | ~3K tokens | ~13K | ~59K |
|---|---:|---:|---:|
| Gufo 0.42.0 (GGUF) | 3,183 tok/s | 3,196 | 3,155 |
| Strata GGUF off | 741 | 722 | 692 |
| Strata GGUF FAST | 1,536 | 1,610 | 1,574 |
| Strata Compact EXACT | 811 | 770 | 752 |
| Strata Compact FAST | 1,721 | 1,491 | 1,458 |

In practical terms: reading a 50K-token prompt from scratch takes about 16 s on Gufo and about 72 s on Strata GGUF (off). With FAST, Strata GGUF brings that down to about 32 s, a much bigger effect than the +4% in token generation suggests.

### 3. Strata's optimization on Linux vs the author's Windows numbers

To compare with the author's published results, we ran the `.strata` engine alone (no server), the same way the author did. Prompt processing, Compact, KV fp16, median of 3 prompts:

| Prompt | off (Linux / Windows) | EXACT (Linux / Windows) | FAST (Linux / Windows) |
|---|---|---|---|
| ~4K tokens | 840 / 835 | 885 / 927 | 1,676 / 1,680 |
| ~16K tokens | 796 / 810 | 840 / 894 | 1,682 / 1,808 |

At 4K tokens, off and FAST match the Windows numbers. EXACT is 5–6% lower on Linux at both lengths, and FAST is about 7% lower at 16K. The author's table does not state the KV cache type or context length, so some difference in conditions remains. We did not compare token generation with MTP, because its speed depends heavily on the acceptance rate, which depends on the prompt text.

### 4. Accuracy, and does EXACT really keep the output?

JamC-QA is a 4-choice benchmark on Japanese culture and institutions (2,309 questions). 3-shot, thinking off, temperature 0.

![JamC-QA](figs/fig3_jamcqa.png)

| Configuration | off | FAST (output changes) |
|---|---:|---:|
| Gufo 0.42.0 (GGUF) | 53.44% | — |
| Strata GGUF | 54.01% (EXACT identical) | 54.05% |
| Strata Compact | 53.01% | 52.58% |
| Strata Balanced | 54.53% | 55.26% |
| Strata Ultra | 54.92% | 55.09% |

On the same GGUF, Strata answered 13 more questions correctly (1,247 vs 1,234), a 0.56-point difference. We treat differences within 1.0 point as no meaningful difference.

The more interesting result is EXACT. On the GGUF, EXACT and off produced **identical responses on all 2,309 questions**. On Balanced and Ultra, the first 300 questions differed in 2 and 3 responses respectively, but this came from the chunk-size difference described above: when we forced off to keep all experts in VRAM and use 1,024-token chunks, Balanced matched EXACT on 300/300. (We did not repeat this for Ultra.) FAST changed individual responses while barely changing the score.

With thinking off, both engines sometimes left a `</think>` tag in the response (Gufo: 6 of 2,309, Strata Compact off: 83). Scoring read the leading choice number, so accuracy was not affected, but code that expects a bare answer should handle it. Reported as [Strata #9721](https://github.com/Niko1221/Strata/issues/9721) and [Gufo #2041](https://github.com/gufo-org/gufo/issues/2041).

### 5. Image input

Both engines handled image input. Given photos of a trade-show booth and of safety equipment at a construction site, both described the scenes and read the text on the signs.

One Strata combination failed: with the vision encoder on the CPU and the KV cache in int8, the booth photo was described as "vegetables and fruit in a refrigerator", in two out of two runs. Moving the encoder to the GPU, or switching the KV cache to fp16, fixed it. Reported as [Strata #9720](https://github.com/Niko1221/Strata/issues/9720).

For the `.strata` formats, the Strata app does not offer image input on AMD GPUs (the backend table in the source marks it as unavailable on HIP). Started as a server on the EVO-X2, it worked with the whole model in VRAM. Details in [Strata #9266](https://github.com/Niko1221/Strata/pull/9266).

## Running Strata on Linux with Ryzen AI Max+ 395

If you run Strata 0.2.30 on the same kind of machine, check these points.

**1. Make sure the experts are in VRAM (GGUF).** Strata estimates the usable GPU memory of an integrated GPU from free *system* memory. With a fixed 96 GB GPU carve-out in BIOS, this underestimates badly: in our case about 20 GB of experts went to system RAM while 87 GB of VRAM was free. These settings put all experts in VRAM:

```bash
export STRATA_UMA_RESERVE_GIB=0
# engine arguments
--no-prefill-borrow --mmap-experts
```

| GGUF, optimization off | Token generation | Prompt processing (~3K) |
|---|---:|---:|
| Control defaults | 44.0 tok/s | 417 tok/s |
| Our benchmark settings | 60.7 | 741 |

Our benchmark settings also switched the KV cache from int8 to fp16 and disabled the conversation cache, so the table shows the combined effect. With the KV cache kept at int8 and only the expert placement changed, ~3K prompt processing went from 413–420 tok/s (system RAM) to 546–569 tok/s (VRAM). Reported as [Strata #9719](https://github.com/Niko1221/Strata/issues/9719).

**2. Keep the optimization on with the `.strata` formats.** According to the source, installing the `.strata` models the standard way enables EXACT on the Ryzen AI Max+ 395. The output is unchanged, so there is no reason to turn it off. With it off, Balanced and Ultra hit the same memory-estimate problem as in point 1 and get slower.

**3. Use FAST if a different output is acceptable.** Prompt processing roughly doubles.

```bash
export STRATA_HALO_Q4=1
export STRATA_HALO_Q4_EXACT=0
```

With the GGUF engine on Linux, the matrix-core (WMMA) prefill paths are off by default and FAST turns them on as a group. You can also enable that group without FAST. These are the same 12 variables discussed in [Strata #9633](https://github.com/Niko1221/Strata/issues/9633):

```bash
STRATA_HIP_WMMA=1 STRATA_PA_FAST=1 STRATA_SELECT_WMMA=1 STRATA_PF_GEMM=1 \
STRATA_HC_UPMIX=1 STRATA_PF_FUSED=1 STRATA_PF_F16=2 STRATA_PF_DM16=1 \
STRATA_PF_P1A=1 STRATA_PF_P1A_L2=1 STRATA_DFLASH_WMMA=1 STRATA_HIP_FAST_DEC=1
```

With optimization off plus these variables (KV fp16), prompt processing went from 774 / 734 / 697 to 1,370 / 1,296 / 1,253 tok/s at ~3K / ~13K / ~59K tokens, and token generation was 63.0 tok/s. The output changes: 278 of the first 300 JamC-QA responses matched plain off. With KV int8, ~3K prompt processing went from 549 to 1,583 tok/s.

**4. Contexts beyond 262K.** Above 262,144 tokens Strata warns that the context exceeds the training length. Qwen4's official limit is 1,048,576, and both Gufo and Strata (GGUF) started at that size. We verified actual retrieval only up to the ~515K-token request in section 1.

## Upstream reports

| Finding | Where |
|---|---|
| With a 96 GB GPU carve-out on Linux, experts are not placed in VRAM | [Strata #9719](https://github.com/Niko1221/Strata/issues/9719) |
| CPU vision encoder + int8 KV cache misdescribes images | [Strata #9720](https://github.com/Niko1221/Strata/issues/9720) |
| `.strata` formats leave `</think>` in responses with thinking off | [Strata #9721](https://github.com/Niko1221/Strata/issues/9721) |
| Short requests cannot get through during a long prefill | [Strata #9740](https://github.com/Niko1221/Strata/issues/9740) |
| Linux WMMA prefill settings re-checked on 0.2.30 | [Strata #9633](https://github.com/Niko1221/Strata/issues/9633) (comment) |
| `.strata` image input works on Ryzen AI Max+ 395 | [Strata #9266](https://github.com/Niko1221/Strata/pull/9266) (comment) |
| `</think>` left in responses with thinking off | [Gufo #2041](https://github.com/gufo-org/gufo/issues/2041) |

## Discussion

The gap comes from what each engine is built for. Strata's strength is running models that do not fit in VRAM by splitting them across GPU, system memory, and SSD; running a 100B-class model on a 16 GB graphics card is where it shines. The EVO-X2 gives the GPU 96 GB, so Qwen4-35B-A3B fits entirely in VRAM. In that situation Strata's main advantage does not come into play, and Gufo, which is built specifically for the Ryzen AI Max+, shows its speed directly.

Strata still has strong points here. Its Ryzen AI Max+ 395 optimization speeds things up without changing a single bit of the output, and we confirmed that across 2,309 questions. The author's Windows prompt-processing numbers largely reproduce on Linux. The Linux setup issues above are reported and should get easier.

One lesson about measuring: had we stopped after the first two short queries, we would have concluded that Strata answers within seconds even during a long job. The difference only showed up because we kept sending queries for the whole duration of the long request.

Based on these results, our lab (IoT Media Laboratory) now runs Gufo 0.42.0 with Qwen4-35B-A3B on the EVO-X2.

## Methodology

- **Common server settings:** context 262,144 tokens, KV cache fp16, thinking off, `cache_prompt: false`. Each configuration was measured on a freshly restarted server. Section 1 used different settings, described there.
- **Strata GGUF:** engine `strata`, MTP `--spec 3 --spec-min-p 0.5`, all experts in VRAM (`--no-prefill-borrow --mmap-experts`, `STRATA_UMA_RESERVE_GIB=0`), conversation cache 0.
- **Strata `.strata`:** Compact v3 / Balanced v3 / Ultra from the Hugging Face repo `strata-engine/Qwen4-35B-A3B-Strata` (`7075570a`), engine `strata-q4-lite`, MTP `--spec 2` (Control default). Expert placement left at the engine default.
- **Token generation:** `vllm bench serve`, 200 ShareGPT prompts, seed 0, one warm-up request, one request at a time (c=1). Reported as total output tokens divided by total wall time, so prompt-reading time is included. All sampling parameters were sent explicitly: temperature 0.7, top_p 0.8, top_k 20, presence_penalty 1.5, min_p 0, repetition_penalty 1.0, frequency_penalty 0. One run per configuration; Compact off and FAST were run twice and differed by 0.1% and 1.0%.
- **Prompt processing:** temperature 0, `max_tokens=1`, three runs per length, median of the client-side throughput.
- **Engine-only runs (section 3):** `strata-q4-lite --prompts`, `--max-ctx 32768`, `--gen 128`, temperature 0, three prompts per length (4,090 and 16,377–16,378 tokens from ShareGPT text), median.
- **JamC-QA:** test split (2,309 questions), 3-shot from the dev split, `max_tokens=8`, temperature 0, thinking off, scored by the leading choice number. One run per configuration.
- **Section 1:** one run per configuration, context 524,288, KV fp16. Long request: thinking `high`, `max_tokens=1024`. Short queries: thinking off, `max_tokens=32`. Time to first token is measured on the first content token (Gufo sends a role-only event first).

All measurements, including configurations not shown above, are in [`data/results.md`](data/results.md). Figures were generated with [`scripts/make_figs.py`](scripts/make_figs.py).
