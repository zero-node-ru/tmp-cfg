# rdna2-strata-booster

Setup scripts, FastAPI context proxy, and verified benchmarks for running **35B–125B MoE LLMs** locally on **AMD Radeon RX 6650 XT (8 GB VRAM, `gfx1032`)** + **32 GB DDR4 RAM** on Ubuntu Linux.

Powered by **[Strata Engine](https://github.com/Niko1221/Strata)**, `HSA_OVERRIDE_GFX_VERSION=10.3.0`, and a **32 GB NVMe swap buffer** (`vm.swappiness=10`), achieving up to **54.6 tok/s** on `Qwen4-35B-A3B` (`UD-Q4_K_XL`) and **27.8–43.9 tok/s** on `Qwen3.8-Flash-Next 125B` (`Q2_0`).

## Benchmarks (`16K` Context, `--kv q4_0`)

Bench: **i5-12400F (6C/12T)**, **32 GB DDR4**, **RX 6650 XT (8 GB)**, **NVMe SSD + 32 GB swap**, **Ubuntu**.

| Profile | Model | Quant | Footprint | Direct `:8080` | Proxy `:8081` | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `01` | `Qwen3.6-35B-A3B` | `UD-Q4_K_XL` | ~23.8 GB | **25.8–26.9 tok/s** | — | Clean RU/EN; fits in VRAM + RAM |
| `02` | `Qwen3.8-Flash-Next Coder 125B` | `IQ1_M` | ~23 / 64.5 GB | **19.2–33.1 tok/s** | — | Strong EN/Code; 1.5-bit degrades Cyrillic |
| `03` | `Qwen3.8-Flash-Next 125B` | `Q2_0` | ~38 / 75 GB | **23.7–27.8 tok/s** | **27.8–43.9 tok/s** | Clean RU/EN; 2,006 VRAM experts + `dflash2` |
| `04` | `Qwen4-35B-A3B` | `UD-Q4_K_XL` | ~37.1 GB | **52.5–54.6 tok/s** | **~29.0 tok/s** | Strata `v0.1.73+`; `--vision cpu` |

## Quick Start

1. **Environment setup** (ROCm/HIP, `HSA_OVERRIDE_GFX_VERSION=10.3.0`, 32 GB NVMe swap, `vm.swappiness=10`):
   ```bash
   git clone https://github.com/zero-node-ru/rdna2-strata-booster.git
   cd rdna2-strata-booster
   sudo bash setup/amd-moe-booster.sh && source ~/.bashrc
   ```
2. **Download models** via **[Strata Engine](https://github.com/Niko1221/Strata)** (`v0.1.73+`):
   ```bash
   export HSA_OVERRIDE_GFX_VERSION=10.3.0
   strata models && chmod +x launchers/*.sh
   ```
3. **Run direct server (`http://127.0.0.1:8080`)** for maximum speed (`52.5–54.6 tok/s`):
   ```bash
   ./launchers/04-qwen4-35b.sh
   ```
4. **Optional sliding-window proxy (`http://127.0.0.1:8081`)** (`13K` window, strips `model`, disables `<thought>`):
   ```bash
   python3 proxy/proxy.py
   ```

## Credits
* Built on **[Strata Engine](https://github.com/Niko1221/Strata)** by **[Niko1221](https://github.com/Niko1221)** — thanks for the native C++/HIP RDNA 2 backend, `--mmap-experts`, `q4_0` KV-cache, and `dflash2` speculative decoding.
