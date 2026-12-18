import { describe, expect, it } from "vitest";
import { referenceHref, sourceHref } from "./EvidenceLinks";

const roots = [
  { id: "parent", path: "F:\\Research" },
  { id: "active", path: "F:\\Research\\Casting" },
];

describe("Historical source destinations", () => {
  it("uses the most specific approved Windows root and preserves path encoding", () => {
    const target = referenceHref(
      "f:\\research\\casting\\docs\\note & result.md",
      roots,
    )!;
    const params = new URL(target, "http://localhost").searchParams;
    expect(params.get("root")).toBe("active");
    expect(params.get("path")).toBe("docs/note & result.md");
  });

  it("retains unknown historical paths as text instead of inventing a viewer root", () => {
    expect(referenceHref("F:\\Other\\note.md", roots)).toBeNull();
    expect(referenceHref("note.md", roots)).toBeNull();
    expect(referenceHref("note.md", roots, "active")).toBe(
      sourceHref("active", "note.md"),
    );
  });

  it("rejects traversal, network paths, and URI schemes", () => {
    for (const path of [
      "../secret.txt",
      "F:/Research/Casting/../secret.txt",
      "//server/share/note.md",
      "https://example.com",
      "file:secret.txt",
    ]) {
      expect(referenceHref(path, roots, "active")).toBeNull();
    }
  });
});
