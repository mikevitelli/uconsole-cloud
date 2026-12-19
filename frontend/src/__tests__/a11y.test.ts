import { describe, it, expect } from "vitest";
import fs from "fs";

// Form fields the sign-in and linking flows show. A placeholder is not a label: screen readers
// may skip it and it disappears once typed over (WCAG 2.2, 1.3.1 and 4.1.2).
const FILES = ["src/components/DeviceCodeForm.tsx", "src/components/RepoLinker.tsx"];

describe("form fields have accessible names", () => {
  for (const file of FILES) {
    it(`${file}: every text input and select carries aria-label or sits in a <label>`, () => {
      const source = fs.readFileSync(file, "utf-8");
      // The opening tag runs to its self-closing "/>" or to a line holding only ">". JSX
      // attributes contain arrows (=>), so the tag can't be cut at the first ">".
      const fields = [...source.matchAll(/<(input|select)\b/g)].map((m) => {
        const rest = source.slice(m.index);
        const end = rest.search(/\/>|\n\s*>/);
        return { tag: m[1], attrs: rest.slice(0, end === -1 ? 600 : end) };
      });
      expect(fields.length).toBeGreaterThan(0);
      for (const { tag, attrs } of fields) {
        if (/type="checkbox"/.test(attrs)) continue; // wrapped in a <label> with its text
        expect(attrs, `${tag} in ${file}`).toMatch(/aria-label=/);
      }
    });
  }
});
