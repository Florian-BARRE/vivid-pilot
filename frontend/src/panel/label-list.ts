// ====== Code Summary ======
// VividPilotLabelList: the labels in the side tree, under the rooms. Always
// there, even empty, so the feature can be found: its title opens the page
// that explains it. Fires "vp-select" with "labels" or "label:<id>".

import { LitElement, css, html, nothing } from "lit";

import { plural, t } from "../i18n";
import { renderIcon } from "../theme/icon";
import { renderLabelIcon } from "../theme/label-icon";
import { sharedStyles, themeTokens } from "../theme/styles";
import { UI_ICONS } from "../theme/ui-icons";
import { deviceCount } from "../tree/labels";
import type { PanelModel } from "../tree/panel-model";
import { labelKey, type LabelNode } from "../tree/types";

export class VividPilotLabelList extends LitElement {
  static override properties = {
    model: { attribute: false },
    selected: { type: String },
  };

  model?: PanelModel;
  selected = "";

  private select(key: string): void {
    this.dispatchEvent(
      new CustomEvent("vp-select", { detail: key, bubbles: true, composed: true }),
    );
  }

  protected override render() {
    const model = this.model;
    if (!model) return nothing;
    return html`
      <button
        type="button"
        class="row title ${this.selected === "labels" ? "selected" : ""}"
        @click=${() => this.select("labels")}
      >
        ${renderIcon(UI_ICONS.label, "currentColor")}
        <span class="name">${t("labels")}</span>
      </button>
      ${
        model.labels.length
          ? html`<div class="labels">${model.labels.map((label) => this.renderLabel(label))}</div>`
          : nothing
      }
    `;
  }

  private renderLabel(label: LabelNode) {
    const key = labelKey(label.label_id);
    const count = deviceCount(label);
    return html`
      <button
        type="button"
        class="row ${this.selected.split("__")[0] === key ? "selected" : ""} ${label.grouped ? "" : "off"}"
        title=${label.grouped ? "" : t("label_off")}
        @click=${() => this.select(key)}
      >
        ${renderLabelIcon(label, 16)}
        <span class="name">${label.name}</span>
        <span class="count" title=${plural("devices", count)}>${count}</span>
      </button>
    `;
  }

  static override styles = [
    themeTokens,
    sharedStyles,
    css`
      :host {
        display: block;
        margin-top: 8px;
        padding-top: 8px;
        border-top: 1px solid var(--vp-divider);
      }
      .row {
        display: flex;
        align-items: center;
        gap: 8px;
        width: 100%;
        min-height: 44px;
        padding: 0 10px;
        border: 0;
        border-radius: 10px;
        background: transparent;
        cursor: pointer;
        text-align: left;
        box-sizing: border-box;
      }
      .row:hover {
        background: var(--vp-raised);
      }
      .row.selected {
        background: var(--vp-selected);
      }
      .row.off {
        opacity: 0.6;
      }
      .name {
        flex: 1;
        min-width: 0;
        font-weight: 500;
        line-height: 1.3;
        overflow-wrap: anywhere;
      }
      .title .name {
        font-weight: 700;
      }
      .labels {
        margin-left: 12px;
        border-left: 1px solid var(--vp-divider);
        padding-left: 6px;
      }
      .count {
        font-size: 12px;
        font-weight: 600;
        padding: 2px 8px;
        border-radius: 999px;
        background: var(--vp-raised);
      }
    `,
  ];
}
