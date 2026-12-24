// ====== Code Summary ======
// Facts about a label the panel shows in several places.

import type { LabelNode } from "./types";

/** How many devices a label gathers (an entity without a device counts as one). */
export function deviceCount(label: LabelNode): number {
  const leaves = label.categories.flatMap((node) => node.leaves);
  return new Set(leaves.map((leaf) => leaf.device_id ?? leaf.entity_id)).size;
}
