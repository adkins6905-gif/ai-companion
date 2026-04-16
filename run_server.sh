#!/bin/bash
cd /workspace/project/ai-companion
export PYTHONPATH=/workspace/project/ai-companion:$PYTHONPATH
python -m uvicorn app.api.main:app --host 0.0.0.0 --port 8000
