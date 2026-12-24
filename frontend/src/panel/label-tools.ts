// ====== Code Summary ======
// VividPilotLabelTools: under a label's title, the switch that uses it as a
// group or leaves it aside, and what the group offers to automations, each
// generated entity with one plain sentence.

import { LitElement, css, html, nothing } from "lit";

import { t, type StringKey } from "../i18n";
import { renderIcon } from "../theme/icon";
import { sharedStyles, themeTokens } from "../theme/styles";
import { UI_ICONS } from "../theme/ui-icons";
import { CATEGORIES } from "../tree/categories";
import type { PanelModel } from "../tree/panel-model";
import { childKey, labelKey, type CategoryId, type LabelNode } from "../tree/types";

/** What the group offers: the category, the generated entity, its sentence. */
const USES: Array<[CategoryId, string, StringKey]> = [
  ["notify", "notify:notify", "use_notify"],
  ["tracker", "binary_sensor:any_home", "use_any_home"],
  ["tracker", "binary_sensor:all_home", "use_all_home"],
  ["battery", "sensor:battery", "use_battery"],
  ["light", "light:group", "use_group"],
  ["led", "light:group", "use_group"],
  ["switch", "switch:group", "use_group"],
];

export class VividPilotLabelTools extends LitElement {
  static override properties = {
    model: { attribute: false },
    label: { attribute: false },
    error: { state: true },
  };

  model?: PanelModel;
  label?: LabelNode;
  error = "";

  private async setGrouped(input: HTMLInputElement): Promise<void> {
    try {
      this.error = "";
      await this.model!.api.setLabelGrouped(this.label!.label_id, input.checked);
    } catch (error) {
      // The switch goes back to what Home Assistant really holds.
      input.checked = this.label!.grouped;
      this.error = t("error", { message: (error as { message?: string }).message ?? "" });
    }
  }

  protected override render() {
    const { model, label } = this;
    if (!model || !label) return nothing;
    const uses = USES.flatMap(([category, kind, sentence]) => {
      const entity = model.generated(childKey(labelKey(label.label_id), category), kind);
      return entity ? [{ category, entity, sentence }] : [];
    });
    return html`
      <section class="card">
        <label class="switch-row">
          <span>
            <strong>${t("label_grouped")}</strong>
            <span class="muted"
              >${label.grouped ? t("label_grouped_note") : t("label_off_note")}</span
            >
          </span>
          <input
            type="checkbox"
            role="switch"
            class="switch"
            .checked=${label.grouped}
            @change=${(event: Event) => this.setGrouped(event.target as HTMLInputElement)}
          />
        </label>
        ${this.error ? html`<p class="error" role="alert">${this.error}</p>` : nothing}
        ${uses.length ? this.renderUses(model, uses) : nothing}
      </section>
    `;
  }

  private renderUses(
    model: PanelModel,
    uses: Array<{ category: CategoryId; entity: string; sentence: StringKey }>,
  ) {
    const positions = uses.some((use) => use.category === "tracker");
    return html`
      <h2>${t("label_use")}</h2>
      <ul>
        ${uses.map(({ category, entity, sentence }) => {
          const meta = CATEGORIES[category];
          return html`<li title=${entity}>
            ${renderIcon(meta.icon, meta.color, 18)}
            <span>
              <strong>${model.stateName(entity)}</strong>
              <span class="muted">${t(sentence)}</span>
            </span>
          </li>`;
        })}
      </ul>
      ${
        positions
          ? html`<p class="note muted">
              ${renderIcon(UI_ICONS.info, "currentColor", 14)} ${t("use_unknown_note")}
            </p>`
          : nothing
      }
    `;
  }

  static override styles = [
    themeTokens,
    sharedStyles,
    css`
      section {
        padding: 16px 20px;
      }
      .switch-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 16px;
        min-height: 44px;
        cursor: pointer;
      }
      strong,
      li .muted,
      .switch-row .muted {
        display: block;
      }
      strong {
        font-weight: 600;
        overflow-wrap: anywhere;
      }
      .muted {
        font-size: 13px;
        line-height: 1.4;
      }
      h2 {
        margin: 16px 0 10px;
        padding-top: 16px;
        border-top: 1px solid var(--vp-divider);
        font-size: 15px;
      }
      ul {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
        gap: 14px 24px;
        margin: 0;
        padding: 0;
        list-style: none;
      }
      li {
        display: flex;
        gap: 12px;
      }
      li svg {
        flex: none;
        margin-top: 1px;
      }
      .note {
        display: flex;
        align-items: center;
        gap: 6px;
        margin: 14px 0 0;
      }
      .note svg {
        flex: none;
      }
      .error {
        color: var(--error-color, #db4437);
      }
    `,
  ];
}
