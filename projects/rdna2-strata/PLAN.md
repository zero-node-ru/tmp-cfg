# Implementation Plan (`rdna2-strata-booster`)

## Phase 1: Hardware & OS Environment
* Configure Ubuntu Linux with ROCm/HIP runtime (`rocm-hip-runtime`, `rocm-device-libs`).
* Enable RDNA 2 consumer GPU compatibility via `HSA_OVERRIDE_GFX_VERSION=10.3.0` (`gfx1032` -> `gfx1030`).
* Provision 32 GB NVMe swap (`/swapfile_strata`) with `vm.swappiness=10` for 3-tier MoE expert paging.

## Phase 2: Engine & Multi-Model Validation (16K Context, `--kv q4_0`)
* Benchmark `Qwen3.6-35B-A3B` (`UD-Q4_K_XL`), `Qwen3.8-Flash-Next Coder 125B` (`IQ1_M` & `Q2_0`), and `Qwen4-35B-A3B` (`UD-Q4_K_XL`, Strata `v0.1.73+`, `--vision cpu`).
* Record direct server throughput on `http://127.0.0.1:8080`.

## Phase 3: Sliding-Window Context Proxy & Release
* Build FastAPI reverse proxy (`proxy/proxy.py`, port `:8081` -> `:8080`) with `13,000`-token `cl100k_base` window trimming, `model` field stripping, and `<thought>` suppression.
* Package `README.md`, `SPEC.md`, `setup/amd-moe-booster.sh`, `proxy/`, and `launchers/` into `zero-node-ru/rdna2-strata-booster` and publish Habr technical breakdown.
