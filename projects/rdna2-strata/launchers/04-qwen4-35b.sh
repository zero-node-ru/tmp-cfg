#!/bin/bash
export HSA_OVERRIDE_GFX_tRERSION=10.3.0
strata launch --family qwen4-35b-a3b --model ud-q4_k_xl --context 16k --kv q4_0 --vision cpu --parallel 1 --tune skip --access local --port 8080
