# Quantization: the types, and what each one is for

**Target:** about 9 minutes. **Audience:** has downloaded or used a language model; no numerics background.
**Spoken text:** [`narration.py`](narration.py) is the source of truth. This file is the *visual plan* and the source list.

## Driving question
One model is offered as BF16, FP8, INT8, NF4, AWQ, GPTQ, Q4_K_M and MXFP4. Which one do you pick?

## Arc
The answer is built from three independent choices (scale granularity, number format, what you shrink), then the named methods are placed on top, each ending with a green "use it for" banner.

| Scene | Beat | Visual |
|---|---|---|
| S1_Hook | question | the wall of names; 140 GB against 80 GB and 24 GB |
| S2_Round | the basic move | four weights traced through INT8 then INT4; symmetric and asymmetric grids |
| S3_Outliers | the problem, pause and ponder | a number line stretched by one outlier; per tensor / channel / block |
| S4_Formats | where the levels sit | INT4, FP4 and NF4 number lines; FP16, BF16 and FP8 bit fields |
| S5_What | what gets quantized | weights, activations, KV cache; W4A16 and W8A8 |
| S6_EightBit | 8-bit methods | LLM.int8() split; SmoothQuant with numbers |
| S7_FourBit | 4-bit post-training | GPTQ and AWQ, each on a tiny example |
| S8_Local | local use | decoding Q4_K_M; file sizes |
| S9_Training | voiced objection | QLoRA, QAT, BitNet |
| S10_Blocks | hardware formats | MXFP4 and NVFP4 blocks |
| S11_KVCache | the cache | growth per token; KIVI |
| S12_Payoff | return to the question | "what are you short of?" table |

## Colour ledger
blue = original weights · teal = quantized codes and levels · yellow = the scale / the key idea · red = error, outliers, cost · purple = activations and KV cache · green = "use it for"

## The arithmetic
- 70 × 10⁹ weights × 2 bytes = 140 GB.
- INT8: s = 1.27 / 127 = 0.01. Codes 42, −127, 4, 81.
- INT4: s = 1.27 / 7 = 0.181. Codes 2, −7, 0, 4; back 0.363, −1.270, 0, 0.726.
- With the outlier: s = 12.7 / 7 = 1.81.
- MXFP4: 4 + 8/32 = 4.25 bits. NVFP4: 4 + 8/16 = 4.5 bits (plus one FP32 scale per tensor, ignored).
- KV cache, Llama 3.1 70B at 16 bits: 80 layers × 8 key/value heads × 128 × 2 (keys and values) × 2 bytes = 327,680 bytes per token; × 100,000 = 33 GB.

## Sources
The arXiv papers and the llama.cpp README were downloaded and searched or read in part while writing (December 2026). Rows marked *search summary* were only seen as web search results, so check those originals before relying on them.

| Claim in the video | Source |
|---|---|
| LLM.int8(): outliers from about 6.7B parameters, over 99.9% of values in 8-bit | [arXiv:2208.07339](https://arxiv.org/abs/2208.07339) |
| GPTQ: adjusts not-yet-quantized weights using second-order information | [arXiv:2210.17323](https://arxiv.org/abs/2210.17323) |
| SmoothQuant: moves quantization difficulty from activations to weights | [arXiv:2211.10438](https://arxiv.org/abs/2211.10438) |
| AWQ: protects salient channels, chosen by activation size | [arXiv:2306.00978](https://arxiv.org/abs/2306.00978) |
| QLoRA, NF4, 65B on a 48 GB GPU | [arXiv:2305.14314](https://arxiv.org/abs/2305.14314) |
| NF4 level values | [bitsandbytes `functional.py`](https://github.com/bitsandbytes-foundation/bitsandbytes/blob/main/bitsandbytes/functional.py), rounded to 4 places |
| E4M3 max 448, E5M2 max 57,344 | [arXiv:2209.05433](https://arxiv.org/abs/2209.05433) |
| MXFP4: 32 elements, 8-bit power-of-two scale | [arXiv:2310.10537](https://arxiv.org/abs/2310.10537) |
| BitNet b1.58: ternary, trained from scratch | [arXiv:2402.17764](https://arxiv.org/abs/2402.17764) |
| KIVI: 2-bit, keys per channel, values per token | [arXiv:2402.02750](https://arxiv.org/abs/2402.02750) |
| DeepSeek-V3 FP8 training | [arXiv:2412.19437](https://arxiv.org/abs/2412.19437) |
| gpt-oss: MoE weights in MXFP4, 80 GB and 16 GB | [arXiv:2508.10925](https://arxiv.org/abs/2508.10925) |
| GGUF sizes for Llama 3.1 8B | [llama.cpp quantize README](https://github.com/ggml-org/llama.cpp/blob/master/tools/quantize/README.md) |
| NVFP4: blocks of 16 with an FP8 E4M3 scale | [NVIDIA blog](https://developer.nvidia.com/blog/introducing-nvfp4-for-efficient-and-accurate-low-precision-inference) (*search summary*) |
| Gemma 3 27B: 54 GB to 14.1 GB with QAT | [Google Developers Blog](https://developers.googleblog.com/en/gemma-3-quantized-aware-trained-state-of-the-art-ai-to-consumer-gpus/) (*search summary*) |

## Simplifications
- The worked examples use a handful of weights; real groups are 32 or more.
- The GPTQ example pushes the whole error onto one neighbour. The real method spreads it over the remaining weights using an estimate of how the inputs correlate.
- The AWQ example shows one weight. The real method scales whole channels and searches for the scale.
- "M" in Q4_K_M: the exact per-tensor mix is llama.cpp's choice and can change.
- Formats and methods are separate things (GPTQ can target several bit widths). The video pairs each method with its most common use.
- Memory figures count weights only, except in the KV cache scene.
- Quality loss depends on the model and the task. The video gives no accuracy numbers.
