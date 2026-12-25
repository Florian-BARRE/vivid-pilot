// ====== Code Summary ======
// Styles of the panel shell (kept apart to keep each file short): header,
// tabs, and the two panes — side by side, or one at a time when narrow.

import { css } from "lit";

export const panelStyles = css`
  :host {
    display: block;
    min-height: 100vh;
    background: var(--vp-bg);
  }
  header {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 12px 16px;
    padding: 10px 24px;
    border-bottom: 1px solid var(--vp-divider);
    background: var(--vp-card);
  }
  .brand {
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 18px;
    font-weight: 600;
    margin-right: 8px;
  }
  nav,
  .modes {
    display: flex;
    flex-wrap: wrap;
    gap: 4px;
  }
  .modes {
    margin-left: auto;
    padding: 4px;
    border-radius: 999px;
    background: var(--vp-raised);
  }
  .tab,
  .modes button {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    min-height: 38px;
    padding: 0 14px 0 12px;
    border: 0;
    border-radius: 999px;
    background: transparent;
    cursor: pointer;
    color: var(--vp-muted);
    transition:
      background 0.15s ease,
      color 0.15s ease;
  }
  .tab:hover,
  .modes button:hover {
    color: var(--vp-text);
  }
  .modes button.on {
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.12);
  }
  @media (max-width: 720px) {
    .tab span,
    .modes span {
      display: none;
    }
    .tab,
    .modes button {
      padding: 0 11px;
    }
  }
  .tab.active,
  .modes button.on {
    color: var(--vp-text);
    font-weight: 700;
    background: var(--vp-selected);
  }
  .modes button.on {
    background: var(--vp-card);
  }
  .layout {
    padding: 20px 24px;
    max-width: 1440px;
    margin: 0 auto;
    box-sizing: border-box;
  }
  /* The tree and the page of the selected node, side by side. The sheets stay
     outside: a query container would capture their fixed position. */
  .panes {
    display: flex;
    gap: 20px;
    container: panes / inline-size;
  }
  aside {
    flex: 1 1 280px;
    max-width: 360px;
    min-width: 0;
  }
  /* Focused by script when it replaces the page on a narrow screen. */
  aside:focus {
    outline: none;
  }
  main {
    flex: 999 1 560px;
    min-width: 0;
  }
  main.full {
    flex: 1 1 100%;
  }
  .back {
    display: none;
    align-items: center;
    gap: 6px;
    min-height: 44px;
    margin-bottom: 12px;
    padding: 0 16px 0 10px;
    border: 1px solid var(--vp-divider);
    border-radius: 999px;
    background: var(--vp-card);
    cursor: pointer;
    font-weight: 600;
  }
  .back svg {
    transform: scaleX(-1);
  }
  .back:focus-visible {
    outline: 2px solid var(--vp-primary);
    outline-offset: 2px;
  }
  /* Too narrow for both (280 + 20 + 560): one pane at a time, the tree first,
     then the page that was asked for, with a way back. Stacking them left the
     page under the tree, off the screen of a phone. */
  @container panes (max-width: 859px) {
    aside {
      max-width: none;
    }
    .panes.detail aside,
    .panes.tree main:not(.full) {
      display: none;
    }
    .back {
      display: inline-flex;
    }
    main:not(.full) {
      animation: vp-enter 280ms var(--vp-ease-out) both;
    }
  }
  .message {
    padding: 24px;
  }
  .toast {
    position: fixed;
    z-index: 20;
    left: 50%;
    bottom: 24px;
    transform: translateX(-50%);
    max-width: min(560px, calc(100vw - 32px));
    padding: 12px 16px;
    border-radius: 12px;
    background: var(--vp-text);
    color: var(--vp-card);
    box-shadow: 0 6px 24px rgba(0, 0, 0, 0.3);
  }
`;
