// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import "@testing-library/jest-dom/vitest";
import { afterEach, describe, expect, it } from "vitest";
import { Inspector } from "../src/components/Inspector";
import { Simulation } from "../src/simulation/simulation";

afterEach(cleanup);

function makeSim(): Simulation {
  return new Simulation("game_of_life", { shape: [5, 5], initialize: false });
}

describe("Inspector", () => {
  it("prompts for a selection when nothing is selected", () => {
    render(<Inspector sim={makeSim()} selected={null} />);

    expect(
      screen.getByText("Tap a cell on the canvas to inspect it."),
    ).toBeInTheDocument();
  });

  it("prompts for a selection when there is no simulation", () => {
    render(<Inspector sim={null} selected={{ col: 0, row: 0 }} />);

    expect(
      screen.getByText("Tap a cell on the canvas to inspect it."),
    ).toBeInTheDocument();
  });

  it("shows the selected cell's coordinates, value and neighbour counts", () => {
    const sim = makeSim();
    sim.grid.set([1, 1], 1);
    sim.grid.set([0, 0], 1);
    sim.grid.set([1, 0], 1);

    const { container } = render(
      <Inspector sim={sim} selected={{ col: 1, row: 1 }} />,
    );

    const values = Array.from(container.querySelectorAll(".v")).map(
      (node) => node.textContent,
    );
    // col, row, neighbours, live neighbours, dtype, states
    expect(values).toEqual(["1", "1", "8", "2", "int32", "2"]);
  });

  it("writes an edited value back to the grid", () => {
    const sim = makeSim();
    const { container } = render(
      <Inspector sim={sim} selected={{ col: 2, row: 3 }} />,
    );
    const input = container.querySelector(
      'input[type="number"]',
    ) as HTMLInputElement;

    fireEvent.change(input, { target: { value: "2" } });

    expect(sim.grid.get([3, 2])).toBe(2);
  });
});
