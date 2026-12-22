"use client";

import { Background, BackgroundVariant, ReactFlow, ReactFlowProvider, useReactFlow, type BuiltInEdge, type CoordinateExtent, type FitViewOptions } from "@xyflow/react";
import { useEffect, useMemo, useRef, useState } from "react";
import { GROUPS, OPT_IN, PLATFORMS, type Group, type Platform } from "@/lib/model";
import { meterFor } from "@/lib/meter";
import type { AccountInfo, Overview } from "@/lib/state";
import { AccountModal } from "./AccountModal";
import { AutoRefresh } from "./AutoRefresh";
import { ACC_H, ACC_W, GROUP_H, GROUP_W, WF_H, WF_W, nodeTypes, type BoardNode } from "./nodes";
import { streamColor } from "./stream";
import { WorkflowModal } from "./WorkflowModal";

// Three columns: the workflows, the upload group they post through (the value of an account's *_FOR secret), the accounts.
// One lane per group, every account drawn once; an account tagged for every group gets its own lane and a line from each group.
// A workflow sits in the lane of its channel's group. One that also posts through a second group (the mythology video's
// own YouTube channel) gets a line to that group's pill in the lane below, and one that uses only some of a group's
// accounts (the mythology video: Instagram only of group story) a line straight to them.
const WF_X = 0;
const COL_GAP = 72;
const GROUP_X = WF_W + COL_GAP;
const ACC_X = GROUP_X + GROUP_W + COL_GAP;
const GAP = 16;
const LANE_PAD = 28;
// The band behind a lane: how far it reaches past the tiles, and how far it stays from the lanes above and below.
const BAND_X = 28;
const BAND_Y = 8;
/** How far past the outermost tiles the canvas may be panned. */
const EXTENT_PAD = 80;

type Selection = { kind: "workflow"; id: string } | { kind: "account"; key: string } | null;
type Slot = { acc: AccountInfo } | { ghost: Platform };

const inert = { draggable: false, selectable: false, focusable: false, connectable: false } as const;
const FIT: FitViewOptions = { padding: "6%", maxZoom: 1 };
// A line carries the hue of the upload group it posts through. A missing link is dashed as well as red, so it is not
// taken for one of the warm stream hues.
const flow = (group: Group) => ({ style: { stroke: streamColor(group), strokeWidth: 1.6 } });
const missing = { style: { stroke: "var(--color-sindoor)", strokeWidth: 1.4, strokeDasharray: "5 4" } };
// Curved edges, the same line the wiring page draws.
const curve = { type: "default" } as const;

function stack(n: number, h: number) {
  return n ? n * h + (n - 1) * GAP : 0;
}

// Fits the view once the tiles are measured and again whenever the box changes size. fitView is asked for directly:
// React Flow holds the request until every node is measured. useNodesInitialized cannot be the gate here, because
// it only turns true when the node list changes after measuring, and these pages never change it.
function Refit({ container }: { container: React.RefObject<HTMLDivElement | null> }) {
  const { fitView } = useReactFlow();
  useEffect(() => {
    fitView(FIT);
    const el = container.current;
    if (!el) return;
    const ro = new ResizeObserver(() => fitView(FIT));
    ro.observe(el);
    return () => ro.disconnect();
  }, [fitView, container]);
  return null;
}

export function Board(props: { overview: Overview }) {
  return (
    <ReactFlowProvider>
      <BoardInner {...props} />
    </ReactFlowProvider>
  );
}

function BoardInner({ overview }: { overview: Overview }) {
  const [sel, setSel] = useState<Selection>(null);
  const box = useRef<HTMLDivElement>(null);

  const { nodes, edges, extent } = useMemo(() => {
    const nodes: BoardNode[] = [];
    const edges: BuiltInEdge[] = [];
    let top = 0;

    const byPlatform = (list: AccountInfo[], p: Platform) => list.filter((a) => a.platform === p).sort((a, b) => a.key.localeCompare(b.key, undefined, { numeric: true }));
    const platforms = Object.keys(PLATFORMS) as Platform[];
    const shared = overview.accounts.filter((a) => a.for !== null && a.for.length === 0);
    const unlinked = overview.accounts.filter((a) => a.for === null);

    const placeAccounts = (list: AccountInfo[], laneTop: number, laneH: number) => {
      const y0 = laneTop + (laneH - stack(list.length, ACC_H)) / 2;
      list.forEach((acc, j) => nodes.push({ id: `acc:${acc.key}`, type: "account", position: { x: ACC_X, y: y0 + j * (ACC_H + GAP) }, data: { acc, meter: meterFor(overview.meter, acc) }, draggable: false }));
    };

    for (const group of GROUPS) {
      // an opt-in group only has the accounts that name it: the every-group ones do not take it
      const everyGroup = OPT_IN.includes(group) ? [] : shared;
      const wfs = overview.workflows.filter((w) => w.group === group);
      const posts = overview.workflows.flatMap((w) => w.routes.map((route) => ({ w, route }))).filter((x) => x.route.group === group);
      const own = overview.accounts.filter((a) => a.for !== null && a.for.includes(group));
      const slots: Slot[] = [];
      for (const p of platforms) {
        const list = byPlatform(own, p);
        if (list.length) slots.push(...list.map((acc) => ({ acc })));
        else if (posts.some((x) => x.route.platforms.includes(p)) && !everyGroup.some((a) => a.platform === p)) slots.push({ ghost: p });
      }
      if (!wfs.length && !slots.length) continue;

      const h = LANE_PAD * 2 + Math.max(stack(wfs.length, WF_H), stack(slots.length, ACC_H), GROUP_H);
      const centerY = top + h / 2;
      const ok = slots.some((s) => "acc" in s) || everyGroup.length > 0;
      const pill = `grp:${group}`;
      nodes.push({ id: `band:${group}`, type: "band", position: { x: WF_X - BAND_X, y: top + BAND_Y }, style: { width: ACC_X + ACC_W + BAND_X * 2, height: h - BAND_Y * 2 }, zIndex: -1, data: { group, paused: wfs.length > 0 && wfs.every((w) => w.paused) }, ...inert });
      nodes.push({ id: pill, type: "upgroup", position: { x: GROUP_X, y: centerY - GROUP_H / 2 }, data: { group, ok }, ...inert });

      const wy = top + (h - stack(wfs.length, WF_H)) / 2;
      wfs.forEach((wf, i) => {
        nodes.push({ id: `wf:${wf.id}`, type: "workflow", position: { x: WF_X, y: wy + i * (WF_H + GAP) }, data: { wf }, draggable: false });
      });
      const takers = [...own, ...everyGroup];
      for (const { w, route } of posts) {
        const mine = takers.filter((a) => route.platforms.includes(a.platform));
        // through the pill, unless the pill also leads to accounts this workflow does not post to
        if (mine.length && mine.length < takers.length) {
          for (const acc of mine) edges.push({ id: `e:wf:${w.id}:acc:${acc.key}`, source: `wf:${w.id}`, target: `acc:${acc.key}`, ...curve, ...flow(group) });
        } else {
          edges.push({ id: `e:wf:${w.id}:${group}`, source: `wf:${w.id}`, target: pill, ...curve, ...(mine.length ? flow(group) : missing) });
        }
      }

      const sy = top + (h - stack(slots.length, ACC_H)) / 2;
      slots.forEach((slot, j) => {
        const y = sy + j * (ACC_H + GAP);
        if ("acc" in slot) {
          const id = `acc:${slot.acc.key}`;
          nodes.push({ id, type: "account", position: { x: ACC_X, y }, data: { acc: slot.acc, meter: meterFor(overview.meter, slot.acc), stream: group }, draggable: false });
          edges.push({ id: `e:${pill}:${id}`, source: pill, target: id, ...curve, ...flow(group) });
        } else {
          const id = `ghost:${slot.ghost}@${group}`;
          nodes.push({ id, type: "ghost", position: { x: ACC_X, y }, data: { platform: slot.ghost, lane: wfs[0]?.lane ?? group }, ...inert });
          edges.push({ id: `e:${pill}:${id}`, source: pill, target: id, ...curve, ...missing });
        }
      });

      top += h;
    }

    if (shared.length) {
      const list = [...byPlatform(shared, "youtube"), ...byPlatform(shared, "instagram")];
      const h = LANE_PAD * 2 + stack(list.length, ACC_H);
      nodes.push({ id: "band:shared", type: "band", position: { x: WF_X - BAND_X, y: top + BAND_Y }, style: { width: ACC_X + ACC_W + BAND_X * 2, height: h - BAND_Y * 2 }, zIndex: -1, data: {}, ...inert });
      nodes.push({ id: "lane:shared", type: "lane", position: { x: WF_X, y: top + h / 2 - 20 }, data: { word: "Every group", hint: "_FOR is empty or all: gets the videos of every workflow." }, ...inert });
      placeAccounts(list, top, h);
      for (const acc of list) for (const group of GROUPS) if (!OPT_IN.includes(group) && nodes.some((n) => n.id === `grp:${group}`)) edges.push({ id: `e:grp:${group}:acc:${acc.key}`, source: `grp:${group}`, target: `acc:${acc.key}`, ...curve, ...flow(group) });
      top += h;
    }

    if (unlinked.length) {
      const list = [...byPlatform(unlinked, "youtube"), ...byPlatform(unlinked, "instagram")];
      const h = LANE_PAD * 2 + stack(list.length, ACC_H);
      nodes.push({ id: "band:unlinked", type: "band", position: { x: WF_X - BAND_X, y: top + BAND_Y }, style: { width: ACC_X + ACC_W + BAND_X * 2, height: h - BAND_Y * 2 }, zIndex: -1, data: {}, ...inert });
      nodes.push({ id: "lane:unlinked", type: "lane", position: { x: WF_X, y: top + h / 2 - 20 }, data: { word: "Not linked yet", hint: "No recent run has posted here." }, ...inert });
      placeAccounts(list, top, h);
      top += h;
    }

    const extent: CoordinateExtent = [
      [WF_X - EXTENT_PAD, -EXTENT_PAD],
      [ACC_X + ACC_W + EXTENT_PAD, top + EXTENT_PAD],
    ];

    return { nodes, edges, extent };
  }, [overview]);

  const selectedAccount = sel?.kind === "account" ? overview.accounts.find((a) => a.key === sel.key) ?? null : null;
  const selectedWorkflow = sel?.kind === "workflow" ? overview.workflows.find((w) => w.id === sel.id) ?? null : null;

  return (
    <div ref={box} className="relative flex-1 min-h-[420px]">
      <AutoRefresh />
      <ReactFlow
        nodes={nodes}
        edges={edges}
        nodeTypes={nodeTypes}
        fitView
        fitViewOptions={FIT}
        minZoom={0.35}
        maxZoom={1.4}
        translateExtent={extent}
        nodesConnectable={false}
        elementsSelectable={false}
        edgesFocusable={false}
        panOnScroll
        proOptions={{ hideAttribution: false }}
        onNodeClick={(_, node) => {
          const [kind, rest] = node.id.split(":", 2);
          if (kind === "wf") setSel({ kind: "workflow", id: rest });
          else if (kind === "acc") setSel({ kind: "account", key: rest.split("@")[0] });
        }}
      >
        <Background variant={BackgroundVariant.Lines} gap={14} lineWidth={1} />
        <Refit container={box} />
      </ReactFlow>

      <AccountModal key={sel?.kind === "account" ? sel.key : "acc:none"} open={sel?.kind === "account"} account={selectedAccount} overview={overview} onClose={() => setSel(null)} />
      <WorkflowModal key={selectedWorkflow?.id ?? "wf:none"} open={!!selectedWorkflow} wf={selectedWorkflow} accounts={overview.accounts} onClose={() => setSel(null)} />
    </div>
  );
}
