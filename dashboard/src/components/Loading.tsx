import { Shell, type Section } from "./Shell";

/** The frame with grey shapes where the page will be, shown while GitHub answers. */
export function Loading({ current, shape = "cards", children }: { current: Section; shape?: "board" | "cards"; children: string }) {
  return (
    <Shell current={current}>
      {shape === "board" ? (
        <div className="skelpage is-board">
          <div className="skelboard" role="progressbar" aria-label={children}>
            {Array.from({ length: 15 }, (_, i) => (
              <span key={i} className="skel" />
            ))}
          </div>
        </div>
      ) : (
        <div className="skelpage">
          <div className="skelgrid" role="progressbar" aria-label={children}>
            {Array.from({ length: 6 }, (_, i) => (
              <span key={i} className="skel" />
            ))}
          </div>
        </div>
      )}
    </Shell>
  );
}
