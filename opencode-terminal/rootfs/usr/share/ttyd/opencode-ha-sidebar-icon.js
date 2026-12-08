/**
 * OpenCode Terminal for Home Assistant — Custom Sidebar Icon (oc:opencode)
 *
 * Registers the custom `oc` iconset (`window.customIconsets.oc`) with an
 * OpenCode terminal-prompt geometric vector path and updates the OpenCode item
 * inside Home Assistant's `<ha-sidebar>` shadow DOM.
 */
(function () {
  'use strict';

  const OPENCODE_ICON_NAME = 'oc:opencode';
  const OPENCODE_SVG_PATH =
    'M4,4H20A2,2 0 0,1 22,6V18A2,2 0 0,1 20,20H4A2,2 0 0,1 2,18V6A2,2 0 0,1 4,4M4,6V18H20V6H4M6.5,8.5L10.5,12L6.5,15.5L5.1,14.1L7.7,12L5.1,9.9L6.5,8.5M12,14H18V16H12V14Z';

  function applyIconToHaSidebar(targetWin) {
    try {
      if (!targetWin || !targetWin.document) return false;

      targetWin.customIconsets = targetWin.customIconsets || {};
      if (!targetWin.customIconsets.oc) {
        targetWin.customIconsets.oc = function () {
          return Promise.resolve({
            path: OPENCODE_SVG_PATH,
            viewBox: '0 0 24 24',
          });
        };
      }

      const ha = targetWin.document.querySelector('home-assistant');
      const main = ha && ha.shadowRoot && ha.shadowRoot.querySelector('home-assistant-main');
      const sidebar = main && main.shadowRoot && main.shadowRoot.querySelector('ha-sidebar');
      const sidebarRoot = sidebar && sidebar.shadowRoot;
      if (!sidebarRoot) return false;

      const candidates = sidebarRoot.querySelectorAll(
        'ha-md-list-item, a, paper-icon-item, [data-panel], [href]'
      );
      let applied = false;

      for (const el of candidates) {
        const panel = (el.getAttribute && el.getAttribute('data-panel')) || '';
        const href = (el.getAttribute && el.getAttribute('href')) || '';
        const isOpenCode =
          panel.includes('opencode_terminal') ||
          href.includes('opencode_terminal') ||
          (el.textContent && el.textContent.trim() === 'OpenCode');

        if (!isOpenCode) continue;

        const haIcon =
          el.querySelector('ha-icon') ||
          (el.shadowRoot && el.shadowRoot.querySelector('ha-icon'));
        if (!haIcon) continue;

        if (haIcon.icon !== OPENCODE_ICON_NAME) {
          haIcon.icon = OPENCODE_ICON_NAME;
        }
        if (haIcon.getAttribute('icon') !== OPENCODE_ICON_NAME) {
          haIcon.setAttribute('icon', OPENCODE_ICON_NAME);
        }

        const svgIcon = haIcon.shadowRoot && haIcon.shadowRoot.querySelector('ha-svg-icon');
        if (svgIcon) {
          if (svgIcon.path !== OPENCODE_SVG_PATH) {
            svgIcon.path = OPENCODE_SVG_PATH;
          }
          const pathNode = svgIcon.shadowRoot && svgIcon.shadowRoot.querySelector('path');
          if (pathNode && pathNode.getAttribute('d') !== OPENCODE_SVG_PATH) {
            pathNode.setAttribute('d', OPENCODE_SVG_PATH);
          }
        }
        applied = true;
      }

      if (!sidebar.__ocIconObserverAttached && typeof targetWin.MutationObserver === 'function') {
        sidebar.__ocIconObserverAttached = true;
        const obs = new targetWin.MutationObserver(() => {
          applyIconToHaSidebar(targetWin);
        });
        obs.observe(sidebarRoot, { childList: true, subtree: true });
      }

      return applied;
    } catch (_) {
      return false;
    }
  }

  function installSidebarIcon() {
    applyIconToHaSidebar(window);
    try {
      if (window.parent && window.parent !== window) {
        applyIconToHaSidebar(window.parent);
      }
    } catch (_) {}
    try {
      if (window.top && window.top !== window) {
        applyIconToHaSidebar(window.top);
      }
    } catch (_) {}
  }

  installSidebarIcon();
  setInterval(installSidebarIcon, 2000);
})();
