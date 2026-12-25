// ====== Code Summary ======
// Unit tests of NarrowPane: a narrow screen starts on the tree, shows the page
// of a picked node, comes back, and redraws the panel only on a real change.

import type { ReactiveController, ReactiveControllerHost } from "lit";
import { describe, expect, it } from "vitest";

import { NarrowPane } from "../src/panel/narrow-pane";

/** A host that only counts what the controller asks of it. */
class CountingHost implements ReactiveControllerHost {
  controllers: ReactiveController[] = [];
  updates = 0;
  readonly updateComplete = Promise.resolve(true);

  addController(controller: ReactiveController): void {
    this.controllers.push(controller);
  }
  removeController(): void {}
  requestUpdate(): void {
    this.updates += 1;
  }
}

describe("NarrowPane", () => {
  it("registers on its host and starts on the tree", () => {
    const host = new CountingHost();
    const pane = new NarrowPane(host);
    expect(host.controllers).toEqual([pane]);
    expect(pane.current).toBe("tree");
    expect(host.updates).toBe(0);
  });

  it("shows the page of a picked node, then the tree again", () => {
    const host = new CountingHost();
    const pane = new NarrowPane(host);
    pane.showDetail();
    expect(pane.current).toBe("detail");
    pane.showTree();
    expect(pane.current).toBe("tree");
    expect(host.updates).toBe(2);
  });

  it("does not redraw when the pane is already shown", () => {
    const host = new CountingHost();
    const pane = new NarrowPane(host);
    pane.showTree();
    pane.showDetail();
    pane.showDetail();
    expect(host.updates).toBe(1);
  });
});
