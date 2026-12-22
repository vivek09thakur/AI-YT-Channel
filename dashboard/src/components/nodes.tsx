"use client";

import { Handle, Position, type Node, type NodeProps } from "@xyflow/react";
import { nextTier, pct, type MeterChannel } from "@/lib/meter";
import { OPT_IN, PLATFORMS, type Group, type Platform } from "@/lib/model";
import type { AccountInfo, WorkflowInfo } from "@/lib/state";
import { PlatformIcon } from "./icons";
import { stateDot, stateText } from "./status";
import { STREAM_ICON } from "./stream";

export type WfNode = Node<{ wf: WorkflowInfo }, "workflow">;
/** `stream`: the upload group whose lane the account is drawn in; none for an account that takes every group. */
export type AccNode = Node<{ acc: AccountInfo; meter?: MeterChannel | null; stream?: Group }, "account">;
export type GhostNode = Node<{ platform: Platform; lane: string }, "ghost">;
export type LaneNode = Node<{ word: string; hint?: string }, "lane">;
export type JunctionNode = Node<Record<string, never>, "junction">;
export type GroupNode = Node<{ group: Group; ok: boolean }, "upgroup">;
export type BandNode = Node<{ group?: Group; paused?: boolean }, "band">;
export type BoardNode = WfNode | AccNode | GhostNode | LaneNode | JunctionNode | GroupNode | BandNode;

export const WF_W = 290;
export const WF_H = 80;
export const ACC_W = 272;
export const ACC_H = 80;
export const GROUP_W = 96;
export const GROUP_H = 28;

export function WorkflowNode({ data }: NodeProps<WfNode>) {
  const { wf } = data;
  const count = wf.paused ? `${wf.todayCount} posted` : `${wf.todayCount} of ${wf.target} posted`;
  const Icon = STREAM_ICON[wf.id];
  return (
    <div className={`tile tile-workflow tile-stream stream-${wf.id}${wf.paused ? " tile-paused" : ""}`} role="button" aria-label={`${wf.title}: ${count} today, ${stateText(wf)}`}>
      <Handle type="source" position={Position.Right} />
      <span className="tile-socket" aria-hidden>
        <Icon />
      </span>
      <div className="tile-body">
        <div className="flex items-center justify-between gap-2">
          <span className="leading-6 truncate">{wf.title}</span>
          <span className={stateDot(wf)} aria-hidden />
        </div>
        <div className="flex items-center justify-between gap-2 text-[12px] text-slate tabular-nums">
          <span className="inline-flex items-center gap-1.5 shrink-0">
            {!wf.paused && (
              <span className="pips" aria-hidden>
                {Array.from({ length: wf.target }, (_, i) => (
                  <i key={i} className={i < wf.todayCount ? "on" : undefined} />
                ))}
              </span>
            )}
            {count}
          </span>
          <span className="truncate">{stateText(wf)}</span>
        </div>
      </div>
    </div>
  );
}

export function AccountNode({ data }: NodeProps<AccNode>) {
  const { acc, meter, stream } = data;
  const planned = !acc.configured && acc.fields.every((f) => !f.present);
  const status = acc.configured ? "Ready" : planned ? "Secrets missing" : `${acc.missing.length} secrets missing`;
  // the Partner Program meter, when the Maintain workflow has written one for this channel: "7 % to fan funding"
  const tier = meter ? nextTier(meter) : null;
  const toward = tier ? (tier.met ? "Every tier met" : `${pct(tier.overall)} to ${tier.name.toLowerCase()}`) : null;
  const label = [`${acc.name}, ${PLATFORMS[acc.platform].label}, ${status}`, meter?.headline].filter(Boolean).join(". ");
  return (
    <div className={`tile tile-account${stream ? ` tile-stream stream-${stream}` : ""}`} role="button" aria-label={label} title={meter?.headline ?? status}>
      <Handle type="target" position={Position.Left} />
      <span className="tile-socket" aria-hidden>
        <PlatformIcon platform={acc.platform} />
      </span>
      <div className="tile-body">
        <div className="flex items-center justify-between gap-2">
          <span className="leading-6 truncate">{acc.name}</span>
          <span className={`dot ${acc.configured ? "dot-ok" : "dot-bad"}`} aria-hidden />
        </div>
        <div className="flex items-center justify-between gap-2 text-[12px] text-slate">
          <span className="font-mono text-[11.5px] truncate">{acc.legacy ? "legacy secrets" : acc.key}</span>
          {!acc.configured ? <span className="text-sindoor truncate">{status}</span> : toward && <span className="truncate tabular-nums">{toward}</span>}
        </div>
      </div>
    </div>
  );
}

export function GhostSlotNode({ data }: NodeProps<GhostNode>) {
  const label = PLATFORMS[data.platform].label;
  return (
    <div className="tile tile-ghost" aria-label={`${data.lane}: no ${label} account yet`}>
      <Handle type="target" position={Position.Left} />
      <span className="inline-flex items-center gap-1.5 text-[13px]">
        <PlatformIcon platform={data.platform} className="shrink-0" />
        No {label} account
      </span>
    </div>
  );
}

export function LaneLabelNode({ data }: NodeProps<LaneNode>) {
  return (
    <div className="lane-word" aria-hidden="true">
      <span>{data.word}</span>
      {data.hint && <span className="lane-hint">{data.hint}</span>}
    </div>
  );
}

export function JunctionNodeView() {
  return (
    <div className="lane-junction" aria-hidden="true">
      <Handle type="target" position={Position.Left} />
      <Handle type="source" position={Position.Right} />
    </div>
  );
}

export function GroupNodeView({ data }: NodeProps<GroupNode>) {
  return (
    <div className={`group-pill stream-${data.group}${data.ok ? "" : " is-missing"}`} aria-label={`upload group ${data.group}`} title={OPT_IN.includes(data.group) ? `Only accounts whose _FOR secret lists ${data.group}` : `Accounts whose _FOR secret lists ${data.group} (or every group)`}>
      <Handle type="target" position={Position.Left} id="in" />
      <span className="font-mono">{data.group}</span>
      <Handle type="source" position={Position.Right} id="out" />
    </div>
  );
}

export function BandNodeView({ data }: NodeProps<BandNode>) {
  return <div className={`lane-band${data.group ? ` stream-${data.group}` : ""}${data.paused ? " is-paused" : ""}`} aria-hidden="true" />;
}

export const nodeTypes = { workflow: WorkflowNode, account: AccountNode, ghost: GhostSlotNode, lane: LaneLabelNode, junction: JunctionNodeView, upgroup: GroupNodeView, band: BandNodeView };
