"use client";

import { Background, BackgroundVariant, ReactFlow, ReactFlowProvider, useReactFlow, type Edge, type FitViewOptions } from "@xyflow/react";
import { useCallback, useEffect, useMemo, useRef, useState, useSyncExternalStore } from "react";
import { FiExternalLink, FiSidebar, FiX } from "react-icons/fi";
import type { WiringLive } from "@/lib/state";
import { GROUPS, OPT_IN, type Group } from "@/lib/model";
import { ago } from "@/lib/time";
import { CLUSTERS, EDGES, EDGE_WORDS, INPUTS, KIND_WORDS, OTHER_CLUSTER, OUTPUTS, WORKFLOW_NODES, familyMembers, presenceOf, type EdgeKind, type InputDef, type Presence, type WiringEdge } from "@/lib/wiring";
import { CH_H, CHIP_GAP, CHIP_H, CHIP_W, CL_HEAD, CL_PAD, CL_W, GROUP_H, GROUP_W, KIND_ICON, OUT_H, OUT_W, WF_H, WF_W, streamOfFlow, wiringNodeTypes, type WiringNode } from "./wiringNodes";
import { STREAM_ICON, streamColor } from "./stream";
import { useHash } from "./useHash";
import { Zoom } from "./Zoom";

/** `inputs` opens on the secrets and the workflows that read them (the Secrets page); the default shows the whole map. */
export type WiringLens = "all" | "inputs";

const GAP_X = 170;
// The upload group pills sit between the outputs and the channels, the same junction the Board draws: Upload posts a group, the group's accounts receive it.
const PILL_GAP = 110;
const COL = { input: 0, flow: CL_W + GAP_X, out: CL_W + GAP_X + WF_W + GAP_X, group: CL_W + GAP_X + WF_W + GAP_X + OUT_W + PILL_GAP, channel: CL_W + GAP_X + WF_W + GAP_X + OUT_W + PILL_GAP + GROUP_W + PILL_GAP };
const CL_GAP = 16;
const FIT: FitViewOptions = { padding: "3%", maxZoom: 1 };

/** Workflows in canvas order: roughly next to the inputs they read, Maintain and Upload in the middle where the loop closes. */
const FLOW_ORDER = ["wf:nlm", "wf:story", "wf:stickman", "wf:check", "wf:fact", "wf:mythology", "wf:maintain", "wf:upload", "wf:reupload", "wf:failure", "wf:extend", "wf:watch", "wf:deploy", "wf:dashboard"];
const OUT_ORDER = ["out:nlm", "out:videos", "out:stickman", "out:explainer", "out:mythology", "out:notes-nlm", "out:notes-story", "out:notes-mythology", "out:reuploads", "out:analytics", "out:issue", "out:ig-ledger", "out:secrets-feed", "out:site"];

const EDGE_STYLE: Record<EdgeKind, { stroke: string; type: Edge["type"]; sourceHandle?: string; targetHandle?: string }> = {
  reads: { stroke: "var(--color-edge)", type: "default", sourceHandle: "out", targetHandle: "in" },
  writes: { stroke: "var(--color-leaf)", type: "smoothstep", sourceHandle: "out", targetHandle: "in" },
  calls: { stroke: "var(--color-slate)", type: "smoothstep", sourceHandle: "out", targetHandle: "in" },
  starts: { stroke: "var(--color-slate)", type: "smoothstep", sourceHandle: "out", targetHandle: "in" },
  posts: { stroke: "var(--color-edge)", type: "default", sourceHandle: "out", targetHandle: "in" },
  feedback: { stroke: "var(--color-sindoor)", type: "default", sourceHandle: "back", targetHandle: "fb" },
  measures: { stroke: "var(--color-sky)", type: "default", sourceHandle: "back", targetHandle: "fb" },
};

// A generator is a stream of videos. The lines of its own circuit are drawn in the stream's hue: what it reads, what it
// writes, its call to Upload, what it reads back (dashed, since that line joins the same two tiles as the write), and
// the group its videos are posted through. Lines between the machinery keep the colours of the legend.
const GENERATORS = new Set(WORKFLOW_NODES.filter((w) => w.kind === "generate").map((w) => w.id));
function streamOf(e: WiringEdge): Group | null {
  if (e.kind === "posts") return (e.to.startsWith("grp:") ? e.to : e.from).slice(4) as Group;
  if (GENERATORS.has(e.from) && (e.kind === "writes" || (e.kind === "calls" && e.to === "wf:upload"))) return e.from.slice(3) as Group;
  if (GENERATORS.has(e.to) && (e.kind === "reads" || e.kind === "feedback")) return e.to.slice(3) as Group;
  return null;
}

const BACK_WORDS: Record<EdgeKind, string> = { reads: "reads", writes: "written by", calls: "called by", starts: "started by", posts: "receives from", feedback: "reads back", measures: "measured by" };

type Focus = { kind: "node"; id: string } | { kind: "loop" } | null;

// The details panel is optional: hiding it leaves the picked wiring lit, and the choice is kept for the next pick and the next visit.
const DETAILS_KEY = "wiring-details";
const DETAILS_EVENT = "wiringdetails";
let detailsNow: boolean | null = null;
const subscribeDetails = (cb: () => void) => {
  window.addEventListener(DETAILS_EVENT, cb);
  return () => window.removeEventListener(DETAILS_EVENT, cb);
};
const readDetails = () => {
  if (detailsNow !== null) return detailsNow;
  try {
    return localStorage.getItem(DETAILS_KEY) !== "off";
  } catch {
    return true;
  }
};
function setDetails(on: boolean) {
  detailsNow = on;
  try {
    localStorage.setItem(DETAILS_KEY, on ? "on" : "off");
  } catch {
    // Private mode or storage disabled: the choice still holds for this page.
  }
  window.dispatchEvent(new Event(DETAILS_EVENT));
}

const clusterId = (name: string) => `cluster:${name}`;

type Meta = { type: "secret" | "variable"; updatedAt: string; value?: string };

// Fits the view (to `ids` when a lens names them) once the tiles are measured and again whenever the box changes size. fitView is asked for directly:
// React Flow holds the request until every node is measured. useNodesInitialized cannot be the gate here, because
// it only turns true when the node list changes after measuring, and these pages never change it.
function Refit({ container, ids }: { container: React.RefObject<HTMLDivElement | null>; ids: string[] | null }) {
  const { fitView } = useReactFlow();
  useEffect(() => {
    const opts: FitViewOptions = ids ? { ...FIT, nodes: ids.map((id) => ({ id })) } : FIT;
    fitView(opts);
    const el = container.current;
    if (!el) return;
    const ro = new ResizeObserver(() => fitView(opts));
    ro.observe(el);
    return () => ro.disconnect();
  }, [fitView, container, ids]);
  return null;
}

export function Wiring(props: { live: WiringLive; lens?: WiringLens }) {
  return (
    <ReactFlowProvider>
      <WiringInner {...props} />
    </ReactFlowProvider>
  );
}

function WiringInner({ live, lens = "all" }: { live: WiringLive; lens?: WiringLens }) {
  // `undefined` until the first click: before that a node id in the URL hash is what is open, so a link can point at one secret or workflow.
  const [picked, setPicked] = useState<Focus | undefined>(undefined);
  const hash = useHash();
  const details = useSyncExternalStore(subscribeDetails, readDetails, () => true);
  const box = useRef<HTMLDivElement>(null);

  // Static layout plus the live overlay. Inputs sit as chips inside one card per cluster; the card carries the edges,
  // the chips carry the live state. `fine` keeps the per-input edges for the side panel and for highlighting.
  const { baseNodes, fine, drawn, names, memberOf, meta, secretNames, variableNames, lensIds, missing } = useMemo(() => {
    const secretNames = new Set(live.secrets.map((s) => s.name));
    const variableNames = new Set(live.variables.map((v) => v.name));
    const meta = new Map<string, Meta>();
    for (const s of live.secrets) meta.set(s.name, { type: "secret", updatedAt: s.updatedAt });
    for (const v of live.variables) meta.set(v.name, { type: "variable", updatedAt: v.updatedAt, value: v.value });
    const anyLlm = INPUTS.some((i) => i.oneOf === "llm" && secretNames.has(i.name));
    const nodes: WiringNode[] = [];
    const names = new Map<string, string>();
    const memberOf = new Map<string, string>();
    const drawn: WiringEdge[] = [];
    const known = new Set<string>();

    let y = 0;
    // One card per cluster, chips in up to three columns; wide names take two. Returns the card height.
    const place = (cluster: string, items: { def: InputDef; presence: Presence }[], summary: (set: number, missing: number) => string) => {
      const cid = clusterId(cluster);
      const chips: WiringNode[] = [];
      let row = 0;
      let col = 0;
      let set = 0;
      let missing = 0;
      for (const { def, presence } of items) {
        const span = def.name.length > 21 ? 2 : 1;
        if (col + span > 3) {
          row++;
          col = 0;
        }
        if (presence.state === "set") set++;
        if (presence.state === "missing") missing++;
        chips.push({
          id: def.id,
          type: "secret",
          parentId: cid,
          extent: "parent",
          position: { x: CL_PAD + col * (CHIP_W + CHIP_GAP), y: CL_HEAD + row * (CHIP_H + CHIP_GAP) },
          style: { width: span * CHIP_W + (span - 1) * CHIP_GAP, height: CHIP_H },
          data: { def, presence },
          draggable: false,
        });
        names.set(def.id, def.name);
        memberOf.set(def.id, cid);
        col += span;
        if (col >= 3) {
          row++;
          col = 0;
        }
      }
      const rows = col === 0 ? row : row + 1;
      const height = CL_HEAD + rows * (CHIP_H + CHIP_GAP) - CHIP_GAP + CL_PAD;
      nodes.push({ id: cid, type: "cluster", position: { x: COL.input, y }, style: { width: CL_W, height }, data: { word: cluster, summary: summary(set, missing), tone: missing ? "bad" : set > 0 && set === items.length ? "ok" : undefined }, draggable: false });
      names.set(cid, cluster);
      nodes.push(...chips);

      const targets = new Map<string, number>();
      for (const e of EDGES) if (memberOf.get(e.from) === cid) targets.set(e.to, (targets.get(e.to) ?? 0) + 1);
      for (const [to, n] of targets) drawn.push({ from: cid, to, kind: "reads", note: n === items.length ? "all of them" : `${n} of ${items.length}` });

      y += height + CL_GAP;
    };

    for (const cluster of CLUSTERS) {
      const defs = INPUTS.filter((i) => i.cluster === cluster);
      if (!defs.length) continue;
      const items = defs.map((def) => {
        for (const n of familyMembers(def, def.type === "variable" ? variableNames : secretNames)) known.add(n);
        return { def, presence: presenceOf(def, secretNames, variableNames, anyLlm) };
      });
      const env = defs.every((i) => i.env);
      place(cluster, items, (set, missing) => (env ? "set on Vercel" : missing ? `${missing} missing` : set === defs.length ? "all set" : `${set} of ${defs.length} set`));
    }

    // Secrets and variables GitHub has that no workflow reads: shown, so nothing on GitHub is invisible here.
    for (const acc of live.accounts) for (const f of acc.fields) known.add(f.secretName);
    const unused = [...live.secrets.map((s) => s.name), ...live.variables.map((v) => v.name)].filter((n) => !known.has(n)).sort();
    if (unused.length) {
      const items = unused.map((name) => ({
        def: { id: `other:${name}`, name, type: meta.get(name)!.type, cluster: OTHER_CLUSTER, what: "On GitHub, but no workflow reads it", optional: true } satisfies InputDef,
        presence: { state: "unknown", short: "unused", label: "set, no workflow reads it" } satisfies Presence,
      }));
      place(OTHER_CLUSTER, items, () => `${unused.length} unused`);
    }
    const height = y - CL_GAP;

    const spread = (n: number, h: number) => {
      const step = n > 1 ? (height - h) / (n - 1) : 0;
      return (i: number) => (n > 1 ? Math.round(i * step) : Math.round((height - h) / 2));
    };

    const flows = FLOW_ORDER.map((id) => WORKFLOW_NODES.find((w) => w.id === id)!);
    const fy = spread(flows.length, WF_H);
    flows.forEach((def, i) => {
      nodes.push({ id: def.id, type: "flow", position: { x: COL.flow, y: fy(i) }, data: { def }, draggable: false });
      names.set(def.id, def.name);
    });

    const outs = OUT_ORDER.map((id) => OUTPUTS.find((o) => o.id === id)!);
    const oy = spread(outs.length, OUT_H);
    outs.forEach((def, i) => {
      nodes.push({ id: def.id, type: "out", position: { x: COL.out, y: oy(i) }, data: { def }, draggable: false });
      names.set(def.id, def.name);
    });

    const fine: WiringEdge[] = [...EDGES];
    for (const e of EDGES) if (!memberOf.has(e.from)) drawn.push(e);

    // Channels in group order, like the Board's lanes: every-group accounts after them, unrecorded ones last, YouTube before Instagram inside a block.
    const block = (f: Group[] | null) => (f === null ? GROUPS.length + 1 : f.length ? Math.min(...f.map((g) => GROUPS.indexOf(g))) : GROUPS.length);
    const accounts = [...live.accounts].sort((a, b) => block(a.for) - block(b.for) || (a.platform === b.platform ? a.key.localeCompare(b.key, undefined, { numeric: true }) : a.platform === "youtube" ? -1 : 1));
    const missing = new Set<string>();
    if (accounts.length) {
      const cy = spread(accounts.length, CH_H);
      const centre = new Map<string, number>();
      accounts.forEach((acc, i) => {
        const id = `ch:${acc.key}`;
        centre.set(id, cy(i) + CH_H / 2);
        const groups = acc.for === null ? "not linked yet" : acc.for.length === 0 ? "every group" : acc.for.join(", ");
        nodes.push({ id, type: "channel", position: { x: COL.channel, y: cy(i) }, data: { key: acc.key, name: acc.name, platform: acc.platform, configured: acc.configured, groups, stream: acc.for?.length === 1 ? acc.for[0] : null, fields: acc.fields }, draggable: false });
        names.set(id, acc.name);
        if (acc.platform === "youtube") {
          const m: WiringEdge = { from: id, to: "wf:maintain", kind: "measures", note: "views, watch time, retention per video" };
          fine.push(m);
          drawn.push(m);
          const again: WiringEdge = { from: id, to: "wf:reupload", kind: "measures", note: "public views of its Shorts of the last 3 days; one under 100 is deleted and uploaded again" };
          fine.push(again);
          drawn.push(again);
        }
      });

      // One pill per upload group, level with the accounts that take it. Upload posts to the pill, the pill fans out to its accounts,
      // so every account is drawn once; a group nobody takes keeps its pill, drawn red. An opt-in group (mythology, fact) only has
      // the accounts that name it, never the every-group ones.
      const shared = accounts.filter((a) => a.for !== null && a.for.length === 0);
      const py = spread(GROUPS.length, GROUP_H);
      let floor = -Infinity;
      GROUPS.forEach((group, i) => {
        const own = accounts.filter((a) => a.for !== null && a.for.includes(group));
        const everyGroup = OPT_IN.includes(group) ? [] : shared;
        const takers = own.length ? own : everyGroup;
        const mid = takers.length ? takers.reduce((s, a) => s + centre.get(`ch:${a.key}`)!, 0) / takers.length : py(i) + GROUP_H / 2;
        const y = Math.max(Math.round(mid - GROUP_H / 2), floor);
        floor = y + GROUP_H + 12;
        const id = `grp:${group}`;
        if (!takers.length) missing.add(id);
        nodes.push({ id, type: "upgroup", position: { x: COL.group, y }, data: { group, ok: takers.length > 0 }, draggable: false });
        names.set(id, `group ${group}`);
        const post: WiringEdge = { from: "wf:upload", to: id, kind: "posts", note: `the ${group} videos` };
        fine.push(post);
        drawn.push(post);
        for (const acc of [...own, ...everyGroup]) {
          const e: WiringEdge = { from: id, to: `ch:${acc.key}`, kind: "posts", note: acc.for!.length ? undefined : "_FOR unset or all, so every group" };
          fine.push(e);
          drawn.push(e);
        }
      });
    } else {
      nodes.push({ id: "label:channels", type: "label", position: { x: COL.channel, y: Math.round(height / 2) - 20 }, data: { word: "No upload account yet", hint: "Add YT_USER1_* or IG_USER1_* secrets" }, draggable: false, selectable: false, focusable: false });
    }

    const lensIds = lens === "inputs" ? nodes.filter((n) => n.type === "cluster" || n.type === "flow").map((n) => n.id) : null;
    return { baseNodes: nodes, fine, drawn, names, memberOf, meta, secretNames, variableNames, lensIds, missing };
  }, [live, lens]);

  const fromHash = useMemo<Focus>(() => (hash && baseNodes.some((n) => n.id === hash && n.type !== "label") ? { kind: "node", id: hash } : null), [hash, baseNodes]);
  const focus: Focus = picked !== undefined ? picked : fromHash;
  const setFocus = useCallback((next: Focus | ((f: Focus) => Focus)) => setPicked((p) => (typeof next === "function" ? next(p === undefined ? fromHash : p) : next)), [fromHash]);

  // What the current focus lights up: the selected node with its neighbours, or the whole feedback loop.
  const lit = useMemo(() => {
    if (!focus) return null;
    const nodes = new Set<string>();
    if (focus.kind === "node") {
      const id = focus.id;
      nodes.add(id);
      const members = id.startsWith("cluster:") ? [...memberOf].filter(([, c]) => c === id).map(([m]) => m) : [id];
      for (const m of members) {
        nodes.add(m);
        for (const e of fine) {
          if (e.from === m) nodes.add(e.to);
          if (e.to === m) nodes.add(e.from);
        }
      }
      for (const n of [...nodes]) {
        const c = memberOf.get(n);
        if (c) nodes.add(c);
      }
      // A pill passes the light through: from a channel back to the Upload workflow; from anything else on to the group's channels.
      const fromChannel = id.startsWith("ch:");
      for (const n of [...nodes]) {
        if (!n.startsWith("grp:")) continue;
        for (const e of fine) {
          if (e.to === n) nodes.add(e.from);
          else if (e.from === n && !fromChannel) nodes.add(e.to);
        }
      }
    } else {
      const gens = new Set(["wf:nlm", "wf:story", "wf:fact", "wf:mythology"]);
      for (const e of fine) {
        const inLoop =
          (e.from === "wf:maintain" && e.to.startsWith("out:notes")) ||
          (e.from.startsWith("out:notes") && (gens.has(e.to) || e.to === "wf:maintain")) ||
          (gens.has(e.from) && e.to === "wf:upload") ||
          (e.kind === "posts" && (e.from === "wf:upload" || e.from.startsWith("grp:"))) ||
          (e.kind === "measures" && e.to === "wf:maintain") ||
          (e.from.startsWith("META_AI_") && e.to === "wf:maintain");
        if (inLoop) {
          nodes.add(e.from);
          nodes.add(e.to);
        }
      }
      for (const n of [...nodes]) {
        const c = memberOf.get(n);
        if (c) nodes.add(c);
      }
    }
    const anchor = focus.kind === "node" ? (memberOf.get(focus.id) ?? focus.id) : null;
    const edges = new Set<number>();
    drawn.forEach((e, i) => {
      if (!nodes.has(e.from) || !nodes.has(e.to)) return;
      // Pill edges light whenever both ends do, so the path Upload -> group -> channel shows whole from either end.
      const viaPill = e.from.startsWith("grp:") || e.to.startsWith("grp:");
      if (anchor && !viaPill && e.from !== anchor && e.to !== anchor) return;
      if (!anchor && !(e.kind === "feedback" || e.kind === "measures" || e.kind === "posts" || e.kind === "calls" || (e.kind === "writes" && e.from === "wf:maintain" && e.to.startsWith("out:notes")) || (e.kind === "reads" && e.to === "wf:maintain"))) return;
      edges.add(i);
    });
    return { nodes, edges };
  }, [focus, fine, drawn, memberOf]);

  const nodes = useMemo<WiringNode[]>(
    () =>
      baseNodes.map((n) => {
        if (n.type === "label") return n;
        const dim = lit ? (lit.nodes.has(n.id) ? "is-lit" : "is-dim") : "";
        const picked = focus?.kind === "node" && focus.id === n.id;
        return { ...n, className: [dim, picked ? "is-picked" : ""].filter(Boolean).join(" ") || undefined };
      }),
    [baseNodes, lit, focus],
  );

  const edges = useMemo<Edge[]>(
    () =>
      drawn.map((e, i) => {
        const s = EDGE_STYLE[e.kind];
        const stream = streamOf(e);
        const on = lit ? lit.edges.has(i) : false;
        const off = lit ? !on : false;
        return {
          id: `e${i}`,
          source: e.from,
          target: e.to,
          sourceHandle: s.sourceHandle,
          targetHandle: s.targetHandle,
          type: s.type,
          pathOptions: s.type === "smoothstep" ? { borderRadius: 12 } : undefined,
          zIndex: on ? 10 : 0,
          style: { stroke: missing.has(e.to) ? "var(--color-sindoor)" : stream ? streamColor(stream) : s.stroke, strokeWidth: on ? 2 : stream ? 1.5 : 1.25, strokeDasharray: stream && e.kind === "feedback" ? "5 4" : undefined, opacity: off ? 0.06 : on ? 1 : e.kind === "reads" ? (stream ? 0.6 : 0.45) : stream ? 0.9 : 0.7 },
        } as Edge;
      }),
    [drawn, lit, missing],
  );

  const pick = useCallback((id: string) => setFocus((f) => (f?.kind === "node" && f.id === id ? null : { kind: "node", id })), [setFocus]);

  // Escape puts the map back as it was: nothing picked, nothing lit. Hiding only the panel is the panel's own button.
  const active = focus !== null;
  useEffect(() => {
    if (!active) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setFocus(null);
    };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [active, setFocus]);

  const selected = focus?.kind === "node" ? focus.id : null;
  const selNode = selected ? baseNodes.find((n) => n.id === selected) : null;

  const detail = useMemo(() => {
    if (!selected) return null;
    const groups = new Map<string, { id: string; name: string; note?: string }[]>();
    const add = (word: string, id: string, note?: string) => {
      const list = groups.get(word) ?? [];
      if (!list.some((x) => x.id === id)) list.push({ id, name: names.get(id) ?? id, note });
      groups.set(word, list);
    };
    if (selected.startsWith("cluster:")) {
      for (const [m, c] of memberOf) if (c === selected) add("contains", m);
      for (const e of drawn) if (e.from === selected) add(EDGE_WORDS[e.kind], e.to, e.note);
      return groups;
    }
    for (const e of fine) {
      if (e.from === selected) add(EDGE_WORDS[e.kind], e.to, e.note);
      else if (e.to === selected) add(BACK_WORDS[e.kind], e.from, e.note);
    }
    return groups;
  }, [selected, fine, drawn, names, memberOf]);

  // What GitHub actually holds for the picked chip or account: each concrete secret or variable with its last change.
  const stored = useMemo<{ name: string; present: boolean; updatedAt?: string; value?: string }[] | null>(() => {
    if (!selNode) return null;
    if (selNode.type === "channel") return selNode.data.fields.map((f) => ({ name: f.secretName, present: f.present, updatedAt: f.updatedAt }));
    if (selNode.type !== "secret" || selNode.data.def.env) return null;
    const def = selNode.data.def;
    const members = def.id.startsWith("other:") ? [def.name] : familyMembers(def, def.type === "variable" ? variableNames : secretNames);
    if (!members.length) return def.name.includes("USERn") ? [] : [{ name: def.name, present: false }];
    return members.sort((a, b) => a.localeCompare(b, undefined, { numeric: true })).map((name) => ({ name, present: true, ...meta.get(name) }));
  }, [selNode, meta, secretNames, variableNames]);

  const selStream = selNode?.type === "flow" ? streamOfFlow(selNode.data.def) : null;
  const KindIcon = selNode?.type === "flow" ? (selStream ? STREAM_ICON[selStream] : KIND_ICON[selNode.data.def.kind]) : null;
  const settings = `https://github.com/${live.repo}/settings/secrets/actions`;
  const variablesUrl = `https://github.com/${live.repo}/settings/variables/actions`;

  return (
    <div className="flex-1 min-h-0 flex flex-col">
      <div className="wire-bar" role="group" aria-label="Legend">
        <button type="button" className={`btn ${focus?.kind === "loop" ? "btn-primary" : ""}`} aria-pressed={focus?.kind === "loop"} onClick={() => setFocus((f) => (f?.kind === "loop" ? null : { kind: "loop" }))}>
          Show the feedback loop
        </button>
        <ul className="wire-keys">
          <li>
            <i style={{ borderColor: "var(--color-edge)" }} /> read by
          </li>
          <li>
            <i style={{ borderColor: "var(--color-leaf)" }} /> writes
          </li>
          <li>
            <i style={{ borderColor: "var(--color-slate)" }} /> calls or starts
          </li>
          <li>
            <i style={{ borderColor: "var(--color-sindoor)" }} /> read back
          </li>
          <li>
            <i style={{ borderColor: "var(--color-sky)" }} /> measured
          </li>
        </ul>
        <ul className="wire-keys" aria-label="Streams of videos">
          {GROUPS.map((g) => (
            <li key={g} className={`stream-${g}`}>
              <span className="stream-mark" aria-hidden /> {g}
            </li>
          ))}
        </ul>
      </div>
      <div ref={box} className="wire-canvas relative flex-1 min-h-[420px]">
        <ReactFlow
          nodes={nodes}
          edges={edges}
          nodeTypes={wiringNodeTypes}
          fitView
          fitViewOptions={FIT}
          minZoom={0.2}
          maxZoom={1.6}
          nodesConnectable={false}
          nodesDraggable={false}
          edgesFocusable={false}
          elementsSelectable={false}
          nodesFocusable
          panOnScroll
          onNodeClick={(_, node) => pick(node.id)}
          onPaneClick={() => setFocus(null)}
          onKeyDown={(e) => {
            if (e.key !== "Enter" && e.key !== " ") return;
            const el = (e.target as HTMLElement).closest<HTMLElement>("[data-id]");
            if (!el) return;
            e.preventDefault();
            pick(el.dataset.id!);
          }}
        >
          <Background variant={BackgroundVariant.Lines} gap={14} lineWidth={1} />
          <Refit container={box} ids={lensIds} />
          <Zoom fit={FIT} />
        </ReactFlow>

        {selNode && detail && !details && (
          <button type="button" className="btn wire-panel-open" onClick={() => setDetails(true)}>
            <FiSidebar aria-hidden /> Show details
          </button>
        )}
        {selNode && detail && details && (
        <aside className="wire-panel" aria-label="Connections">
          <div className="wire-panel-head">
            <div className="min-w-0">
              <h2 className="text-[16px] leading-6 break-words">{names.get(selNode.id)}</h2>
              <p className="text-[12px] text-slate">
                {selNode.type === "cluster" && selNode.data.summary}
                {selNode.type === "secret" && `${selNode.data.def.env ? "Vercel environment variable" : selNode.data.def.type === "variable" ? "repository variable" : "repository secret"}, ${selNode.data.presence.label}`}
                {selNode.type === "flow" && KindIcon && (
                  <span className={`wire-kind-word kind-${selNode.data.def.kind}${selStream ? ` stream-${selStream}` : ""}`}>
                    <KindIcon aria-hidden />
                    {KIND_WORDS[selNode.data.def.kind]}
                  </span>
                )}
                {selNode.type === "out" && selNode.data.def.place}
                {selNode.type === "channel" && `${selNode.data.platform === "youtube" ? "YouTube channel" : "Instagram account"}, ${selNode.data.configured ? "ready" : "secrets missing"}`}
                {selNode.type === "upgroup" && `upload group, ${selNode.data.ok ? "taken by the accounts on the right" : "no account takes it yet"}`}
              </p>
            </div>
            <button type="button" className="btn btn-quiet btn-icon" aria-label="Hide details" title="Hide details, keep the wiring lit" onClick={() => setDetails(false)}>
              <FiX aria-hidden />
            </button>
          </div>
          <p className="text-[13px] text-ink-soft">
            {selNode.type === "secret" && selNode.data.def.what}
            {selNode.type === "flow" && `${selNode.data.def.what}. ${selNode.data.def.when}.`}
            {selNode.type === "out" && selNode.data.def.what}
            {selNode.type === "channel" && `Gets ${selNode.data.groups === "every group" ? "videos of every group" : selNode.data.groups === "not linked yet" ? "nothing recorded yet" : `the ${selNode.data.groups} videos`}.`}
            {selNode.type === "upgroup" &&
              (OPT_IN.includes(selNode.data.group)
                ? `Every generator uploads with a group name; ${selNode.data.group} is opt-in: an account takes these videos only when its _FOR secret lists ${selNode.data.group}. ${selNode.data.group === "fact" ? "The Meta AI fact video posts to Instagram through it and nowhere else; with no account it is paused." : "The Meta AI mythology video posts to YouTube through it, and to Instagram through group story."}`
                : `Every generator uploads with a group name; an account takes the ${selNode.data.group} videos when its _FOR secret lists ${selNode.data.group}, or is unset or all.`)}
          </p>
          <div className="flex flex-wrap gap-2 mt-3 text-[13px]">
            {(selNode.type === "cluster" || (selNode.type === "secret" && !selNode.data.def.env)) && (
              <a className="btn" href={selNode.type === "secret" && selNode.data.def.type === "variable" ? variablesUrl : settings} target="_blank" rel="noreferrer">
                GitHub settings <FiExternalLink aria-hidden />
              </a>
            )}
            {selNode.type === "secret" && selNode.data.def.link && (
              <a className="btn btn-quiet" href={selNode.data.def.link} target="_blank" rel="noreferrer">
                Where to get it <FiExternalLink aria-hidden />
              </a>
            )}
            {selNode.type === "flow" && selNode.data.def.kind === "action" && (
              <a className="btn" href={`https://github.com/${live.repo}/blob/main/${selNode.data.def.file}`} target="_blank" rel="noreferrer">
                Action file <FiExternalLink aria-hidden />
              </a>
            )}
            {selNode.type === "flow" && selNode.data.def.kind !== "service" && selNode.data.def.kind !== "action" && (
              <>
                <a className="btn" href={`https://github.com/${live.repo}/actions/workflows/${selNode.data.def.file}`} target="_blank" rel="noreferrer">
                  Runs <FiExternalLink aria-hidden />
                </a>
                <a className="btn btn-quiet" href={`https://github.com/${live.repo}/blob/main/.github/workflows/${selNode.data.def.file}`} target="_blank" rel="noreferrer">
                  Workflow file <FiExternalLink aria-hidden />
                </a>
              </>
            )}
            {selNode.type === "out" && selNode.data.def.place === "videos branch" && (
              <a className="btn" href={`https://github.com/${live.repo}/tree/videos`} target="_blank" rel="noreferrer">
                videos branch <FiExternalLink aria-hidden />
              </a>
            )}
            {selNode.type === "channel" && (
              <a className="btn" href={settings} target="_blank" rel="noreferrer">
                GitHub settings <FiExternalLink aria-hidden />
              </a>
            )}
          </div>
          {stored && (
            <section className="mt-4">
              <h3 className="text-[12px] text-slate mb-1">on GitHub</h3>
              {stored.length === 0 ? (
                <p className="text-[13px] text-ink-soft">No account has it.</p>
              ) : (
                <ul className="divide-y divide-line-soft">
                  {stored.map((row) => (
                    <li key={row.name} className="wire-row">
                      <span className="flex items-center gap-2 min-w-0">
                        <span className={`dot ${row.present ? "dot-ok" : "dot-bad"}`} aria-hidden />
                        <span className="font-mono text-[12px] truncate">{row.name}</span>
                      </span>
                      <span className="text-[12px] text-slate shrink-0">{row.present ? (row.updatedAt ? `updated ${ago(row.updatedAt)}` : "set") : "not set"}</span>
                      {row.value !== undefined && (
                        <code className="wire-value" title={row.value.length > 80 ? row.value : undefined}>
                          {row.value.length > 80 ? `${row.value.slice(0, 77)}…` : row.value}
                        </code>
                      )}
                    </li>
                  ))}
                </ul>
              )}
            </section>
          )}
          {[...detail.entries()].map(([word, list]) => (
            <section key={word} className="mt-4">
              <h3 className="text-[12px] text-slate mb-1">{word}</h3>
              <ul className="divide-y divide-line-soft">
                {list.map((it) => (
                  <li key={it.id + word}>
                    <button type="button" className="wire-link" onClick={() => setFocus({ kind: "node", id: it.id })}>
                      <span>{it.name}</span>
                      {it.note && <span className="text-[12px] text-slate">{it.note}</span>}
                    </button>
                  </li>
                ))}
              </ul>
            </section>
          ))}
        </aside>
      )}
      </div>
    </div>
  );
}
