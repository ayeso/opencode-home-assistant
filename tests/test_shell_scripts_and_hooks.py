import gzip
import json
import os
import pathlib
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
ADDON_DIR = REPO_ROOT / "opencode-terminal"


def find_bash() -> str:
    if os.name == "nt":
        candidates = [
            r"C:\Program Files\Git\bin\bash.exe",
            r"C:\Program Files\Git\usr\bin\bash.exe",
            shutil.which("bash") or "",
        ]
        for c in candidates:
            if c and pathlib.Path(c).is_file():
                return c
    return shutil.which("bash") or "bash"


BASH_BIN = find_bash()


def to_bash_path(p: pathlib.Path | str) -> str:
    s = str(p)
    if os.name == "nt" and len(s) >= 2 and s[1] == ":":
        drive = s[0].lower()
        rest = s[2:].replace("\\", "/")
        return f"/{drive}{rest}"
    return s


class TestShellScriptsAndHooks(unittest.TestCase):
    def test_all_shell_scripts_syntax(self):
        scripts = [
            ADDON_DIR / "rootfs/etc/cont-init.d/00-setup-opencode.sh",
            ADDON_DIR / "rootfs/etc/services.d/ttyd/run",
            ADDON_DIR / "rootfs/etc/services.d/ttyd/finish",
            ADDON_DIR / "rootfs/usr/local/bin/opencode-entrypoint",
            ADDON_DIR / "rootfs/usr/local/bin/llama-sync",
            ADDON_DIR / "rootfs/usr/local/bin/ha-api",
            ADDON_DIR / "rootfs/usr/local/bin/prepare-ttyd-ui",
            ADDON_DIR / "rootfs/usr/local/bin/register-ha-sidebar-icon",
            ADDON_DIR / "harness/hooks/session_start.sh",
            ADDON_DIR / "harness/hooks/pre_edit_backup.sh",
            ADDON_DIR / "harness/hooks/post_edit_check.sh",
            ADDON_DIR / "harness/hooks/user_prompt_router.sh",
            ADDON_DIR / "harness/skills/ha-diagnostics/scripts/ha_health_report.sh",
        ]
        for script in scripts:
            self.assertTrue(script.is_file(), f"Missing script: {script}")
            if os.name != "nt":
                self.assertTrue(os.access(script, os.X_OK), f"Not executable: {script}")
            res = subprocess.run(
                [BASH_BIN, "-n", to_bash_path(script)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(
                res.returncode,
                0,
                f"Syntax error in {script}: {res.stderr}",
            )

    def test_llama_sync_discovers_models_and_normalizes_url(self):
        llama_sync = ADDON_DIR / "rootfs/usr/local/bin/llama-sync"

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = pathlib.Path(tmpdir)
            cfg_out = tmp_path / "opencode.json"
            models_json = tmp_path / "models.json"
            models_json.write_text(
                json.dumps(
                    {
                        "object": "list",
                        "data": [
                            {"id": "qwen3.8-flash-next"},
                            {"id": "gemma-4-26b-a4b-it.gguf"},
                        ],
                    }
                ),
                encoding="utf-8",
            )

            env = os.environ.copy()
            env["OPENCODE_LLM_BASE_URL"] = "http://192.168.1.55:8080"
            env["OPENCODE_LLM_MODEL"] = ""
            env["OPENCODE_LLM_CONTEXT_WINDOW"] = "65536"
            env["OPENCODE_LLM_MAX_OUTPUT"] = "8192"
            env["OPENCODE_PERMISSION_MODE"] = "auto"
            env["OPENCODE_CONFIG_PATH"] = to_bash_path(cfg_out) if os.name != "nt" else str(cfg_out)
            env["LLAMA_SYNC_MOCK_MODELS_FILE"] = str(models_json)

            bin_dir = tmp_path / "bin"
            bin_dir.mkdir()
            if os.name == "nt":
                py_exe = to_bash_path(sys.executable)
                shim = bin_dir / "python3"
                shim.write_bytes(f'#!/usr/bin/env bash\nexec "{py_exe}" "$@"\n'.encode("utf-8"))
                shim.chmod(shim.stat().st_mode | stat.S_IEXEC)
                env["PATH"] = f"{bin_dir};{env.get('PATH', '')}"

            res = subprocess.run(
                [BASH_BIN, to_bash_path(llama_sync)],
                env=env,
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("http://192.168.1.55:8080/v1", res.stdout)

            generated = json.loads(cfg_out.read_text(encoding="utf-8"))
            self.assertIs(generated["snapshot"], False)
            self.assertIs(generated["lsp"], False)
            self.assertIn("*.db", generated["watcher"]["ignore"])
            self.assertEqual(
                generated["provider"]["strata"]["options"]["baseURL"],
                "http://192.168.1.55:8080/v1",
            )
            self.assertEqual(
                generated["provider"]["strata"]["options"]["timeout"],
                600000,
            )
            self.assertEqual(
                generated["provider"]["strata"]["npm"],
                "@ai-sdk/openai-compatible",
            )
            self.assertEqual(
                generated["model"],
                "strata/qwen3.8-flash-next",
            )
            models_map = generated["provider"]["strata"]["models"]
            self.assertIn("qwen3.8-flash-next", models_map)
            self.assertIn("gemma-4-26b-a4b-it.gguf", models_map)
            self.assertTrue(models_map["qwen3.8-flash-next"]["reasoning"])
            self.assertTrue(models_map["qwen3.8-flash-next"]["attachment"])
            self.assertEqual(
                models_map["qwen3.8-flash-next"]["modalities"]["input"],
                ["text", "image"],
            )
            self.assertEqual(
                models_map["qwen3.8-flash-next"]["limit"]["context"],
                65536,
            )
            self.assertEqual(
                models_map["qwen3.8-flash-next"]["limit"]["input"],
                65536 - 8192,
            )
            # 2. Verify explicit `llamacpp` backend + `reasoning: auto` disables reasoning on non-thinking GGUF
            models_json.write_text(
                json.dumps(
                    {
                        "object": "list",
                        "data": [{"id": "Mistral-Small-24B-Instruct-Q4_K_M.gguf"}],
                    }
                ),
                encoding="utf-8",
            )
            env["OPENCODE_LLM_BACKEND"] = "llamacpp"
            env["OPENCODE_LLM_REASONING"] = "auto"
            subprocess.run(
                [BASH_BIN, to_bash_path(llama_sync)],
                env=env,
                capture_output=True,
                text=True,
                check=True,
            )
            gen_llama = json.loads(cfg_out.read_text(encoding="utf-8"))
            self.assertEqual(
                gen_llama["model"],
                "llamacpp/Mistral-Small-24B-Instruct-Q4_K_M.gguf",
            )
            self.assertFalse(
                gen_llama["provider"]["llamacpp"]["models"]["Mistral-Small-24B-Instruct-Q4_K_M.gguf"]["reasoning"]
            )

    def test_pre_edit_backup_hook_supports_opencode_filepath_and_backups(self):
        if not shutil.which("jq"):
            self.skipTest("jq not installed on host")
        hook = ADDON_DIR / "harness/hooks/pre_edit_backup.sh"

        # 1. Core entity_registry via OpenCode `filePath` -> force_ask
        payload_registry = json.dumps(
            {"toolCall": {"args": {"filePath": "/homeassistant/.storage/core.entity_registry"}}}
        )
        res = subprocess.run(
            [BASH_BIN, to_bash_path(hook)],
            input=payload_registry,
            capture_output=True,
            text=True,
            check=True,
        )
        out = json.loads(res.stdout)
        self.assertEqual(out["decision"], "force_ask")

        # 2. secrets.yaml -> ask
        payload_secrets = json.dumps(
            {"toolCall": {"args": {"filePath": "/homeassistant/secrets.yaml"}}}
        )
        res = subprocess.run(
            [BASH_BIN, to_bash_path(hook)],
            input=payload_secrets,
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(json.loads(res.stdout)["decision"], "ask")

    def test_prepare_ttyd_ui_decompresses_and_injects_helper(self):
        prepare_script = ADDON_DIR / "rootfs/usr/local/bin/prepare-ttyd-ui"
        helper_js = ADDON_DIR / "rootfs/usr/share/ttyd/opencode-ttyd-helper.js"

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = pathlib.Path(tmpdir)
            out_html = tmp_path / "index.html"
            raw_gz_file = tmp_path / "ttyd-response.gz"

            html_bytes = (
                b'<!DOCTYPE html><html><head><title>ttyd</title></head>'
                b'<body><div id="terminal"></div></body></html>'
            )
            raw_gz_file.write_bytes(gzip.compress(html_bytes))

            env = os.environ.copy()
            env["TTYD_RAW_RESPONSE_FILE"] = str(raw_gz_file)
            env["TTYD_HELPER_JS"] = str(helper_js)
            env["TTYD_OUT_HTML"] = str(out_html)

            if os.name == "nt":
                bin_dir = tmp_path / "bin"
                bin_dir.mkdir()
                py_exe = to_bash_path(sys.executable)
                shim = bin_dir / "python3"
                shim.write_bytes(f'#!/usr/bin/env bash\nexec "{py_exe}" "$@"\n'.encode("utf-8"))
                shim.chmod(shim.stat().st_mode | stat.S_IEXEC)
                env["PATH"] = f"{bin_dir};{env.get('PATH', '')}"

            subprocess.run([BASH_BIN, to_bash_path(prepare_script)], env=env, check=True)

            self.assertTrue(out_html.is_file())
            patched = out_html.read_text(encoding="utf-8")
            self.assertIn('<div id="terminal"></div>', patched)
            self.assertIn("opencode_terminal", patched)

    def test_ha_harness_js_runtime_behavior(self):
        if not shutil.which("node"):
            self.skipTest("node not installed on host")
        plugin_path = ADDON_DIR / "harness/plugins/ha-harness.js"

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = pathlib.Path(tmpdir)
            auto_yaml = tmp_path / "automations.yaml"
            auto_yaml.write_text("- id: old_rule\n  alias: Old\n", encoding="utf-8")
            backup_dir = tmp_path / "backups"

            test_mjs = tmp_path / "run_plugin_test.mjs"
            test_mjs.write_text(
                f"""
import assert from 'node:assert/strict';
import fs from 'node:fs';
import plugin from {json.dumps(plugin_path.as_uri())};

process.env.HA_AUTO_BACKUP = 'true';
process.env.HA_BACKUP_ROOT = {json.dumps(str(backup_dir))};

const hooks = await plugin();

// 1. Block reading secrets.yaml
await assert.rejects(
  () => hooks['tool.execute.before']({{ tool: 'read' }}, {{ args: {{ filePath: '/homeassistant/secrets.yaml' }} }}),
  /secrets\\.yaml/
);

// 2. Block direct .storage/lovelace disk edit (redirect to ha-api dashboard-save)
await assert.rejects(
  () => hooks['tool.execute.before']({{ tool: 'write' }}, {{ args: {{ filePath: '/homeassistant/.storage/lovelace' }} }}),
  /ha-api dashboard-save/
);

// 3. Allow normal YAML edit and verify timestamped backup is created
await hooks['tool.execute.before']({{ tool: 'edit' }}, {{ args: {{ filePath: {json.dumps(str(auto_yaml))} }} }});
const dayDirs = fs.readdirSync({json.dumps(str(backup_dir))});
assert.equal(dayDirs.length, 1);

console.log('PLUGIN_RUNTIME_OK');
""",
                encoding="utf-8",
            )

            res = subprocess.run(
                ["node", str(test_mjs)],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("PLUGIN_RUNTIME_OK", res.stdout)

    def test_ha_ws_tool_semantic_linter_and_lovelace_normalizer(self):
        import importlib.machinery
        import importlib.util

        ws_tool_path = ADDON_DIR / "rootfs/usr/local/bin/ha-ws-tool"
        loader = importlib.machinery.SourceFileLoader("ha_ws_tool", str(ws_tool_path))
        spec = importlib.util.spec_from_loader("ha_ws_tool", loader)
        assert spec is not None
        mod = importlib.util.module_from_spec(spec)
        loader.exec_module(mod)

        # 1. Lovelace shorthand sections normalizer -> converts `title:` into `type: grid` + `type: heading`
        shorthand_dash = {
            "views": [
                {
                    "title": "Home",
                    "sections": [
                        {
                            "title": "Lighting",
                            "cards": [{"type": "tile", "entity": "light.living_room_main"}],
                        }
                    ],
                }
            ]
        }
        norm_cfg, notes = mod.normalize_lovelace_config(shorthand_dash)
        sec = norm_cfg["views"][0]["sections"][0]
        self.assertEqual(norm_cfg["views"][0]["type"], "sections")
        self.assertEqual(sec["type"], "grid")
        self.assertNotIn("title", sec)
        self.assertEqual(sec["cards"][0]["type"], "heading")
        self.assertEqual(sec["cards"][0]["heading"], "Lighting")
        self.assertTrue(len(notes) >= 1)

        # 2. Semantic + fuzzy entity check on broken automation (JSON-syntax valid YAML so test works with or without C-PyYAML)
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = pathlib.Path(tmpdir)
            cache_tsv = tmp_path / "ha_entity_cache.tsv"
            cache_tsv.write_text(
                "light.living_room_main\ton\tLiving Room Main\n"
                "binary_sensor.living_room_motion\toff\tMotion\n"
                "sensor.washer_power\t2.4\tWasher Power\n",
                encoding="utf-8",
            )

            bad_auto = tmp_path / "bad_automation.json"
            bad_auto.write_text(
                json.dumps(
                    [
                        {
                            "id": "bad_example",
                            "triggers": [{"platform": "state", "entity_id": "binary_sensor.living_room_motion"}],
                            "actions": [
                                {
                                    "choose": [
                                        {
                                            "conditions": [
                                                {
                                                    "condition": "template",
                                                    "value_template": "{{ states.sensor.washer_power.state | float > 10 }}",
                                                }
                                            ],
                                            "actions": [
                                                {
                                                    "service": "light.turn_on",
                                                    "target": {"entity_id": "light.living_room_mian"},
                                                }
                                            ],
                                        }
                                    ]
                                }
                            ],
                        }
                    ]
                ),
                encoding="utf-8",
            )

            import io
            from contextlib import redirect_stdout

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = mod.cmd_lint(bad_auto, cache_tsv, "", "")
            report = buf.getvalue()
            # Must flag hard ERROR for `actions:` inside `choose:`
            self.assertEqual(rc, 2)
            self.assertIn("requires `sequence:` (NOT `actions:`)", report)
            self.assertIn("legacy `platform: state`", report)
            self.assertIn("legacy `service: light.turn_on`", report)
            self.assertIn("Unsafe Jinja `states.sensor.washer_power.state`", report)
            self.assertIn("Closest matches: light.living_room_main", report)

    def test_ha_screenshot_dynamic_device_and_custom_viewport_resolver(self):
        import importlib.machinery
        import importlib.util

        shot_path = ADDON_DIR / "rootfs/usr/local/bin/ha-screenshot"
        loader = importlib.machinery.SourceFileLoader("ha_screenshot", str(shot_path))
        spec = importlib.util.spec_from_loader("ha_screenshot", loader)
        assert spec is not None
        mod = importlib.util.module_from_spec(spec)
        loader.exec_module(mod)

        # 1. Named tablet preset (`iPad Air 5` fuzzy matches `ipad-air` -> 1180x820 @2x)
        vp_ipad = mod.resolve_viewports("both", "iPad Air 5", "", None, None, None, "")
        self.assertEqual(vp_ipad, [("ipad-air", 1180, 820, True, 2.0)])

        # 2. Portrait orientation flip on landscape tablet preset
        vp_ipad_p = mod.resolve_viewports("both", "fire-hd-10", "", None, None, None, "portrait")
        self.assertEqual(vp_ipad_p, [("fire-hd-10_portrait", 800, 1280, True, 1.5)])

        # 3. Arbitrary AI-computed custom WxH resolution (`--size 1024x600`)
        vp_custom = mod.resolve_viewports("both", "", "1024x600", None, None, 1.5, "")
        self.assertEqual(vp_custom, [("custom_1024x600", 1024, 600, True, 1.5)])


if __name__ == "__main__":
    unittest.main()
