# Shared Knowledge Base & Memory
- Environment: OnePlus 6 (8/256), LineageOS + microG, Termux + Debian 13 proot.
- Sync bridge: Obsidian <-> /sdcard/AI_Workspace <-> zero-node-ru/tmp-cfg.
# Shared Knowledge Base & Memory

## Environment & Sync Bridge
- **Device:** OnePlus 6 (8GB/256GB), LineageOS + microG (unrooted)
- **Terminal:** Termux (F-Droid) -> Debian 13 (`proot-distro login debian`)
- **Sync Bridge:** Obsidian (`/sdcard/AI_Workspace`) <-> FUSE-safe polling daemon (`/root/watcher.sh`, autostart in `/root/.bashrc`) <-> `zero-node-ru/tmp-cfg`
- **Daemon Control:**
  - Start/Wake: `proot-distro login debian` + Termux notification `Acquire wakelock`
  - Stop/Sleep: `pkill -f watcher.sh` + `Release wakelock`

## Published Portfolio Repositories (`zero-node-ru`)
- **`zero-node-ru/tmcp` (v0.1.0 Published):** Token-Efficient Model Context Protocol (75–97% token reduction, dual-mode Rust CLI + `--mcp-server` stdio bridge, 4-layer `LoopGuard`, `>2KB` spill-to-disk, plus Tier 2 Zero-Text `u32` token-level & KV-cache/DeltaNet rollback spec).
  - Local repo path: `/root/tmcp-repo`
  - Topics: `rust`, `mcp`, `llm`, `ai-agents`, `token-optimization`, `local-llm`

## Active Queue
- **`RDNA2 Strata` (Next):** Package logs/configs for running 125B LLM on RDNA2 (8GB VRAM + 32GB RAM + NVMe, 16k context, speculative decoding ~24–29 tok/s) into `projects/rdna2-strata/` and publish public showcase repo.
