// @vitest-environment jsdom
import React from "react";
import { afterEach, describe, it, expect } from "vitest";
import { cleanup, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { Explain } from "../Explain";
afterEach(cleanup);
describe("Explainability deep links", () => {
  it("falls back safely for prototype-name section/flow values", () => {
    render(
      <MemoryRouter
        initialEntries={["/explain?section=constructor&flow=toString&step=1.5"]}
      >
        <Explain />
      </MemoryRouter>,
    );
    expect(
      screen.getByRole("heading", { name: "Simplified PatchCore" }),
    ).toBeTruthy();
    expect(
      screen.getByRole("heading", { name: "Extract frozen features" }),
    ).toBeTruthy();
  });
});
