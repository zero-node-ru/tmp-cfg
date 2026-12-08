# System Architecture Specification (`rdna2-strata-booster`)

## 1. Hardware & OS Baseline
* **OS:** Ubuntu Linux (x86_64)
* **CPU:** Intel Core i5-12400F (6C/12T) | **RAM:** 32 GB DDR4
* **GPU:** AMD Radeon RX 6650 XT (8 GB VRAM, RDNA 2 / `gfx1032`)
* **Storage:** NVMe SSD + `/swapfile_strata` (`32G`, `vm.swappiness=10`)

## 2. Compute & Memory Tiers
* **ROCm Override:** `HSA_OVERRIDE_GFX_VERSION=10.3.0` (`gfx1032` -> `gfx1030`).
* **L1 (8 GB VRAM):** Attention layers, `q4_0` KV-cache (`16K` context), `dflash2` draft weights, and hot MoE experts (up to 2,006 in 125B Q2_0).
* **L2 (32 GB RAM):** Primary MoE expert pool and routing tables.
* **L3 (32 GB NVMe Swap + `--mmap-experts`):** Overflow buffer without OOM kills.

## 3. Routing Modes & Verified Benchmarks (`16K`, `--kv q4_0`)
* **Direct (`http://127.0.0.1:8080`):** Native Strata C++/HIP backend (`v0.1.73+`).
* **Proxy (`http://127.0.0.1:8081`):** FastAPI sliding window (`13,000` tokens, `cl100k_base`), strips `model`, disables `<thought>`.

| Profile | Model | Quant | Size (Disk/Active) | `:8080` Direct | `:8081` Proxy | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `01` | `Qwen3.6-35B-A3B` | `UD-Q4_K_XL` | ~23.8 GB | `25.8–26.9 tok/s` | — | Clean RU/EN; fits VRAM+RAM |
| `02` | `Qwen3.8-Flash-Next Coder 125B` | `IQ1_M` | ~23 / 64.5 GB | `19.2–33.1 tok/s` | — | EN/Code intact; RU degrades |
| `03` | `Qwen3.8-Flash-Next 125B` | `Q2_0` | ~38 / 75 GB | `23.7–27.8 tok/s` | `27.8–43.9 tok/s` | Clean RU/EN; 2,006 exp + `dflash2` |
| `04` | `Qwen4-35B-A3B` | `UD-Q4_K_XL` | ~37.1 GB | `52.5–54.6 tok/s` | `~29.0 tok/s` | Strata `v0.1.73+`; `--vision cpu` |
