"use client";

import { Handle, Position, type Node, type NodeProps } from "@xyflow/react";
import type { IconType } from "react-icons";
import { FiActivity, FiPackage, FiRefreshCw, FiSend, FiServer, FiUploadCloud, FiVideo } from "react-icons/fi";
import type { Group, Platform, WorkflowId } from "@/lib/model";
import type { FieldState } from "@/lib/state";
import type { InputDef, OutputDef, Presence, WorkflowKind, WorkflowNodeDef } from "@/lib/wiring";
import { PlatformIcon } from "./icons";
import { GroupNodeView, type GroupNode } from "./nodes";
import { STREAM_ICON } from "./stream";

export type { Presence } from "@/lib/wiring";
export { GROUP_H, GROUP_W } from "./nodes";

/** A group of secrets drawn as one card; its members are child nodes (chips) placed inside it. */
/** `tone`: every input of the cluster is set (ok), or one that is needed is missing (bad). */
export type ClusterNode = Node<{ word: string; hint?: string; summary: string; tone?: "ok" | "bad" }, "cluster">;
export type InputNode = Node<{ def: InputDef; presence: Presence }, "secret">;
export type FlowNode = Node<{ def: WorkflowNodeDef }, "flow">;
export type OutNode = Node<{ def: OutputDef }, "out">;
/** `stream`: the one upload group the account takes, when it takes exactly one. */
export type ChannelNode = Node<{ key: string; name: string; platform: Platform; configured: boolean; groups: string; stream: Group | null; fields: FieldState[] }, "channel">;
export type LabelNode = Node<{ word: string; hint?: string }, "label">;
export type WiringNode = ClusterNode | InputNode | FlowNode | OutNode | ChannelNode | LabelNode | GroupNode;

export const CL_W = 480;
export const CL_PAD = 10;
export const CL_HEAD = 30;
export const CHIP_W = 149;
export const CHIP_H = 40;
export const CHIP_GAP = 6;
// Wide enough for the longest workflow name next to the kind glyph, so no title is cut.
export const WF_W = 346;
export const WF_H = 66;
export const OUT_W = 240;
export const OUT_H = 50;
export const CH_W = 250;
export const CH_H = 56;

/** What a workflow is for, as the glyph at the head of its tile; the colour comes from the `kind-` class. */
export const KIND_ICON: Record<WorkflowKind, IconType> = { generate: FiVideo, upload: FiUploadCloud, action: FiPackage, check: FiActivity, maintain: FiRefreshCw, deploy: FiSend, service: FiServer };

/** The stream of videos a workflow tile stands for: a generator is one and takes its glyph and hue, as on the Board. */
export const streamOfFlow = (def: WorkflowNodeDef): WorkflowId | null => (def.kind === "generate" ? (def.id.slice(3) as WorkflowId) : null);

const hidden = { opacity: 0, pointerEvents: "none" as const };

export function ClusterNodeView({ data }: NodeProps<ClusterNode>) {
  return (
    <div className="wire-cluster" role="button" aria-label={`${data.word}: ${data.summary}`}>
      <Handle type="source" position={Position.Right} id="out" style={hidden} />
      <div className="wire-cluster-head">
        <span>{data.word}</span>
        <span className={`wire-meta${data.tone ? ` is-${data.tone}` : ""}`}>{data.summary}</span>
      </div>
    </div>
  );
}

export function InputNodeView({ data }: NodeProps<InputNode>) {
  const { def, presence } = data;
  const dot = presence.state === "set" ? "dot-ok" : presence.state === "missing" ? "dot-bad" : "";
  return (
    <div className="wire-chip" role="button" aria-label={`${def.name}, ${def.type}, ${presence.label}`} title={def.what}>
      <span className="font-mono text-[11px] truncate">{def.name}</span>
      <span className="wire-meta">
        {presence.state !== "unknown" && <span className={`dot ${dot}`} aria-hidden />}
        <span className="truncate">{presence.short}</span>
      </span>
    </div>
  );
}

export function FlowNodeView({ data }: NodeProps<FlowNode>) {
  const { def } = data;
  const stream = streamOfFlow(def);
  const Icon = stream ? STREAM_ICON[stream] : KIND_ICON[def.kind];
  return (
    <div className={`tile wire-tile wire-flow kind-${def.kind}${stream ? ` tile-stream stream-${stream}` : ""}`} role="button" aria-label={`${def.name}: ${def.when}`}>
      <Handle type="target" position={Position.Left} id="in" style={hidden} />
      <Handle type="source" position={Position.Right} id="out" style={hidden} />
      <Handle type="target" position={Position.Right} id="fb" style={hidden} />
      <span className="wire-kind" aria-hidden>
        <Icon />
      </span>
      <span className="wire-text">
        <span className="leading-5 truncate">{def.name}</span>
        <span className="wire-meta">
          <span className="truncate">{def.when}</span>
        </span>
      </span>
    </div>
  );
}

export function OutNodeView({ data }: NodeProps<OutNode>) {
  const { def } = data;
  return (
    <div className={`tile wire-tile wire-out${def.stream ? ` tile-stream stream-${def.stream}` : ""}`} role="button" aria-label={`${def.name}, ${def.place}`} title={def.what}>
      <Handle type="target" position={Position.Left} id="in" style={hidden} />
      <Handle type="source" position={Position.Left} id="back" style={hidden} />
      <span className="flex items-center gap-2 min-w-0">
        {def.stream && <span className="stream-mark" aria-hidden />}
        <span className="font-mono text-[12px] truncate">{def.name}</span>
      </span>
      <span className="wire-meta">
        <span className="truncate">{def.place}</span>
      </span>
    </div>
  );
}

export function ChannelNodeView({ data }: NodeProps<ChannelNode>) {
  return (
    <div className={`tile wire-tile wire-channel${data.stream ? ` tile-stream stream-${data.stream}` : ""}`} role="button" aria-label={`${data.name}, ${data.platform}, ${data.configured ? "ready" : "secrets missing"}`}>
      <Handle type="target" position={Position.Left} id="in" style={hidden} />
      <Handle type="source" position={Position.Left} id="back" style={hidden} />
      <span className="flex items-center justify-between gap-2">
        <span className="leading-5 truncate">{data.name}</span>
        <span className={`dot ${data.configured ? "dot-ok" : "dot-bad"}`} aria-hidden />
      </span>
      <span className="wire-meta">
        <span className="stream-glyph">
          <PlatformIcon platform={data.platform} className="shrink-0 text-[13px]" />
        </span>
        <span className="font-mono text-[11px] truncate">{data.key}</span>
        <span className="truncate">{data.groups}</span>
      </span>
    </div>
  );
}

export function LabelNodeView({ data }: NodeProps<LabelNode>) {
  return (
    <div className="lane-word" aria-hidden="true">
      <span>{data.word}</span>
      {data.hint && <span className="lane-hint">{data.hint}</span>}
    </div>
  );
}

export const wiringNodeTypes = { cluster: ClusterNodeView, secret: InputNodeView, flow: FlowNodeView, out: OutNodeView, channel: ChannelNodeView, label: LabelNodeView, upgroup: GroupNodeView };
