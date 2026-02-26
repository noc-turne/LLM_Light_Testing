# AGENTS.md

## Cursor Cloud specific instructions

### Project overview

This is an LLM inference testing pipeline (Python). It sends prompts to OpenAI-compatible endpoints and generates performance/response summary Excel reports. See `README.md` for full docs (in Chinese).

### Key components

| Component | Entry point | Purpose |
|---|---|---|
| Main testing client | `start_testing.py` | Sends prompts to LLM endpoints, collects results |
| VLM testing (BETA) | `vlm/start_testing_vlm.py` | Vision-language model testing |
| Conversation tree | `conversation_tree/generate_conversation_tree.py` | DFS-based conversation generation |
| GPU monitor server | `start_server_gpu_monitor.py` | Flask server exposing `/gpu_info` (requires NVIDIA GPU + `pynvml`) |

### Dependencies

- **Client side**: `pip install -r requirements-client.txt` (httpx, pandas, aiohttp, openpyxl)
- **Server side**: `pip install -r requirements-server.txt` (vllm, flask) — requires NVIDIA GPU
- **Conversation tree extras** (not in requirements files): `openai`, `requests`

### Running the testing pipeline

1. Configure `config.json` with model endpoints (see README for schema)
2. Place prompt files in `load_path` directory
3. Run `python start_testing.py`

### Known gotchas

- **No GPU in Cloud VM**: `vllm` and `pynvml` cannot be installed/used. Only install client-side deps + flask.
- **Argument order bug**: In `start_testing.py`, the direct call to `main()` on line 201 (no-GPU path) swaps `eval_dict` and `save_response` arguments vs the function signature on line 146. The GPU-monitoring path via `combined_run()` (line 199) works correctly. When testing locally with a mock server, include `gpu_url` in the model config to use the correct code path.
- **No automated test suite**: This project has no unit/integration tests, no linting config, and no CI/CD.
- **No build step**: Pure Python scripts, no compilation needed.
- **Config placeholders**: `config.json` ships with `xxx.xxx.xxx.xxx` placeholder URLs. These must be replaced with real endpoints to run.
