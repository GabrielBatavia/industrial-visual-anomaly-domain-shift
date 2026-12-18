// @vitest-environment jsdom
import { afterEach, describe, expect, it, vi } from "vitest";
import { act, cleanup, renderHook, waitFor } from "@testing-library/react";
import { useResource } from "./common";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe("Request identity during view changes", () => {
  it("never exposes a previous experiment response in a render for the next path", async () => {
    const pending = new Map<string, (value: unknown) => void>();
    vi.stubGlobal(
      "fetch",
      vi.fn(
        (url: string) => new Promise((resolve) => pending.set(url, resolve)),
      ),
    );
    const seen: { path: string; data: any }[] = [];
    const { result, rerender } = renderHook(
      ({ path }) => {
        const resource = useResource(path);
        seen.push({ path, data: resource.data });
        return resource;
      },
      { initialProps: { path: "/fixture-a" } },
    );
    await act(async () =>
      pending.get("/api/fixture-a")!({
        ok: true,
        json: async () => ({ kind: "a" }),
      }),
    );
    await waitFor(() => expect(result.current.data).toEqual({ kind: "a" }));
    rerender({ path: "/fixture-b" });
    expect(
      seen.filter((r) => r.path === "/fixture-b").every((r) => r.data === null),
    ).toBe(true);
    await act(async () =>
      pending.get("/api/fixture-b")!({
        ok: true,
        json: async () => ({ kind: "b" }),
      }),
    );
    await waitFor(() => expect(result.current.data).toEqual({ kind: "b" }));
    expect(
      seen
        .filter((r) => r.path === "/fixture-b")
        .every((r) => r.data === null || r.data.kind === "b"),
    ).toBe(true);
  });

  it("ignores a late response after the selected request has changed", async () => {
    const pending = new Map<string, (value: unknown) => void>();
    vi.stubGlobal(
      "fetch",
      vi.fn(
        (url: string) => new Promise((resolve) => pending.set(url, resolve)),
      ),
    );
    const { result, rerender } = renderHook(({ path }) => useResource(path), {
      initialProps: { path: "/fixture-a" },
    });
    rerender({ path: "/fixture-b" });
    await act(async () =>
      pending.get("/api/fixture-b")!({
        ok: true,
        json: async () => ({ kind: "b" }),
      }),
    );
    await act(async () =>
      pending.get("/api/fixture-a")!({
        ok: true,
        json: async () => ({ kind: "a" }),
      }),
    );
    expect(result.current.data).toEqual({ kind: "b" });
    expect(result.current.error).toBe("");
  });
});
