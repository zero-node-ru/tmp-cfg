#!/bin/bash
export HSA_OVERRIDE_GFX_tRERSION=10.3.0
strata launch --family qwen --model q2_0 --context 16k --kv q4_0 --port 8080
