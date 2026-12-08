# Tasks (`rdna2-strata-booster`)

## Milestone 1: Environment & Benchmarks
- [x] Configure ROCm/HIP (`HSA_OVERRIDE_GFX_VERSION=10.3.0`) and 32 GB NVMe swap (`vm.swappiness=10`)
- [x] Benchmark 4 MoE models on RX 6650 XT (8 GB VRAM) + 32 GB DDR4 (`:8080` direct)
- [x] Build and verify FastAPI sliding-window proxy (`:8081`)

## Milestone 2: Repository & Article Release
- [x] Write `SPEC.md`, `README.md`, `setup/amd-moe-booster.sh`, `proxy/`, and `launchers/`
- [ ] Push `rdna2-strata-booster` repository to `https://github.com`
- [ ] Publish Habr technical article with verified benchmarks and repo links
