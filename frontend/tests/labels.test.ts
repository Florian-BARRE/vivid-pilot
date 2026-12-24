// ====== Code Summary ======
// Unit tests of the label groups in the panel: node keys never confused with
// rooms, words for notifications and positions, lookups of PanelModel.

import { describe, expect, it } from "vitest";

import type { PilotApi } from "../src/api/pilot-api";
import { setLanguage } from "../src/i18n";
import { deviceCount } from "../src/tree/labels";
import { LiveAggregator } from "../src/tree/live-aggregator";
import { PanelModel } from "../src/tree/panel-model";
import {
  childKey,
  labelKey,
  parseNodeKey,
  type CategoryNode,
  type LabelNode,
  type PilotPayload,
  type TreeLeaf,
} from "../src/tree/types";
import type { HassEntityState, HomeAssistant } from "../src/types/home-assistant";

const leaf = (
  entity_id: string,
  category: TreeLeaf["category"],
  device_id: string | null,
): TreeLeaf => ({ entity_id, name: entity_id, category, source: "auto", reason: "", device_id });

const phone = (name: string) => ({
  notify: leaf(`notify.${name}`, "notify", name),
  tracker: leaf(`device_tracker.${name}`, "tracker", name),
});
const [alpha, beta, gamma] = [phone("alpha"), phone("beta"), phone("gamma")];

const notify: CategoryNode = {
  category: "notify",
  leaves: [alpha.notify, beta.notify, gamma.notify],
};
const tracker: CategoryNode = {
  category: "tracker",
  leaves: [alpha.tracker, beta.tracker, gamma.tracker],
};
const phones: LabelNode = {
  label_id: "phones",
  name: "Phones",
  icon: null,
  color: "indigo",
  grouped: true,
  categories: [notify, tracker],
};

const states = Object.fromEntries(
  (
    [
      ["notify.alpha", "unknown"],
      ["notify.beta", "2026-12-01T08:00:00+00:00"],
      ["notify.gamma", "unavailable"],
      ["device_tracker.alpha", "home"],
      ["device_tracker.beta", "Office"],
      ["device_tracker.gamma", "unknown"],
      ["sensor.home_power", "120"],
    ] as const
  ).map(([entity_id, state]): [string, HassEntityState] => [
    entity_id,
    { entity_id, state, attributes: {} },
  ]),
);

describe("label node keys", () => {
  it("tells a label from a room and from the home", () => {
    expect(parseNodeKey(labelKey("phones"))).toEqual({
      areaId: null,
      labelId: "phones",
      category: null,
    });
    expect(parseNodeKey("salon__led")).toEqual({
      areaId: "salon",
      labelId: null,
      category: "led",
    });
    expect(childKey("label:phones", "battery")).toBe("label:phones__battery");
    expect(childKey("label:phones__notify", "battery")).toBe("label:phones__battery");
  });
});

describe("phones in the panel", () => {
  const aggregator = new LiveAggregator("en");
  const text = (item: TreeLeaf) => aggregator.leaf(item, states).text;

  it("says where a phone is, and never calls an unknown position away", () => {
    setLanguage("en");
    expect(text(alpha.tracker)).toBe("at home");
    expect(text(beta.tracker)).toBe("Office");
    expect(text(gamma.tracker)).toBe("position unknown");
    expect(aggregator.category(tracker, states).text).toBe("1/3");
  });

  it("counts a phone never notified as ready", () => {
    expect(text(alpha.notify)).toBe("ready");
    expect(text(gamma.notify)).toBe("unavailable");
    expect(aggregator.category(notify, states).text).toBe("2/3");
  });

  it("finds label members and gives a label no power", () => {
    const payload = {
      tree: { rooms: [], unassigned: [], ignored: [], labels: [phones] },
      entities: { all: { "sensor:power": "sensor.home_power" } },
    } as unknown as PilotPayload;
    const hass = { language: "en", states } as unknown as HomeAssistant;
    const model = new PanelModel(hass, payload, {} as PilotApi, aggregator);
    expect(model.place("device_tracker.alpha")?.room).toBeNull();
    expect(model.leaves()).toHaveLength(6);
    expect(deviceCount(phones)).toBe(3);
    expect(model.powerOf("all")).toBe(120);
    expect(model.powerOf("label:phones")).toBeNull();
  });
});
