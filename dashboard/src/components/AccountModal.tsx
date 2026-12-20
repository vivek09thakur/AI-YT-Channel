"use client";

import { compact, fmtDays, meterFor, nextTier, pct, type MeterChannel, type MeterTier } from "@/lib/meter";
import { ACCOUNT_FIELDS, LEGACY, receives, type FieldDef } from "@/lib/model";
import type { AccountInfo, Overview } from "@/lib/state";
import { ago } from "@/lib/time";
import { Modal } from "./Modal";

export function AccountModal({ open, account, overview, onClose }: { open: boolean; account: AccountInfo | null; overview: Overview; onClose: () => void }) {
  if (!account) return null;
  const { platform, legacy, key } = account;
  const fields: FieldDef[] = legacy ? LEGACY[platform].fields : ACCOUNT_FIELDS[platform];
  const present = new Map(account.fields.map((f) => [f.suffix, f]));
  const secretName = (suffix: string) => present.get(suffix)?.secretName ?? (legacy ? suffix : `${key}_${suffix}`);
  const groups = account.for === null ? null : overview.workflows.filter((w) => receives(w.routes, account));
  const meter = meterFor(overview.meter, account);

  return (
    <Modal
      open={open}
      onClose={onClose}
      title={account.name}
      footer={
        <>
          <a className="btn" href={`https://github.com/${overview.repo}/settings/secrets/actions`} target="_blank" rel="noreferrer">
            Open on GitHub
          </a>
          <button className="btn btn-quiet" onClick={onClose}>
            Close
          </button>
        </>
      }
    >
      <div className="flex flex-col gap-5 text-[14px]">
        <p className="text-[13px] text-ink-soft">
          {legacy ? (
            <>Old single-account secrets. The pipeline calls this account <strong>default</strong>.</>
          ) : (
            <>
              Secrets <strong>{key}_*</strong>. The pipeline calls it <strong>{account.matrixName}</strong>.
            </>
          )}
          {account.owner && <> Run by {account.owner}.</>}
          {platform === "youtube" && !legacy && (
            <>
              {" "}
              {overview.sharedYt ? "Shared OAuth client is set." : <span className="text-sindoor">Shared YT_CLIENT_ID / YT_CLIENT_SECRET are missing.</span>}
            </>
          )}
        </p>

        <section>
          <h3 className="text-[15px] mb-2">Posts videos from</h3>
          {groups === null ? (
            <p className="text-ink-soft">Not recorded yet. No recent run has posted here, and the {secretName("FOR")} value cannot be read back from GitHub.</p>
          ) : groups.length === 0 ? (
            <p className="text-ink-soft">No workflow posts here at the moment.</p>
          ) : (
            <ul className="flex flex-wrap gap-1.5">
              {groups.map((w) => (
                <li key={w.id} className="chip">
                  {w.title}
                </li>
              ))}
            </ul>
          )}
          {account.forSource === "observed" && <p className="text-[13px] text-ink-soft mt-2">Taken from the upload jobs of recent runs.</p>}
          {platform === "youtube" && !legacy && <p className="text-[13px] text-ink-soft mt-2">Upload privacy: {account.privacy || "workflow default (public)"}.</p>}
        </section>

        {meter && <MeterSection meter={meter} generated={overview.meter?.generated} />}

        <section>
          <h3 className="text-[15px] mb-2">Secrets</h3>
          <ul className="divide-y divide-line-soft">
            {fields
              .filter((f) => f.kind === "secret")
              .map((f) => {
                const state = present.get(f.suffix);
                const isSet = !!state?.present;
                const sharedOk = f.sharedFallback && overview.sharedYt;
                return (
                  <li key={f.suffix} className="flex items-center gap-3 py-2">
                    <span className="flex-1 min-w-0">
                      <span className="block truncate">{f.label}</span>
                      <span className="block font-mono text-[11.5px] text-slate truncate">{secretName(f.suffix)}</span>
                    </span>
                    {isSet ? (
                      <span className="state state-ok">Set, {ago(state?.updatedAt)}</span>
                    ) : sharedOk ? (
                      <span className="state">Uses shared {f.sharedFallback}</span>
                    ) : f.required ? (
                      <span className="state state-bad">Not set</span>
                    ) : (
                      <span className="state">Not set</span>
                    )}
                  </li>
                );
              })}
          </ul>
        </section>
      </div>
    </Modal>
  );
}

/** Where the channel stands against every YouTube Partner Program tier (notes/meter.json, written by the Maintain workflow). */
function MeterSection({ meter, generated }: { meter: MeterChannel; generated?: string }) {
  const n = meter.numbers;
  const tier = nextTier(meter);
  const subsNote =
    meter.pace.subs === null
      ? null
      : `${meter.pace.subs >= 0 ? "+" : ""}${meter.pace.subs.toFixed(1)}/day` + (tier.eta_days.subs === null ? ", never at this pace" : tier.eta_days.subs === 0 ? "" : `, ${fmtDays(tier.eta_days.subs)}`);
  const gates: { gate: string; now: string; need: string; note: string | null; done: boolean }[] = [
    {
      gate: "Subscribers",
      now: n.subscribers.toLocaleString("en-IN"),
      need: tier.subs.toLocaleString("en-IN"),
      note: subsNote,
      done: tier.progress.subs >= 1,
    },
    {
      gate: "Public uploads, last 90 days",
      now: String(n.uploads_90d),
      need: "3",
      note: null,
      done: tier.progress.uploads >= 1,
    },
    {
      gate: "Shorts views, last 90 days",
      now: compact(n.shorts_views_90d),
      need: compact(tier.shorts_views),
      note: `${compact(Math.round(meter.pace.shorts_views))}/day now, ${compact(tier.needed_per_day.shorts_views)}/day needed` + (tier.eta_days.shorts_views ? `, ${fmtDays(tier.eta_days.shorts_views)}` : ""),
      done: tier.progress.shorts_views >= 1,
    },
    {
      gate: "Watch hours, last 365 days",
      now: n.watch_hours_365d === null ? "-" : compact(Math.round(n.watch_hours_365d)),
      need: tier.watch_hours.toLocaleString("en-IN"),
      note: n.watch_hours_365d === null ? "unknown without the Analytics API" : `long-form only, ${tier.needed_per_day.watch_hours} h/day needed`,
      done: tier.progress.watch_hours >= 1,
    },
  ];
  return (
    <section>
      <h3 className="text-[15px] mb-2">Monetization</h3>
      <p className="text-[13px] text-ink-soft">{meter.headline}</p>
      <ul className="flex flex-col gap-2 mt-3">
        {meter.tiers.map((t: MeterTier) => (
          <li key={t.id} className="text-[13px]">
            <div className="flex items-baseline justify-between gap-3">
              <span className="truncate">
                {t.name}
                <span className="text-slate"> · {compact(t.subs)} subs + {compact(t.shorts_views)} Shorts views or {compact(t.watch_hours)} h</span>
              </span>
              <span className={`tabular-nums shrink-0 ${t.met ? "text-leaf" : ""}`}>{t.met ? "Met" : pct(t.overall)}</span>
            </div>
            <div className={`meter-bar mt-1${t.met ? " meter-bar-met" : t.from ? " meter-bar-later" : ""}`} role="progressbar" aria-valuenow={Math.round(t.overall * 100)} aria-valuemin={0} aria-valuemax={100} aria-label={`${t.name}: ${pct(t.overall)}`}>
              <span style={{ width: `${Math.max(1, Math.round(t.overall * 100))}%` }} />
            </div>
          </li>
        ))}
      </ul>
      <p className="text-[13px] text-ink-soft mt-3 mb-1">Gates of the next tier, {tier.name.toLowerCase()}:</p>
      <ul className="divide-y divide-line-soft">
        {gates.map((g) => (
          <li key={g.gate} className="flex items-baseline gap-3 py-1.5 text-[13px]">
            <span className="flex-1 min-w-0">
              <span className="block truncate">{g.gate}</span>
              {g.note && <span className="block text-[12px] text-slate truncate">{g.note}</span>}
            </span>
            <span className={`tabular-nums shrink-0 ${g.done ? "text-leaf" : ""}`}>
              {g.now} <span className="text-slate">of {g.need}</span>
            </span>
          </li>
        ))}
      </ul>
      <p className="text-[12px] text-slate mt-2">
        {n.approx
          ? "Estimate from public counts: the Analytics API was unavailable, so the views of the videos published in the window stand in for the window. "
          : n.method === "playback_location"
            ? "Shorts views are the views in the Shorts feed; the hours are the watch time outside it (a little high: Shorts replayed from search or a channel page count). "
            : "Watch time in the Shorts feed does not count toward the hours. "}
        Pace over the last {n.window_days} days{generated ? `, written ${ago(generated)}` : ""} by the Maintain workflow.
      </p>
    </section>
  );
}
