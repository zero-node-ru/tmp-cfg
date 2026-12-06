# # tMCP (Token-Efficient Model Context Protocol) — Technical Specification

**Version:** 0.1.0-draft  
**Status:** Architecture & Core Rust MVP Ready  
**Author:** zero-node-ru  

---

## 1. Problem Statement & Motivation

Standard Model Context Protocol (MCP) and traditional Function Calling suffer from severe token inefficiency:
1. **Static Schema Bloat:** Loading 20–50 tool definitions in verbose JSON Schema consumes **3,000 to 15,000+ tokens** on every single request before the user even asks a question.
2. **Runtime JSON Overhead:** Verbose JSON wrappers, repeated parameter descriptions, and unpruned tool outputs (e.g., raw HTML or massive database dumps) quickly exhaust context windows and degrade reasoning quality.
3. **Text-Layer Bottleneck in Local Inference:** In local LLM engines, forcing the model to generate UTF-8 text/JSON for internal tool calls, detokenizing it, parsing JSON, and re-tokenizing results wastes compute and pollutes the KV-cache with intermediate noise.

**tMCP** solves this through a **Two-Tier Architecture**:
- **Tier 1 (Universal Wire Protocol & Rust Daemon):** A drop-in, ultra-compact Rust-signature & XML-tag protocol that reduces static prompt overhead by **75–90%** (~260 tokens) and works immediately with any cloud LLM (Claude, GPT, Gemini) or local runner (Ollama, vLLM, llama.cpp), as well as standard IDEs (Cursor, VS Code, Claude Desktop) via a single `--mcp-server` bridge.
- **Tier 2 (Native Zero-Text / Token-Level Engine):** A direct C++/Rust FFI/IPC integration into local inference engines (such as **Basalt / Strata**) using raw `u32` token IDs, Zero-Copy shared memory (`rkyv`), **KV-Cache & Recurrent State-Snapshot Rollback**, and a streaming headless browser/RAG pipeline (**Obscura**).

---

## 2. Tier 1 Specification: Compact Signature Wire & Rust Daemon

### 2.1. Prompt Footprint ("BIOS + Lazy Loading")
Instead of dumping all tool schemas upfront, the system prompt contains only a minimal **Core BIOS (~260 tokens)** listing compact Rust-like enum signatures and two discovery primitives:
- `load_cat { cat: String }` — dynamically injects compact signatures for a specific domain (`db`, `web`, `git`, `sys`, `net`).
- `load_skill { name: String }` — loads high-level multi-step playbooks/workflows on demand.

### 2.2. Wire Format (Tag-Based Stream Framing)
The model emits concise XML-like control blocks instead of JSON objects:
- **Tool Invocation (Model -> Daemon):**
  `<CMD>read_file { path: "src/main.rs", start_line: 1, end_line: 120 }</CMD>`
- **Execution Result (Daemon -> Model):**
  `<REP>1: fn main() {\n...</REP>`
- **Task Completion:**
  `<DONE>Summary of completed work.</DONE>`

### 2.3. Dual Execution Modes (Single Binary)
1. **Autonomous CLI Agent Mode (`tmcp "task"`):** Runs a native agentic loop directly against any OpenAI-compatible or Ollama endpoint with built-in streaming, retries, and context management.
2. **Universal MCP Bridge Mode (`tmcp --mcp-server`):** Exposes a **single lightweight tool (`tmcp_exec`)** over standard MCP `stdio` transport. This allows Cursor, Claude Desktop, and VS Code to access dozens of tools and background workers while paying the token cost of only one tiny schema.

### 2.4. Built-in Safety, Guardrails & Context Protection
- **LoopGuard (4-Layer Anti-Loop Engine):**
  1. Exact duplicate call detection (`hash(cmd + args)`).
  2. Semantic/prefix repetition blocking.
  3. Sliding-window oscillation detection (`A -> B -> A -> B`).
  4. Hard circuit breaker on consecutive identical tool failures.
- **Context Overflow Protection (`> 2 KB` Guard):** Any tool output exceeding 2048 bytes is automatically flushed to `.tmcp_tmp/<uuid>.out`, returning only a concise head/tail preview + file path so the model can inspect slices via `read_file` without blowing up the context window.
- **Async Background Task Queue (`tokio`):** Long-running commands (`cargo build`, test suites, crawlers) run asynchronously via `spawn_task` and are polled via `task_status` without blocking the agent loop.
- **Safe Data Operations:** Dedicated primitives like `pg_dump` stream database exports directly to disk rather than dumping megabytes of SQL into LLM context.

