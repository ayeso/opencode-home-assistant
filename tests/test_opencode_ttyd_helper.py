import pathlib
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
HELPER_JS_PATH = (
    REPO_ROOT
    / "opencode-terminal/rootfs/usr/share/ttyd/opencode-ttyd-helper.js"
)
SIDEBAR_ICON_JS_PATH = (
    REPO_ROOT
    / "opencode-terminal/rootfs/usr/share/ttyd/opencode-ha-sidebar-icon.js"
)
PLUGIN_JS_PATH = (
    REPO_ROOT
    / "opencode-terminal/harness/plugins/ha-harness.js"
)


class TestOpenCodeTtydAndPluginJs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.js_source = HELPER_JS_PATH.read_text(encoding="utf-8")
        cls.sidebar_js_source = SIDEBAR_ICON_JS_PATH.read_text(encoding="utf-8")
        cls.plugin_js_source = PLUGIN_JS_PATH.read_text(encoding="utf-8")

    def test_helper_and_sidebar_js_contain_opencode_primitives(self):
        self.assertTrue(HELPER_JS_PATH.is_file())
        self.assertTrue(SIDEBAR_ICON_JS_PATH.is_file())
        self.assertTrue(PLUGIN_JS_PATH.is_file())

        required_identifiers = [
            "unwrapIfMultilineUrl",
            "copyWithExecCommand",
            "copyToClipboard",
            "decodeOsc52",
            "scanBufferForWrappedUrls",
            "resolveFullUrl",
            "openUrlSafely",
            "registerOscHandler",
            "registerLinkProvider",
            "OPENCODE_SVG_PATH",
            "applyIconToHaSidebar",
            "customIconsets",
            "opencode_terminal",
            "Ctrl+P",
            "hardenXtermMobileIme",
            "ensureMobileComposeBar",
            "uploadImageBlob",
            "__opencode_upload",
        ]
        for ident in required_identifiers:
            self.assertIn(ident, self.js_source, f"Missing identifier in opencode-ttyd-helper.js: {ident}")

        for ident in ("OPENCODE_SVG_PATH", "applyIconToHaSidebar", "customIconsets", "oc:opencode", "opencode_terminal"):
            self.assertIn(ident, self.sidebar_js_source, f"Missing identifier in opencode-ha-sidebar-icon.js: {ident}")

        self.assertNotIn("</script>", self.js_source.lower())

    def test_ha_harness_plugin_guards_and_validation(self):
        for token in (
            "HomeAssistantHarnessPlugin",
            "tool.execute.before",
            "tool.execute.after",
            "secrets",
            "entity_registry|device_registry|config_entries",
            "ha-api dashboard-save",
            "createTimestampedBackup",
            "validateEditedFile",
        ):
            self.assertIn(token, self.plugin_js_source, f"Missing token in ha-harness.js: {token}")


if __name__ == "__main__":
    unittest.main()
