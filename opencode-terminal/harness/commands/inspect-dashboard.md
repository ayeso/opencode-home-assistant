---
description: Visually screenshot & audit a live Home Assistant dashboard for any tablet, wall panel, phone, or custom screen size
---
Inspect and optimize a Home Assistant dashboard layout for the user's target device / screen:

**User Request:** ${ARGUMENTS:-default (Desktop + Mobile)}

### Step 1: Choose the Right Target Device / Viewport Resolution
Run `ha-api screenshot` with flags tailored to whatever tablet, wall panel, phone, or monitor the user mentioned:
- **Built-in `--device <preset>` options**:
  - **Tablets**: `ipad`, `ipad-air` (`1180x820`), `ipad-mini` (`1133x744`), `ipad-pro-11` (`1194x834`), `ipad-pro-13` (`1366x1024`), `fire-hd-8` / `fire-hd-10` (`1280x800`), `fire-max-11` (`1334x800`), `galaxy-tab-a9-plus` / `galaxy-tab-s9` (`1280x800`), `galaxy-tab-s9-ultra` (`1480x924`), `surface-pro` (`1440x960`)
  - **Wall Panels & Smart Displays**: `nspanel-pro` (`480x480`), `nest-hub` (`1024x600`), `echo-show-15` (`1920x1080`)
  - **Phones**: `iphone` (`393x852`), `iphone-pro-max` (`430x932`), `pixel` (`412x915`), `galaxy-fold-inner` (`690x828`)
  - **Monitors**: `laptop` (`1366x768`), `desktop` (`1440x900`), `1080p` (`1920x1080`), `1440p` (`2560x1440`), `ultrawide` (`3440x1440`)
- **Any Other Device / Custom Resolution**: Compute the device's CSS viewport (`physical_px / scale_factor`) and pass `--size <WxH>` (e.g. `ha-api screenshot smart-home --size 1024x768 --scale 2`)!
- **Orientation, Kiosk & Theme Flags**:
  - Pass `--orientation landscape` or `--orientation portrait` if requested.
  - Pass `--kiosk` for wall-mounted tablets / panels where the Home Assistant sidebar is hidden!
  - Pass `--dark` or `--light` if testing dark/light theme readability.
  - *(If no specific device was requested, run `ha-api screenshot <slug> --both` to test both Desktop and Mobile).*

### Step 2: Visually Inspect & Fix Layout Issues
1. Run your chosen `ha-api screenshot ...` command via `bash`.
2. Use your `read` tool on the generated `/tmp/ha-screenshots/*.png` image(s) AND inspect the `audit` JSON (`fitsSingleScreen`, `verticalOverflowPx`, `horizontalOverflowPx`, `sections` heights, `errorCards`, `layoutIssues`).
   - **Wall Tablet / Kiosk Tip**: If the user wants a non-scrolling wall panel, tune `max_columns`, compact `tile` cards, and `grid_options` until `fitsSingleScreen: true` (`verticalOverflowPx == 0`)!
3. Export the current dashboard YAML (`ha-api dashboard-get <slug> > /tmp/inspect-target.yaml`), apply layout fixes, run `ha-api lint /tmp/inspect-target.yaml`, publish live with `ha-api dashboard-save <slug> /tmp/inspect-target.yaml`, and take one final `ha-api screenshot` at that exact device size to confirm the fix!
