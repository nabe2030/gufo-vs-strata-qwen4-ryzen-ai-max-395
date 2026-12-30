# Gufo vs Strata on Ryzen AI Max+ 395 (Linux): Qwen4-35B-A3B, same GGUF

> **Measured 2026-12-30 with Gufo 0.45.0 and Strata 0.2.46.** Both engines ship new releases almost every week, so these numbers may not hold for later versions.
> Previous round (2026-12-13, Gufo 0.42.0 and Strata 0.2.30): [docs/2026-12-13.md](docs/2026-12-13.md). Japanese version: [Qiita](https://qiita.com/nabe2030/items/20163d939f413455aaf4).

We run the same model, Qwen4-35B-A3B, from the same GGUF file (Unsloth `UD-Q4_K_XL`) on two local inference engines, [Gufo](https://github.com/gufo-org/gufo) and [Strata](https://github.com/Niko1221/Strata). The machine is a GMKtec EVO-X2 mini PC (AMD Ryzen AI Max+ 395, Strix Halo / gfx1151) with Ubuntu 26.04. In the 17 days since the previous round, Gufo had 3 releases and Strata had 16, so we measured both again.

## TL;DR

- **Gufo is still faster.** Token generation: 98.5 tok/s for Gufo, 67.1 for Strata with its default settings. Prompt processing at ~13K tokens: 3,525 vs 2,047 tok/s.
- **Strata closed much of the prompt-processing gap.** Gufo was more than 4× faster on Dec 13, against a hand-tuned Strata. It is now 1.7–1.8× faster, against Strata's defaults.
- **Strata no longer needs manual settings for one request at a time.** All experts go to VRAM and the Ryzen AI Max+ 395 optimization is on by default. The workarounds from our previous round are not needed for this.
- **Only Gufo stays responsive during a long request.** While it reads a ~515K-token prompt, short queries get their first token within 2 seconds. With Strata, the first two get through, and from the third one on they wait until the long prompt has been read.
- **Use the GGUF rather than `.strata` Compact on this machine.** With default settings, the GGUF was faster and scored 2.2 points higher on JamC-QA.

## What changed since December 13

| | Dec 13: Gufo 0.42.0, Strata 0.2.30 | Dec 30: Gufo 0.45.0, Strata 0.2.46 |
|---|---:|---:|
| Gufo, token generation | 82.9 tok/s | **98.5** (+19%) |
| Gufo, prompt processing (~13K) | 3,196 tok/s | **3,525** (+10%) |
| Strata GGUF out of the box, token generation | 44.0 tok/s | **67.1** (1.5×) |
| Strata GGUF out of the box, prompt processing (~13K) | 390 tok/s | **2,047** (5.2×) |
| Gufo, ~515K-token request | 214 s | **193 s** |
| Strata GGUF, ~515K-token request (best measured) | 1,360 s (off) | **477 s** (EXACT) |

"Out of the box" means no manual tuning. On Dec 13 we ran that setup with the optimization off, and part of the experts ended up in system RAM. As a control, we re-ran Gufo 0.42.0 on Dec 30: every number was within 1% of the Dec 13 value.

## Running Strata on Linux with a Ryzen AI Max+ 395

1. **Use 0.2.46 or later, and skip 0.2.45.** According to the release notes, 0.2.45 shipped a ROCm library that crashes Linux AMD engines at startup, and 0.2.46 replaces it.
2. **For one request at a time, keep the defaults.** You no longer need `--no-prefill-borrow`, `--mmap-experts` or `STRATA_UMA_RESERVE_GIB=0`. We measured it on a 96 GB GPU / 32 GB system BIOS split: all 10,240 experts were in VRAM.
3. **For two slots with a long context, check where the experts are.** With two 524K slots and Compact, the engine still sized its cache from system RAM: 24% of the experts stayed out of VRAM while 59 GiB of it was free. Look for `slots=` in the engine's `strata start:` log line; `10240/10240/10240` means everything is in VRAM. If it shows fewer, set `STRATA_UMA_RESERVE_GIB=0`: with it, all Compact experts were in VRAM. With two 262K slots the problem does not occur. It is tracked in [Strata #12545](https://github.com/Niko1221/Strata/issues/12545).
4. **There is little reason to use FAST.** With the default int8 KV cache, EXACT already reads prompts as fast as FAST with fp16. FAST generated tokens 4% faster, but it changes the output.

## Setup

| | Gufo | Strata |
|---|---|---|
| Version | 0.45.0 (`3b440f2`), official runtime image | 0.2.46 (`d339af1`), engine 0.1.98 |
| Model file | Unsloth `UD-Q4_K_XL` | same file; also Compact, Balanced, Ultra (`.strata`) |
| Drafting | MTP | MTP |

**Hardware:** GMKtec EVO-X2, Ryzen AI Max+ 395, Radeon 8060S, 128 GB memory split in BIOS as 96 GB for the GPU and 32 GB for the system. Both engines ran as Kubernetes GPU pods.

**Strata configurations:**

| Name | Optimization (`STRATA_HALO_Q4`) | KV cache | Purpose |
|---|---|---|---|
| **Default** | EXACT | int8 | matches what Strata now does by default |
| Off | none | fp16 | same settings as our Dec 13 comparison |
| EXACT | described by the author as not changing the output | fp16 | same as Dec 13 |
| FAST | faster, but the output changes | fp16 | same as Dec 13 |

## Results

### 1. Token generation

![Token generation speed](figs/2026-12-30/fig1_generation.png)

| GGUF | Dec 13 | Dec 30 | Change |
|---|---:|---:|---:|
| **Gufo** | 82.9 tok/s | **98.5 tok/s** | +19% |
| **Strata Default** | — | **67.1** | — |
| Strata Off | 60.7 | 63.4 | +4% |
| Strata EXACT | 58.5 | 65.2 | +12% |
| Strata FAST (output changes) | 62.9 | 69.6 | +11% |

Gufo generates tokens about 1.5× as fast as Strata with its defaults. These numbers include the time to read each prompt.

### 2. Prompt processing

![Prompt processing speed](figs/2026-12-30/fig2_prompt.png)

| GGUF, tok/s (Dec 13 in parentheses) | ~3K tokens | ~13K | ~59K |
|---|---:|---:|---:|
| **Gufo** | **3,540** (3,183) | **3,525** (3,196) | **3,444** (3,155) |
| **Strata Default** | **1,963** | **2,047** | **2,014** |
| Strata Off | 707 (741) | 681 (722) | 651 (692) |
| Strata EXACT | 1,511 (745) | 1,461 (738) | 1,403 (724) |
| Strata FAST (output changes) | 1,967 (1,536) | 2,040 (1,610) | 1,998 (1,574) |

EXACT made almost no difference to GGUF prompt processing in 0.2.30. In 0.2.46 it doubles the speed. Reading a 50K-token prompt from scratch now takes about 15 s on Gufo and 25 s on Strata, compared with 16 s and 72 s on Dec 13.

### 3. Short queries during a long request

We sent one ~515K-token request asking for three values from a ledger. Five seconds later, and then every 30 seconds, we sent a short query and measured its time to first token. Both engines were set up for two concurrent requests with a 524,288-token context. The script is [`scripts/mixed.py`](scripts/mixed.py).

![A long request and short queries](figs/2026-12-30/fig3_mixed.png)

| Configuration | Long request: correct | Long request: time | Short queries while reading | Short query: time to first token |
|---|---|---:|---:|---|
| **Gufo 0.45.0** | 3/3 | **193 s** | 7 | 0.25–1.65 s (median 0.47 s) |
| **Strata GGUF, EXACT** | 3/3 | **477 s** | 16 | first 2: 1.1–1.4 s; other 14: 26–407 s (median of all 188 s) |
| Strata Compact, EXACT | 3/3 | 502 s | 17 | first 2: 1.4–3.7 s; other 15: 23–432 s (median of all 199 s) |
| Strata GGUF, off | 3/3 | 1,387 s | 46 | first 2: 1.3–2.6 s; other 44: 56–1,319 s (median of all 659 s) |

Strata's waits are shorter than before because the long prompt is read faster. The pattern is the same: in the source of 0.2.46, a long request still gives way at most twice by default, so the third short query waits for the prompt to finish. This is tracked in [Strata #9740](https://github.com/Niko1221/Strata/issues/9740).

On Dec 13, no short query got through while Compact was reading. Now that Compact runs on the main engine, the first two do. In the Compact run, 24% of the experts were in system RAM (see [the setup notes](#running-strata-on-linux-with-a-ryzen-ai-max-395)). We repeated it with a [candidate fix](https://github.com/MarrasFederico/Strata/commit/4aea35955dd96cdd2b9a8f2bfa8e0a1bec73d06d) that puts all of them in VRAM. It took 494 s instead of 502 s, too small a difference to call from one run each, and short queries still waited from the third one on.

### 4. Strata's own `.strata` formats

![Speed of the .strata formats](figs/2026-12-30/fig4_tiers.png)

| tok/s (Dec 13 in parentheses) | Token generation | ~3K tokens | ~13K | ~59K |
|---|---:|---:|---:|---:|
| GGUF Default, for reference | 67.1 | 1,963 | 2,047 | 2,014 |
| Compact Default | 60.5 | 1,857 | 1,934 | 1,912 |
| Balanced Default | 57.1 | 1,778 | 1,854 | 1,836 |
| Ultra Default | 55.6 | 1,620 | 1,860 | 1,839 |
| Compact EXACT, KV fp16 | 60.1 (63.4) | 1,321 (811) | 1,399 (770) | 1,342 (752) |
| Compact FAST, KV fp16 (output changes) | 62.0 (71.7) | 1,849 (1,721) | 1,907 (1,491) | 1,865 (1,458) |

On Dec 13, Compact was the fastest way to run this model on Strata. It now reads prompts faster than it did, but generates tokens more slowly: 5% with EXACT and 14% with FAST.

Two things changed at once, and we have not separated them. The `.strata` formats moved from a separate engine (`strata-q4-lite`) to the main engine in 0.2.33 and 0.2.34. Strata's default draft setting for them on this GPU also went from `--spec 2` to `--spec 4`. Each column uses the default of its version.

### 5. Accuracy (JamC-QA)

JamC-QA is a 4-choice benchmark on Japanese culture and institutions (2,309 questions).

![JamC-QA accuracy](figs/2026-12-30/fig5_jamcqa.png)

| Configuration | Dec 13 (0.2.30) | Dec 30 (0.2.46) |
|---|---:|---:|
| Strata GGUF Default | — | **54.31%** (1,254) |
| Strata GGUF Off | 54.01% (1,247) | 53.96% (1,246) |
| Strata Compact Default | — | 52.10% (1,203) |
| Strata Compact Off | 53.01% (1,224) | — |
| Gufo 0.42.0, for reference | 53.44% (1,234) | not re-measured |

- **The GGUF scores did not change between versions**, although 61 of the 2,309 responses did (0.2.30 Off vs 0.2.46 Off).
- **Compact scored 2.2 points below the GGUF** with default settings (McNemar's test, p = 0.015).
- **`</think>` still leaks into some responses with thinking off:** 54 of 2,309 for Compact, 1 for the GGUF. We score the leading choice number, so this did not affect accuracy.
- **Gufo was not re-measured.** Its 0.45.0 release notes describe the Qwen4 prompt-processing speedup as bit-exact. In our section 3 runs, the 8 temperature-0 requests common to 0.42.0 and 0.45.0 returned identical text. That is a small sample.

On Dec 13, EXACT and Off gave identical answers to all 2,309 questions. We did not repeat that test. In the section 3 runs on 0.2.46, 4 of the 16 short answers common to Off and EXACT differed in wording. We have not looked into the cause.

### 6. Image input

On 0.2.30, Strata described a trade-show booth as "vegetables and fruit in a refrigerator" when the vision encoder ran on the CPU with an int8 KV cache. With 0.2.46, the same photo and settings gave a correct description in every run. So did a construction-site photo, and so did the GPU encoder. We tested only these two photos.

## Status of our upstream reports

| Finding | Report | Status on 2026-12-30 |
|---|---|---|
| Experts not placed in VRAM with a 96 GB GPU carve-out on Linux | [Strata #9719](https://github.com/Niko1221/Strata/issues/9719) | Closed as fixed in 0.2.45. Confirmed on 0.2.46 for one request at a time |
| Same problem with two 524K slots | [Strata #12545](https://github.com/Niko1221/Strata/issues/12545) | Open. A [candidate fix](https://github.com/MarrasFederico/Strata/commit/4aea35955dd96cdd2b9a8f2bfa8e0a1bec73d06d) worked in our test; not in a release yet |
| CPU vision encoder with int8 KV cache misdescribes a photo | [Strata #9720](https://github.com/Niko1221/Strata/issues/9720) | Open. No longer reproduces for us |
| `</think>` left in `.strata` responses with thinking off | [Strata #9721](https://github.com/Niko1221/Strata/issues/9721) | Open. Still reproduces |
| Short requests wait during a long prefill | [Strata #9740](https://github.com/Niko1221/Strata/issues/9740) | Open. Still happens from the third request on |
| `</think>` left in responses with thinking off | [Gufo #2041](https://github.com/gufo-org/gufo/issues/2041) | Closed as not planned |

## Which one to use

For a single mini PC that serves long coding prompts and quick questions at the same time, we recommend Gufo. Our lab runs Gufo 0.45.0 with Qwen4-35B-A3B on this machine.

For one request at a time, Strata has become a reasonable choice, and it now works well without tuning.

## Methodology

- **Common settings:** context 262,144 tokens, thinking off, `cache_prompt: false`. The server was restarted before each configuration. Section 3 used the settings described there, with KV fp16 for Strata.
- **Token generation:** `vllm bench serve`, 200 ShareGPT prompts, one request at a time, one run. Total output tokens divided by total wall time. Sampling parameters were sent explicitly: temperature 0.7, top_p 0.8, top_k 20, presence_penalty 1.5, min_p 0, repetition_penalty 1.0, frequency_penalty 0.
- **Prompt processing:** temperature 0, `max_tokens=1`, three runs per length, median of the client-side speed.
- **JamC-QA:** 3-shot, `max_tokens=8`, temperature 0, one run, scored by the leading choice number.
- **Model files:** the same GGUF files as on Dec 13, from before Unsloth updated the MTP weights. Newer files may give different speeds.
- **Strata preparation files:** reused from Dec 13 for the GGUF. The `.strata` files were converted for the new engine with the tools shipped in 0.2.46. A fresh install may differ slightly.

All measurements are in [`data/results-2026-12-30.md`](data/results-2026-12-30.md). The figures were generated with [`scripts/make_figs_2026-12-30.js`](scripts/make_figs_2026-12-30.js).
