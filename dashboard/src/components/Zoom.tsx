"use client";

import { useReactFlow, type FitViewOptions } from "@xyflow/react";
import { FiMaximize, FiMinus, FiPlus } from "react-icons/fi";

/** Zoom out, fit and zoom in, in the corner of a map. Goes inside <ReactFlow>. */
export function Zoom({ fit }: { fit: FitViewOptions }) {
  const { zoomIn, zoomOut, fitView } = useReactFlow();
  return (
    <div className="zoom">
      <button type="button" className="btn btn-icon" aria-label="Zoom out" onClick={() => void zoomOut()}>
        <FiMinus aria-hidden />
      </button>
      <button type="button" className="btn btn-icon" aria-label="Fit the map" onClick={() => void fitView(fit)}>
        <FiMaximize aria-hidden />
      </button>
      <button type="button" className="btn btn-icon" aria-label="Zoom in" onClick={() => void zoomIn()}>
        <FiPlus aria-hidden />
      </button>
    </div>
  );
}
