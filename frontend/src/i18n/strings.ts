// ====== Code Summary ======
// The panel's words by language. English is the reference of the keys; the
// words themselves are in en.ts and fr.ts.

import { en } from "./en";
import { fr } from "./fr";

export type StringKey = keyof typeof en;

export const STRINGS: Record<"en" | "fr", Record<StringKey, string>> = { en, fr };
