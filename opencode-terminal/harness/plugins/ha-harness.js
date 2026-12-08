/**
 * OpenCode Home Assistant Safety & Self-Healing Plugin (`ha-harness.js`)
 *
 * Automatically loaded from ~/.config/opencode/plugins/ha-harness.js.
 * Uses only built-in Node/Bun standard library modules so zero external npm
 * installs are required inside the Home Assistant add-on container:
 * 1. Protects `secrets.yaml` from accidental reads/leaks and blocks direct edits
 *    to live `.storage/core.*` registries and `.storage/lovelace*` disk files
 *    (guiding the LLM to `ha-api` and `ha-api dashboard-save` instead).
 * 2. Automatically creates timestamped backups in `/data/backups/<YYYY-MM-DD>/`
 *    before OpenCode modifies any existing file.
 * 3. Runs deterministic Home Assistant 2024.10+ semantic schema checks (`choose`
 *    `sequence:`, `triggers:`/`actions:`, safe Jinja `states('...')` + `float(0)`)
 *    AND live entity-ID fuzzy matching after every YAML/JSON edit so local
 *    `llama.cpp` models self-correct typos and hallucinated entity IDs immediately!
 */
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';

const CORE_STORAGE_RE = /\/\.storage\/core\.(entity_registry|device_registry|config_entries|area_registry|restore_state)$/;
const LOVELACE_STORAGE_RE = /\/\.storage\/lovelace(\.|$)/;
const SECRETS_RE = /(^|\/)secrets\.yaml$/i;
const EDIT_TOOLS = new Set(['write', 'edit', 'patch', 'multiedit']);

function extractTargetPath(args) {
  if (!args || typeof args !== 'object') return '';
  return String(
    args.filePath || args.path || args.file || args.Path || args.TargetFile || ''
  ).trim();
}

function createTimestampedBackup(targetPath) {
  if ((process.env.HA_AUTO_BACKUP || 'true') === 'false') return null;
  try {
    if (!targetPath || !fs.existsSync(targetPath)) return null;
    const stat = fs.statSync(targetPath);
    if (!stat.isFile()) return null;

    const now = new Date();
    const yyyy = now.getFullYear();
    const mm = String(now.getMonth() + 1).padStart(2, '0');
    const dd = String(now.getDate()).padStart(2, '0');
    const hh = String(now.getHours()).padStart(2, '0');
    const mi = String(now.getMinutes()).padStart(2, '0');
    const ss = String(now.getSeconds()).padStart(2, '0');

    const backupRoot = process.env.HA_BACKUP_ROOT || '/data/backups';
    const dayDir = path.join(backupRoot, `${yyyy}-${mm}-${dd}`);
    fs.mkdirSync(dayDir, { recursive: true });

    const safeName = path.resolve(targetPath).replace(/^\/+/, '').replace(/[\\/]/g, '_');
    const dest = path.join(dayDir, `${hh}${mi}${ss}_${safeName}.bak`);
    fs.copyFileSync(targetPath, dest);
    return dest;
  } catch (_) {
    return null;
  }
}

function validateEditedFile(targetPath) {
  if (!targetPath || !fs.existsSync(targetPath)) return '';
  const lower = targetPath.toLowerCase();
  const isYaml = lower.endsWith('.yaml') || lower.endsWith('.yml');
  const isJson = lower.endsWith('.json') || LOVELACE_STORAGE_RE.test(targetPath);
  if (!isYaml && !isJson) return '';

  // Prefer the full Home Assistant semantic + live entity fuzzy linter (`ha-ws-tool lint`)
  const wsToolPath = process.env.HA_WS_TOOL_BIN || '/usr/local/bin/ha-ws-tool';
  if (fs.existsSync(wsToolPath)) {
    const lintRun = spawnSync('python3', [wsToolPath, 'lint', targetPath], {
      encoding: 'utf-8',
      timeout: 6000,
    });
    const combined = `${lintRun.stdout || ''}\n${lintRun.stderr || ''}`.trim();
    if (combined && !combined.startsWith('OK:')) {
      return `\n[HA Harness Auto-Linter]:\n${combined}\nFix any syntax, schema, or nonexistent entity_id issues before reloading or publishing.`;
    }
    if (lintRun.status === 0) return '';
  }

  // Fallback syntax validation when running outside the add-on container
  if (isYaml) {
    const pyCheck = spawnSync(
      'python3',
      [
        '-c',
        [
          'import sys, yaml',
          'class HALoader(yaml.SafeLoader): pass',
          'for tag in ("!include", "!include_dir_list", "!include_dir_named", "!include_dir_merge_list", "!include_dir_merge_named", "!secret", "!env_var", "!input"):',
          '    HALoader.add_constructor(tag, lambda loader, node: loader.construct_scalar(node))',
          'with open(sys.argv[1], "r", encoding="utf-8") as f:',
          '    list(yaml.load_all(f, Loader=HALoader))',
        ].join('\n'),
        targetPath,
      ],
      { encoding: 'utf-8', timeout: 5000 }
    );
    if (pyCheck.status !== 0) {
      return `\n[HA Harness YAML Error in ${targetPath}]:\n${(pyCheck.stderr || pyCheck.stdout || '').trim()}\nPlease fix the YAML syntax before reloading Home Assistant.`;
    }
  } else if (isJson) {
    try {
      JSON.parse(fs.readFileSync(targetPath, 'utf-8'));
    } catch (err) {
      return `\n[HA Harness JSON Error in ${targetPath}]: ${err.message}\nPlease fix the JSON syntax immediately.`;
    }
  }
  return '';
}

export const HomeAssistantHarnessPlugin = async () => {
  return {
    'tool.execute.before': async (input, output) => {
      const toolName = String(input?.tool || '').toLowerCase();
      const targetPath = extractTargetPath(output?.args);
      const normalized = targetPath.replace(/\\/g, '/');

      if (toolName === 'read' && SECRETS_RE.test(normalized)) {
        throw new Error(
          'Reading secrets.yaml is blocked by the Home Assistant safety plugin to prevent exposing credentials in LLM context. Reference existing secret keys with `!secret <key_name>`.'
        );
      }

      if (EDIT_TOOLS.has(toolName) && normalized) {
        if (CORE_STORAGE_RE.test(normalized)) {
          throw new Error(
            `Direct modification of Home Assistant internal registry (${targetPath}) while Core is running is blocked to prevent state corruption. Use 'ha-api' service/helper commands instead.`
          );
        }
        if (LOVELACE_STORAGE_RE.test(normalized)) {
          throw new Error(
            `Do not directly edit '${targetPath}' on disk while Home Assistant Core is running (Core caches Storage dashboards in memory). Write your dashboard YAML to '/tmp/dashboard.yaml' and publish it live with 'ha-api dashboard-save <url-path|default> /tmp/dashboard.yaml'.`
          );
        }
        createTimestampedBackup(targetPath);
      }
    },

    'tool.execute.after': async (input, output) => {
      const toolName = String(input?.tool || '').toLowerCase();
      if (!EDIT_TOOLS.has(toolName)) return;
      const targetPath = extractTargetPath(input?.args || output?.args);
      const warning = validateEditedFile(targetPath);
      if (warning && output && typeof output.output === 'string') {
        output.output += warning;
      }
    },
  };
};

export default HomeAssistantHarnessPlugin;
