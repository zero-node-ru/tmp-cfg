#!/bin/bash
export HSA_OVERRIDE_GFX_VERSION=10.3.0
strata launch --family qwen36 --model ud-q4_k_xl --context 16k --kv q4_0 --port 8080
