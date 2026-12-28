"""Narration for the LLM quantization video, the single source of truth.

Each scene is a list of beats. Each beat is one spoken chunk; the scene code
plays the animations for that beat while it is being spoken.
See script.md for the visual plan and sources.
"""

NARRATION = {
    # ── 1. Hook ─────────────────────────────────────────────────────────
    "S1_Hook": [
        "Go to download a language model, and you'll often find the same model offered many times over. "
        "BF16. FP8. INT8. NF4. AWQ. GPTQ. Q4_K_M. MXFP4.",
        "All of them answer one problem. Seventy billion weights at sixteen bits each is a hundred and "
        "forty gigabytes. A big data center GPU holds eighty. A good gaming card holds twenty four.",
        "Quantization means storing those numbers with fewer bits. So which kind should you use? "
        "To answer that, we need to see what each one gives up.",
    ],
    # ── 2. The basic move ───────────────────────────────────────────────
    "S2_Round": [
        "Start with four weights. Eight bit integers can only be whole numbers, "
        "from minus one hundred twenty seven up to one hundred twenty seven.",
        "So we pick a scale. Divide the largest size, one point two seven, by one hundred twenty seven. "
        "Each step is worth zero point zero one. Divide every weight by the step, and round.",
        "To use a weight, multiply its integer by the scale. What comes back is very close. "
        "That small gap is the quantization error.",
        "Now try four bits, which leaves only fifteen levels, from minus seven to seven. "
        "The steps are much wider, and the errors grow. The small weight has vanished to zero.",
        "This version is called symmetric, because zero stays at zero. "
        "If the values are lopsided, say all positive, you can also store a zero point that slides "
        "the grid over them. That's asymmetric quantization.",
    ],
    # ── 3. Outliers and granularity ─────────────────────────────────────
    "S3_Outliers": [
        "Here's where the simple recipe breaks. Add one unusually large value, twelve point seven, "
        "to the same group.",
        "The scale has to stretch to reach it. Each step is now ten times wider, "
        "and at four bits, almost every other weight rounds to zero.",
        "One number has ruined the resolution for all the rest. What would you change? Take a moment.",
        "Don't share one scale so widely. Give each row its own, or better, each small block of weights. "
        "An outlier then only damages its own block.",
        "This choice is called granularity. One scale per tensor is cheapest and crudest. "
        "One per channel is better. One per block of thirty two or so is better still, "
        "and costs a little extra memory for all those scales.",
    ],
    # ── 4. Number formats ───────────────────────────────────────────────
    "S4_Formats": [
        "The second choice is the number format: where the available levels sit. "
        "Integers space them evenly.",
        "Floating point spends some bits on an exponent. So the levels are dense near zero, "
        "and spread out further away. That suits neural networks, where most values are small.",
        "At sixteen bits there's FP16, and BF16, which trades precision for a much wider range. "
        "BF16 is the usual starting point. Training and full quality inference live here.",
        "At eight bits, FP8 comes in two flavors. E4M3 has more precision. E5M2 has more range, "
        "which has made it a common choice for gradients.",
        "At four bits there are only sixteen codes, so placement matters a lot. "
        "NF4 spaces its levels to match a bell curve, so they crowd where the weights crowd.",
    ],
    # ── 5. What gets quantized ──────────────────────────────────────────
    "S5_What": [
        "The third choice is what you shrink. A model holds weights. Running it produces activations. "
        "And while it writes, it keeps a memory of the conversation, the KV cache.",
        "Weight only quantization, such as W4A16, stores weights in four bits and does the math in sixteen. "
        "It saves memory. And because writing one token at a time mostly waits on memory, "
        "it often speeds that up too.",
        "Quantizing activations as well, such as W8A8, lets the hardware do the multiplications "
        "themselves in low precision. That raises throughput for long prompts and big batches.",
    ],
    # ── 6. Making 8-bit work ────────────────────────────────────────────
    "S6_EightBit": [
        "But activations in large models have nasty outliers, in the same few channels again and again. "
        "Here are two ways around that.",
        "LLM int eight splits the work. The few outlier channels are multiplied in sixteen bits, "
        "everything else in eight. Over ninety nine point nine percent of values stay in eight bits.",
        "SmoothQuant moves the problem instead. Divide a troublesome activation channel by ten, "
        "and multiply its matching weights by ten. The product is exactly the same, "
        "but now both sides are easy to round.",
        "Use these eight bit methods, or plain FP8, when you're serving many users "
        "and want more throughput with very little loss in quality.",
    ],
    # ── 7. Smarter 4-bit ────────────────────────────────────────────────
    "S7_FourBit": [
        "Going down to four bits, simply rounding each weight starts to hurt. "
        "Two weights of zero point four both round to zero. Their sum should be zero point eight. "
        "We got nothing.",
        "GPTQ rounds weights a few at a time, and adjusts the ones still waiting to absorb the error. "
        "Round the first to zero. Push its lost zero point four onto the second, "
        "which now rounds to one. The output is close again.",
        "AWQ notices that not all weights matter equally. Channels that meet large activations "
        "affect the output most. So it scales those weights up before rounding, "
        "which protects their detail.",
        "Both work on an already trained model, using a small sample of text, with no retraining. "
        "Use them to fit a big model on a single GPU. In the usual weight only setup, "
        "the math still runs in sixteen bits.",
    ],
    # ── 8. Local: GGUF ──────────────────────────────────────────────────
    "S8_Local": [
        "On a laptop, you'll usually meet GGUF, the file format of llama.cpp. "
        "Its names look cryptic, so let's decode one.",
        "In Q4_K_M, the four is the nominal bit width. K means the K quant family, "
        "which gives small blocks of weights their own scales. M means a medium mix, "
        "where some sensitive layers get more bits.",
        "So the average is closer to five bits than four. An eight billion parameter model "
        "drops from about fifteen gigabytes to under five.",
        "This is the choice for CPUs, Macs, and consumer GPUs. It can even split a model "
        "between graphics memory and ordinary memory.",
    ],
    # ── 9. Fine-tuning and QAT ──────────────────────────────────────────
    "S9_Training": [
        "Now, you might ask: can we also train in four bits? Here's the trouble. "
        "A training update is tiny compared with the gap between levels. "
        "Add it, round, and the weight hasn't moved.",
        "QLoRA sidesteps this. Freeze the big model in NF4, and train only small add on matrices "
        "in higher precision. Its authors fine tuned a sixty five billion parameter model "
        "on a single forty eight gigabyte GPU.",
        "Quantization aware training solves a different problem. While still training, "
        "pretend to round in the forward pass, but apply updates to a precise copy. "
        "The model learns weights that survive rounding.",
        "Google reports that this shrinks its twenty seven billion parameter Gemma 3 from fifty four "
        "gigabytes to about fourteen, small enough for a gaming card. The catch: it needs a training run.",
        "BitNet goes to the extreme. Every weight is minus one, zero, or one, about one point five "
        "eight bits. It's trained that way from the start, because squeezing an ordinary model down "
        "that far loses a lot of accuracy. Think of it as a direction for very cheap hardware.",
    ],
    # ── 10. Hardware block formats ──────────────────────────────────────
    "S10_Blocks": [
        "The newest formats build the block idea into the hardware. In MXFP4, thirty two four bit values "
        "share one scale. That works out to four and a quarter bits per weight.",
        "NVIDIA's NVFP4 uses blocks of sixteen, with a finer scale: four and a half bits per weight. "
        "OpenAI's open weight gpt-oss models ship most of their weights in MXFP4.",
        "Use these when your chips support them natively. Then four bits can speed up the math, "
        "not only save memory.",
    ],
    # ── 11. The KV cache ────────────────────────────────────────────────
    "S11_KVCache": [
        "One thing still keeps growing. The KV cache adds entries with every token, for every user. "
        "With long documents or big batches, it can rival the weights themselves.",
        "So we can quantize it too. Eight bits is a common, gentle choice. A method called KIVI "
        "gets down to two bits, by giving each channel of the keys, and each token of the values, "
        "its own scale and zero point.",
        "Reach for this when long context or many users are what run you out of memory.",
    ],
    # ── 12. Payoff ──────────────────────────────────────────────────────
    "S12_Payoff": [
        "So which one should you pick? Ask what you're short of.",
        "Training a model? BF16, or FP8 on recent hardware. DeepSeek V3 was trained largely in FP8. "
        "Fine tuning on one GPU? QLoRA.",
        "Serving many users? FP8 or INT8, and the four bit block formats if your chips have them. "
        "Fitting a big model on one GPU? AWQ or GPTQ. On a laptop? GGUF. "
        "Running out of room for context? Quantize the KV cache.",
        "And whichever you choose, test it on your own task. A model can look fine in casual chat, "
        "and still get worse at math or code.",
        "Fewer bits, a smart scale, and levels in the right places. "
        "That's what all those names are about.",
    ],
}

SCENE_ORDER = list(NARRATION.keys())
