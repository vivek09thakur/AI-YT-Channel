import { Fragment } from "react";
import { compact, nextTier } from "@/lib/meter";
import { GROUPS, type Group } from "@/lib/model";
import type { NoteBucket, NotesFile } from "@/lib/notes";
import type { Overview } from "@/lib/state";
import { Card, DotPlot, Empty, HUE, LineChart, PALETTE, Rows, Shares, num, tint } from "./charts";
import { PointTip } from "./PointTip";
import { streamColor } from "./stream";

const sum = (list: number[]) => list.reduce((n, v) => n + v, 0);
/** "physics" as Physics, and a short code such as "mcu" in capitals. */
const cap = (word: string) => (word.length <= 3 ? word.toUpperCase() : word.replace(/^./, (ch) => ch.toUpperCase()));
/** A workflow's title without the bracket that says how it is made, where there is little room. */
const brief = (title: string) => title.replace(/\s*\(.*\)$/, "");
const plural = (n: number, word: string) => `${num(n)} ${word}${n === 1 ? "" : "s"}`;
const weekday = (date: string) => new Intl.DateTimeFormat("en-IN", { weekday: "short", timeZone: "UTC" }).format(new Date(`${date}T12:00:00Z`));
const dayOf = (date: string) => String(Number(date.slice(8, 10)));
const noteDay = (date: string) => (date ? new Intl.DateTimeFormat("en-IN", { day: "numeric", month: "short", timeZone: "UTC" }).format(new Date(`${date}T12:00:00Z`)) : "");
/** "under 45 s" and "80 s and longer" as they fit under a chart. */
const short = (name: string) => name.replace(/^under /, "<").replace(/ and longer$/, "+");
const pairs = (list: NoteBucket[]) => list.map((b) => ({ name: cap(b.name), a: b.median, b: b.best, note: plural(b.n, "video") }));

/**
 * What the numbers say, as cards that arrange themselves in columns: the week's output and the runs behind it, each
 * YouTube channel against the Partner Program, and per channel what the Maintain workflow's notes found.
 */
export function Insights({ overview, notes }: { overview: Overview; notes: NotesFile[] }) {
  const active = overview.workflows.filter((w) => !w.paused);
  const shown = overview.workflows.filter((w) => !w.paused || sum(w.week.map((d) => d.count)) > 0);
  const days = (active[0] ?? overview.workflows[0])?.week.map((d) => d.date) ?? [];
  const perDay = days.map((_, i) => sum(shown.map((w) => w.week[i]?.count ?? 0)));
  const target = sum(active.map((w) => w.target));
  const posted = sum(perDay);

  const ran = overview.workflows.filter((w) => w.runStats.completed > 0);
  const failed = sum(ran.map((w) => w.runStats.failed));

  const channels = overview.accounts
    .filter((a) => a.platform === "youtube")
    .map((acc) => ({ acc, meter: overview.meter?.channels?.find((c) => c.account === acc.matrixName && Array.isArray(c.tiers) && c.tiers.length > 0) ?? null }))
    .flatMap(({ acc, meter }) => (meter ? [{ name: acc.name, colour: acc.for?.length === 1 ? streamColor(acc.for[0]) : HUE.cyan, meter, tier: nextTier(meter) }] : []));
  const gained = sum(channels.map((c) => c.meter.numbers.subs_28d ?? 0));
  const perDayViews = sum(channels.map((c) => c.meter.pace.shorts_views));

  return (
    <div className="insights">
      <PointTip />
      <div className="cards">
        <Card title="Last 7 days" take={target ? <>Plan: <b>{target}</b> a day</> : null}>
          {posted ? (
            <>
              <p className="figure">
                <b>{num(posted)}</b>
                <span>
                  {target ? `of ${num(target * days.length)} ` : ""}videos posted
                </span>
              </p>
              <Shares unit="videos" parts={shown.map((w) => ({ name: brief(w.title), n: sum(w.week.map((d) => d.count)), colour: streamColor(w.id) }))} />
            </>
          ) : (
            <Empty title="Nothing posted this week" hint="It fills in with the first video." />
          )}
        </Card>

        <Card title="Day by day" take={days.length ? <>Today: <b>{perDay[perDay.length - 1]}</b></> : null}>
          {days.length ? (
            <LineChart
              labels={days.map((d, i) => (i === days.length - 1 ? "Today" : weekday(d)))}
              sub={days.map(dayOf)}
              series={[{ name: "Posted", colour: HUE.cyan, values: perDay, area: true }]}
              mark={target ? { value: target, label: `Plan: ${target} a day` } : undefined}
            />
          ) : (
            <Empty title="No days yet" />
          )}
        </Card>

        <Card title="Recent runs" take={ran.length ? failed ? <><b>{failed}</b> failed</> : "None failed" : null}>
          {ran.length ? (
            <DotPlot
              rows={ran.map((w) => ({ name: brief(w.title), mark: streamColor(w.id), a: w.runStats.ok, b: w.runStats.completed, note: `${w.runStats.ok} of ${w.runStats.completed}` }))}
              from={[HUE.lime, "Succeeded"]}
              to={[HUE.slate, "Finished"]}
            />
          ) : (
            <Empty title="No finished runs yet" />
          )}
        </Card>

        <Card title="Subscribers" take={channels.length ? <><b>{gained >= 0 ? "+" : ""}{num(gained)}</b> in 28 days</> : null}>
          {channels.length ? (
            <DotPlot
              rows={channels.map((c) => ({ name: c.name, mark: c.colour, a: c.meter.numbers.subscribers, b: c.tier.subs, note: `${num(c.meter.numbers.subscribers)} of ${num(c.tier.subs)}` }))}
              from={[HUE.cyan, "Now"]}
              to={[HUE.slate, `${channels[0].tier.name} needs`]}
            />
          ) : (
            <Empty title="No channel numbers yet" hint="The Maintain workflow writes them once a day." />
          )}
        </Card>

        <Card title="Shorts views, 90 days" take={channels.length ? <><b>{compact(Math.round(perDayViews))}</b> a day now</> : null}>
          {channels.length ? (
            <>
              <Rows
                rows={channels.map((c) => ({
                  name: c.name,
                  n: c.meter.numbers.shorts_views_90d,
                  colour: c.colour,
                  note: `of ${compact(c.tier.shorts_views)}`,
                  tip: `${c.name}\n${num(c.meter.numbers.shorts_views_90d)} Shorts views in 90 days\n${c.tier.name} needs ${num(c.tier.shorts_views)}\n${num(Math.round(c.meter.pace.shorts_views))} a day at the 28-day pace`,
                }))}
              />
              <p className="card-foot">The bars compare the channels with each other. {channels[0].tier.name} needs {compact(channels[0].tier.shorts_views)} in 90 days, or {num(channels[0].tier.watch_hours)} watch hours in a year.</p>
            </>
          ) : (
            <Empty title="No channel numbers yet" />
          )}
        </Card>

        {notes.map((n) => {
          const best = n.length.slice().sort((a, b) => b.median - a.median)[0];
          const stream = GROUPS.includes(n.group as Group) ? streamColor(n.group as Group) : HUE.cyan;
          const topViews = Math.max(1, ...n.top.map((v) => v.views));
          return (
            <Fragment key={n.group}>
              <header className="cards-head">
                <h2>
                  <i className="stream-mark" style={{ background: stream }} aria-hidden="true" />
                  {n.channel}
                </h2>
                <p>
                  {n.summary} {n.date ? `Notes of ${noteDay(n.date)}, from ${plural(n.videos, "video")}.` : ""}
                </p>
              </header>
              {n.length.length ? (
                <Card sub title="Views by length" take={best ? <>Best median: <b>{short(best.name)}</b></> : null}>
                  <LineChart
                    labels={n.length.map((b) => short(b.name))}
                    sub={n.length.map((b) => String(b.n))}
                    subName="Videos"
                    series={[
                      { name: "Best", colour: HUE.lime, values: n.length.map((b) => b.best) },
                      { name: "Median views", colour: stream, values: n.length.map((b) => b.median), area: true },
                    ]}
                  />
                  <p className="card-foot">Under each length: how many videos it was measured on.</p>
                </Card>
              ) : null}
              {n.kind.length ? (
                <Card sub title="Kinds of video">
                  <DotPlot rows={pairs(n.kind)} from={[stream, "Median views"]} to={[HUE.lime, "Best"]} />
                </Card>
              ) : null}
              {n.genre.length ? (
                <Card sub title="Genres">
                  <DotPlot rows={pairs(n.genre.slice().sort((a, b) => b.median - a.median))} from={[stream, "Median views"]} to={[HUE.lime, "Best"]} />
                </Card>
              ) : null}
              {n.top.length ? (
                <Card sub title="Most watched" take={<><b>{num(n.top[0].views)}</b> at most</>}>
                  <ol className="toplist">
                    {n.top.slice(0, 5).map((v) => (
                      <li key={v.title} data-tip={`${v.title}\n${num(v.views)} views, ${v.seconds} s`}>
                        <span className="truncate">{v.title}</span>
                        <b>{num(v.views)}</b>
                        <span className="toplist-bar" aria-hidden="true">
                          <i style={tint(stream, { "--n": String((v.views / topViews) * 100) })} />
                        </span>
                      </li>
                    ))}
                  </ol>
                </Card>
              ) : null}
              {n.nextTopics.length ? (
                <Card sub title="Lined up next">
                  <div className="words">
                    {n.nextTopics.map((t, i) => (
                      <span key={t} className="chip" style={tint(PALETTE[i % PALETTE.length])}>
                        {t}
                      </span>
                    ))}
                  </div>
                </Card>
              ) : null}
            </Fragment>
          );
        })}

        {notes.length === 0 ? (
          <Card title="What works">
            <Empty title="No notes yet" hint="The Maintain workflow writes them from each channel's analytics." />
          </Card>
        ) : null}
      </div>
    </div>
  );
}
