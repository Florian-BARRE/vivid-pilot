// ====== Code Summary ======
// NarrowPane: which of the two panes of the tree tab (the tree, the page of
// the selected node) a screen too narrow for both shows. A wide screen shows
// both and ignores it; the styles decide which case applies.

import type { ReactiveController, ReactiveControllerHost } from "lit";

export type Pane = "tree" | "detail";

export class NarrowPane implements ReactiveController {
  private pane: Pane = "tree";

  constructor(private readonly host: ReactiveControllerHost) {
    host.addController(this);
  }

  /** Nothing to set up; a controller declares at least one host callback. */
  hostConnected(): void {}

  /** The pane a narrow screen shows. */
  get current(): Pane {
    return this.pane;
  }

  /** A node was picked: its page is what the user asked to see. */
  showDetail(): void {
    this.show("detail");
  }

  /** Back to the tree, to pick another node. */
  showTree(): void {
    this.show("tree");
  }

  private show(pane: Pane): void {
    if (this.pane === pane) return;
    this.pane = pane;
    this.host.requestUpdate();
  }
}
