# The Shoreline Problem: HBM and the edge of a chip

**Target:** about 7 minutes. **Audience:** has heard of GPUs and AI models; no chip design background.
**Spoken text:** [`narration.py`](narration.py) is the source of truth. This file is the *visual plan* and the source list.

## Driving question
An H100 does about 2 × 10¹⁵ operations a second. Why can it write only about 48 tokens a second for one user of a 70B model?

## Arc
| Scene | Beat | Visual |
|---|---|---|
| S1_Hook | question | chip, two numbers, yellow coastline |
| S2_ReadEverything | setup, problem made visible, objection (batching) | weights flowing to the chip; 0.07 ms vs 21 ms bars; t ≥ M/B |
| S3_HBM | what HBM is | side view: DRAM stack, vias, interposer |
| S4_Shoreline | the limit, pause and ponder | top view to scale: 26 × 33 mm die, 3 + 3 stacks |
| S5_AreaVsEdge | key insight | doubling a square; two joined dies; B = L × d |
| S6_PerMillimeter | way out 1 | more wires; custom base die |
| S7_GoUp | way out 2 | memory on top; temperatures |
| S8_Elsewhere | way out 3 | optics; wafer-scale SRAM |
| S9_Payoff | return to the question | the two equations |

## Colour ledger
blue = compute (area) · teal = memory · yellow = shoreline / bandwidth · red = limits and costs · purple = other links · green = ways out

## The arithmetic
- Read time: 70 GB ÷ 3.35 TB/s = 20.9 ms, so at most 47.9 tokens/s.
- Math time: 2 ops × 70 × 10⁹ ÷ 1,979 × 10¹² ops/s = 0.07 ms. Ratio about 295.
- Joined dies: 2 × (33 + 52) = 170 mm against 2 × 2 × (26 + 33) = 236 mm; 170 ÷ (2 × (26 + 33)) = 1.44.
- HBM3E: 1,024 bits × 9.6 Gb/s = 1.23 TB/s per stack. HBM4: 2,048 × 8 Gb/s = 2.05 TB/s.

## Sources
**Checked only through web search summaries (December 2026).** The pages themselves could not be opened from the session that wrote this, so each link is where the search pointed, not something read in full. Confirm against the originals before relying on a number.

| Claim in the video | Source |
|---|---|
| H100 SXM: 80 GB, 3.35 TB/s, 1,979 TFLOPS dense FP8 | [NVIDIA H100 page](https://www.nvidia.com/en-us/data-center/h100/) (lists 3,958 with sparsity; dense is half) |
| GH100 die 814 mm², six HBM sites, five active on SXM | [NVIDIA Hopper architecture blog](https://developer.nvidia.com/blog/nvidia-hopper-architecture-in-depth/) |
| Reticle limit 26 × 33 mm = 858 mm² | standard lithography field; the search confirmed the ~858 mm² figure |
| HBM sits against the die edge, usually on two sides, I/O on the others | [SemiAnalysis, Scaling the Memory Wall](https://newsletter.semianalysis.com/p/scaling-the-memory-wall-the-rise-and-roadmap-of-hbm) |
| Stack footprint about 10 to 13 mm by 11 mm | [ServeTheHome, SK hynix at Hot Chips 2026](https://www.servethehome.com/sk-hynix-hbm-packaging-at-hot-chips-2026/) |
| HBM4: 2,048 bits, 8 Gb/s, about 2 TB/s | [JEDEC JESD270-4, as summarised here](https://www.itechguides.com/hbm4-key-facts-2-tb-s-bandwidth-and-ai-gpu-compatibility/) |
| RTX 5090: 1.79 TB/s | [NVIDIA RTX 5090 page](https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5090.html) |
| Blackwell: two reticle-sized dies, eight HBM3E stacks, 8 TB/s | [AnandTech](https://www.anandtech.com/show/21310) |
| Marvell custom HBM: up to 25% more compute area, up to 70% less interface power | [Marvell, 10 Dec 2024](https://investor.marvell.com/news-events/press-releases/detail/117/marvell-announces-breakthrough-custom-hbm-compute-architecture-to-optimize-cloud-ai-accelerators) |
| HBM on GPU: 69.1 °C → 141.7 °C → 70.8 °C, 28% penalty at half clock | [imec IEDM 2025 study, reported here](https://www.eenewseurope.com/en/imec-tackles-thermal-limits-in-3d-hbm-on-gpu-architectures/) |
| Cerebras WSE-3: 44 GB SRAM, 21 PB/s | [IEEE Spectrum](https://spectrum.ieee.org/amp/cerebras-chip-cs3-2667497526) |

## Simplifications
- The 48 tokens/s figure is a ceiling for plain decoding. Speculative decoding can beat it; real software lands below it.
- The math time uses peak throughput, which real kernels don't reach.
- The top views are sketches. Real packages place stacks with some overhang and spacing.
- "Area doubles, shoreline grows 44%" assumes two full 26 × 33 mm dies joined on the 33 mm edge.
- Capacity, power delivery and packaging yield also limit how many stacks fit. The video covers only the edge.
