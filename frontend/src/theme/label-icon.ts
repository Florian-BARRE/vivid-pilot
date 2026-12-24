// ====== Code Summary ======
// renderLabelIcon: a label's own icon and colour, as Home Assistant shows
// them (its <ha-icon> element draws the "mdi:" icons), or a plain tag.

import { html } from "lit";

import type { LabelNode } from "../tree/types";
import { renderIcon } from "./icon";
import { UI_ICONS } from "./ui-icons";

const DEFAULT_COLOR = "#8a3ffc";

/** A label's colour: a Home Assistant colour name ("indigo") or a CSS colour. */
export function labelColor(label: LabelNode): string {
  if (!label.color) return DEFAULT_COLOR;
  return /^[a-z-]+$/.test(label.color)
    ? `var(--${label.color}-color, ${DEFAULT_COLOR})`
    : label.color;
}

export function renderLabelIcon(label: LabelNode, size = 18) {
  const color = labelColor(label);
  if (!label.icon || !customElements.get("ha-icon")) {
    return renderIcon(UI_ICONS.label, color, size);
  }
  return html`<ha-icon
    icon=${label.icon}
    style="color: ${color}; --mdc-icon-size: ${size}px"
    aria-hidden="true"
  ></ha-icon>`;
}
