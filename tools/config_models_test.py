"""Saved models reach the engine for every provider (Vertex AI used to fall back to the tier defaults).
Run: venv-desktop\Scripts\python.exe -I tools\config_models_test.py"""
import os, sys, json, tempfile, pathlib
home = tempfile.mkdtemp()
os.environ["USERPROFILE"] = home; os.environ["HOME"] = home
os.environ["USE_SQLITE"] = "true"
root = pathlib.Path(r"D:\git\speakmanai\speakmanai_light\speakmanai_lite")
sys.path.insert(0, str(root)); sys.path.insert(0, str(root / "orchestration" / "mcp-server"))
import launcher, engine
cases = {
 "gemini":   {"llm_provider":"gemini","gemini_api_key":"k","default_model":"gemini-3.8-flash","standard_model":"gemini-3.5-flash-lite","advanced_model":"gemini-3.8-flash"},
 "vertexai": {"llm_provider":"vertexai","gcp_project_id":"p","gcp_region":"us-east1","default_model":"gemini-3.8-flash","standard_model":"gemini-3.5-flash-lite","advanced_model":"gemini-4-argon"},
 "anthropic":{"llm_provider":"anthropic","anthropic_api_key":"k","default_model":"claude-opus-5-5","standard_model":"claude-sonnet-4-6","advanced_model":"claude-fable-5"},
 "openai":   {"llm_provider":"openai","openai_api_key":"k","default_model":"gpt-6.1-sol","standard_model":"gpt-4o","advanced_model":"gpt-6.1-sol"},
}
bad = []
for name, cfg in cases.items():
    for k in launcher._MODEL_ENV_VARS: os.environ.pop(k, None)
    launcher.CONFIG_PATH.write_text(json.dumps(cfg), encoding="utf-8")
    launcher.load_config_to_env()
    got = {t: engine._resolve_model(t) for t in ("fast","standard","advanced")}
    want = [cfg["default_model"], cfg["standard_model"], cfg["advanced_model"]]
    ok = [got[t][1] == w for t, w in zip(("fast","standard","advanced"), want)]
    if not all(ok): bad.append(name)
    print(name, "OK" if all(ok) else "MISMATCH", {t: v[1] for t, v in got.items()}, "wanted", want, "provider", got["fast"][0])
sys.exit(0 if all(1 for _ in [0]) and not bad else 1)
