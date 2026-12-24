// ====== Code Summary ======
// VividPilotLabelsView: the page of the "Labels" section. It says in plain
// words what a label group is for and how to create one, then lists the
// labels in use; with none, the steps take the whole page.

import { LitElement, css, html, nothing } from "lit";

import { plural, t } from "../i18n";
import { renderIcon } from "../theme/icon";
import { renderLabelIcon } from "../theme/label-icon";
import { sharedStyles, themeTokens } from "../theme/styles";
import { UI_ICONS } from "../theme/ui-icons";
import { deviceCount } from "../tree/labels";
import type { PanelModel } from "../tree/panel-model";
import { labelKey, type LabelNode } from "../tree/types";

export class VividPilotLabelsView extends LitElement {
  static override properties = { model: { attribute: false } };

  model?: PanelModel;

  protected override render() {
    const model = this.model;
    if (!model) return nothing;
    return html`
      <section class="card intro enter">
        <h1>${t("labels")}</h1>
        <p>${t("labels_what")}</p>
      </section>
      ${
        model.labels.length
          ? html`<div class="grid stagger">
              ${model.labels.map((label) => this.renderLabel(label))}
            </div>`
          : nothing
      }
      ${this.renderSteps(model.labels.length === 0)}
    `;
  }

  private renderLabel(label: LabelNode) {
    const open = () =>
      this.dispatchEvent(
        new CustomEvent("vp-select", {
          detail: labelKey(label.label_id),
          bubbles: true,
          composed: true,
        }),
      );
    return html`
      <button type="button" class="card label ${label.grouped ? "" : "off"}" @click=${open}>
        ${renderLabelIcon(label, 22)}
        <span class="text">
          <span class="name">${label.name}</span>
          <span class="muted"
            >${label.grouped ? plural("devices", deviceCount(label)) : t("label_off")}</span
          >
        </span>
      </button>
    `;
  }

  private renderSteps(empty: boolean) {
    return html`
      <section class="card steps enter">
        <h2>
          ${renderIcon(UI_ICONS.label, "currentColor", 18)}
          ${empty ? t("labels_empty") : t("labels_steps_title")}
        </h2>
        ${empty ? html`<p class="muted">${t("labels_empty_note")}</p>` : nothing}
        <ol>
          <li>${t("labels_step_1")}</li>
          <li>${t("labels_step_2")}</li>
          <li>${t("labels_step_3")}</li>
        </ol>
        <a href="/config/devices/dashboard">${t("labels_open_devices")}</a>
      </section>
    `;
  }

  static override styles = [
    themeTokens,
    sharedStyles,
    css`
      :host {
        display: flex;
        flex-direction: column;
        gap: 16px;
      }
      section {
        padding: 20px 22px;
      }
      h1 {
        margin: 0 0 8px;
        font-size: 28px;
        font-weight: 500;
      }
      h2 {
        display: flex;
        align-items: center;
        gap: 8px;
        margin: 0;
        font-size: 16px;
      }
      p,
      ol {
        max-width: 68ch;
        line-height: 1.5;
      }
      p {
        margin: 0;
      }
      .steps p {
        margin-top: 8px;
      }
      ol {
        margin: 12px 0 16px;
        padding-left: 22px;
      }
      li + li {
        margin-top: 8px;
      }
      a {
        display: inline-flex;
        align-items: center;
        min-height: 40px;
        padding: 0 16px;
        border-radius: 12px;
        background: var(--vp-primary);
        color: var(--text-primary-color, #fff);
        font-weight: 600;
        text-decoration: none;
      }
      a:focus-visible,
      .label:focus-visible {
        outline: 2px solid var(--vp-primary);
        outline-offset: 2px;
      }
      .grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
        gap: 12px;
      }
      .label {
        display: flex;
        align-items: center;
        gap: 14px;
        min-height: 64px;
        padding: 12px 16px;
        text-align: left;
        cursor: pointer;
      }
      .label:hover {
        background: var(--vp-raised);
      }
      .label.off {
        opacity: 0.6;
      }
      .text {
        display: flex;
        flex-direction: column;
        min-width: 0;
      }
      .name {
        font-weight: 600;
        overflow-wrap: anywhere;
      }
      .text .muted {
        font-size: 12px;
      }
    `,
  ];
}
