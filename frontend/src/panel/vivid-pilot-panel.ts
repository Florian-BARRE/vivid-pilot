// ====== Code Summary ======
// VividPilotPanel: the sidebar panel shell. It subscribes to the payload,
// builds the shared PanelModel on every update, and routes between the tabs
// (tree — list or graph —, memory, utilities) and the
// two sheets (entity editor, memory settings). On a narrow screen the tree
// tab shows one pane at a time (NarrowPane): the tree, then the picked page.

import { LitElement, html, nothing, type PropertyValues } from "lit";
import { keyed } from "lit/directives/keyed.js";

import { PilotApi } from "../api/pilot-api";
import { setLanguage, t, type StringKey } from "../i18n";
import { CHEVRON_ICON, renderIcon } from "../theme/icon";
import { sharedStyles, themeTokens } from "../theme/styles";
import { UI_ICONS } from "../theme/ui-icons";
import { LiveAggregator } from "../tree/live-aggregator";
import { PanelModel } from "../tree/panel-model";
import type { PilotPayload } from "../tree/types";
import type { HomeAssistant } from "../types/home-assistant";
import { NarrowPane } from "./narrow-pane";
import { panelStyles } from "./vivid-pilot-panel.styles";

type Tab = "tree" | "memory" | "utilities";
const TABS: Array<[Tab, StringKey, string]> = [
  ["tree", "tab_tree", UI_ICONS.tree],
  ["memory", "tab_memory", UI_ICONS.memory],
  ["utilities", "tab_utilities", UI_ICONS.utilities],
];
const MODES: Array<["list" | "graph", StringKey, string]> = [
  ["list", "mode_cards", UI_ICONS.cards],
  ["graph", "mode_graph", UI_ICONS.graph],
];

export class VividPilotPanel extends LitElement {
  static override properties = {
    hass: { attribute: false },
    narrow: { type: Boolean },
    payload: { state: true },
    tab: { state: true },
    mode: { state: true },
    selected: { state: true },
    editing: { state: true },
    memoryNode: { state: true },
    error: { state: true },
    toast: { state: true },
  };

  hass?: HomeAssistant;
  narrow = false;
  payload?: PilotPayload;
  tab: Tab = "tree";
  mode: "list" | "graph" = "list";
  selected = "all";
  editing = "";
  memoryNode = "";
  error = "";
  toast = "";
  private toastTimer?: number;
  private readonly pane = new NarrowPane(this);

  private aggregator?: LiveAggregator;
  private api?: PilotApi;
  private unsubscribe?: Promise<() => Promise<void>>;

  override connectedCallback(): void {
    super.connectedCallback();
    if (this.hass && !this.unsubscribe) this.subscribe(this.hass);
  }

  override disconnectedCallback(): void {
    super.disconnectedCallback();
    void this.unsubscribe?.then((stop) => stop());
    this.unsubscribe = undefined;
  }

  protected override willUpdate(changed: PropertyValues): void {
    // Before any view renders, so every word is in the user's language.
    if (changed.has("hass")) setLanguage(this.hass?.language);
  }

  protected override updated(changed: PropertyValues): void {
    if (changed.has("hass") && this.hass) {
      this.aggregator ??= new LiveAggregator(this.hass.language || "en");
      this.api = new PilotApi(this.hass);
      if (!this.unsubscribe) this.subscribe(this.hass);
    }
  }

  private subscribe(hass: HomeAssistant): void {
    const subscription = new PilotApi(hass).subscribe((payload) => {
      this.payload = payload;
      this.error = "";
    });
    this.unsubscribe = subscription;
    subscription.catch((error: unknown) => {
      this.error = (error as { message?: string }).message ?? String(error);
      this.unsubscribe = undefined;
    });
  }

  private onSelect = (event: CustomEvent<string>) => {
    this.selected = event.detail;
    this.tab = "tree";
    this.pane.showDetail();
    void this.updateComplete.then(() => this.revealPane());
  };
  private onTab(tab: Tab): void {
    this.tab = tab;
    // The tree tab is also the way back to the tree on a narrow screen.
    if (tab === "tree") this.pane.showTree();
  }
  private onBack = () => {
    this.pane.showTree();
    void this.updateComplete.then(() => this.revealPane());
  };
  /** On a narrow screen one pane replaced the other: start at its top, focus in it. */
  private revealPane(): void {
    const detail = this.pane.current === "detail";
    const shown = this.renderRoot.querySelector<HTMLElement>(detail ? ".back" : "aside");
    const other = this.renderRoot.querySelector<HTMLElement>(detail ? "aside" : "main");
    // On a wide screen both panes show and nothing must move.
    if (!shown || !other || other.offsetParent) return;
    shown.focus({ preventScroll: true });
    const layout = this.renderRoot.querySelector(".layout");
    if (layout && layout.getBoundingClientRect().top < 0) layout.scrollIntoView();
  }
  private onEdit = (event: CustomEvent<string>) => {
    this.editing = event.detail;
  };
  private onMemoryEdit = (event: CustomEvent<string>) => {
    this.memoryNode = event.detail;
  };
  private onToast = (event: CustomEvent<string>) => {
    this.toast = event.detail;
    window.clearTimeout(this.toastTimer);
    this.toastTimer = window.setTimeout(() => (this.toast = ""), 6000);
  };
  private onClose = () => {
    this.editing = "";
    this.memoryNode = "";
  };

  protected override render() {
    return html`
      <header>
        <div class="brand">
          <vivid-pilot-logo size="34"></vivid-pilot-logo>
          <span>Vivid Pilot</span>
        </div>
        <nav aria-label=${t("nav_modules")}>
          ${TABS.map(
            ([id, label, icon]) =>
              html`<button
                type="button"
                class="tab ${this.tab === id ? "active" : ""}"
                aria-current=${this.tab === id ? "page" : "false"}
                @click=${() => this.onTab(id)}
              >
                ${renderIcon(icon, "currentColor", 17)}<span>${t(label)}</span>
              </button>`,
          )}
        </nav>
        ${
          this.tab === "tree"
            ? html`<div class="modes" role="group" aria-label=${t("nav_view")}>
                ${MODES.map(
                  ([id, label, icon]) =>
                    html`<button
                      type="button"
                      class=${this.mode === id ? "on" : ""}
                      title=${t(label)}
                      aria-pressed=${this.mode === id ? "true" : "false"}
                      @click=${() => (this.mode = id)}
                    >
                      ${renderIcon(icon, "currentColor", 17)}<span>${t(label)}</span>
                    </button>`,
                )}
              </div>`
            : nothing
        }
      </header>
      ${this.renderBody()}
    `;
  }

  private renderBody() {
    if (this.error) return html`<p class="message">${t("error", { message: this.error })}</p>`;
    if (!this.hass || !this.payload || !this.aggregator || !this.api) {
      return html`<p class="message muted">${t("loading")}</p>`;
    }
    const model = new PanelModel(this.hass, this.payload, this.api, this.aggregator);
    return html`
      <div
        class="layout"
        @vp-select=${this.onSelect}
        @vp-edit-leaf=${this.onEdit}
        @vp-memory-edit=${this.onMemoryEdit}
        @vp-close=${this.onClose}
        @vp-toast=${this.onToast}
      >
        <div class="panes ${this.pane.current}">
          ${
            this.tab === "tree"
              ? this.renderTree(model)
              : keyed(this.tab, html`<main class="full enter">${this.renderTab(model)}</main>`)
          }
        </div>
        ${
          this.editing
            ? html`<vivid-pilot-leaf-editor
                .model=${model}
                entityId=${this.editing}
              ></vivid-pilot-leaf-editor>`
            : nothing
        }
        ${
          this.memoryNode
            ? html`<vivid-pilot-memory-editor
                .model=${model}
                node=${this.memoryNode}
              ></vivid-pilot-memory-editor>`
            : nothing
        }
      </div>
    `;
  }

  private renderTree(model: PanelModel) {
    // The graph needs the whole width: it replaces the side tree.
    if (this.mode === "graph") {
      return keyed(
        "graph",
        html`<main class="full enter">
          <vivid-pilot-graph .model=${model} selected=${this.selected}></vivid-pilot-graph>
        </main>`,
      );
    }
    return keyed(
      "list",
      html`
        <aside class="enter" tabindex="-1">
          <vivid-pilot-tree .model=${model} selected=${this.selected}></vivid-pilot-tree>
        </aside>
        <main>
          <button type="button" class="back" @click=${this.onBack}>
            ${renderIcon(CHEVRON_ICON, "currentColor", 16)}<span>${t("back_to_tree")}</span>
          </button>
          ${
            this.selected === "labels"
              ? html`<vivid-pilot-labels-view .model=${model}></vivid-pilot-labels-view>`
              : html`<vivid-pilot-node
                  .model=${model}
                  selected=${this.selected}
                ></vivid-pilot-node>`
          }
        </main>
      `,
    );
  }

  private renderTab(model: PanelModel) {
    switch (this.tab) {
      case "memory":
        return html`<vivid-pilot-memory-tab .model=${model}></vivid-pilot-memory-tab>`;
      default:
        return html`<vivid-pilot-utilities-tab .model=${model}></vivid-pilot-utilities-tab>`;
    }
  }

  static override styles = [themeTokens, sharedStyles, panelStyles];
}
