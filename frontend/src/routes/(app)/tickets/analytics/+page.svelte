<script>
  import * as m from '$lib/paraglide/messages';
  import { goto } from '$app/navigation';
  import { page } from '$app/state';
  import { untrack } from 'svelte';
  import { Button } from '$lib/components/ui/button/index.js';
  import { Input } from '$lib/components/ui/input/index.js';
  import { Label } from '$lib/components/ui/label/index.js';
  import {
    Activity,
    AlertTriangle,
    BarChart3,
    Clock,
    Download,
    LineChart,
    Users
  } from '@lucide/svelte';
  import Sparkline from '$lib/components/tickets/analytics/Sparkline.svelte';
  import HBarChart from '$lib/components/tickets/analytics/HBarChart.svelte';
  import PageHeader from '$lib/components/layout/PageHeader.svelte';

  /** @type {{ data: import('./$types').PageData }} */
  let { data } = $props();

  let filters = $state(untrack(() => ({ ...data.filters })));
  $effect(() => {
    filters = { ...data.filters };
  });

  function applyFilters() {
    const u = new URL(page.url);
    for (const key of ['from', 'to', 'priority', 'team', 'agent']) {
      const v = filters[/** @type {keyof typeof filters} */ (key)];
      if (v) u.searchParams.set(key, v);
      else u.searchParams.delete(key);
    }
    goto(`${u.pathname}?${u.searchParams.toString()}`, {
      keepFocus: true,
      noScroll: true,
      invalidateAll: true
    });
  }

  function resetFilters() {
    filters = { from: '', to: '', priority: '', team: '', agent: '' };
    goto(page.url.pathname, { invalidateAll: true });
  }

  function fmtHours(/** @type {number | null} */ n) {
    if (n === null || n === undefined || !Number.isFinite(n)) return '—';
    if (n < 1) return `${Math.round(n * 60)}m`;
    if (n < 24) return `${n.toFixed(1)}h`;
    return `${(n / 24).toFixed(1)}d`;
  }

  function fmtPercent(/** @type {number | null} */ n) {
    if (n === null || n === undefined || !Number.isFinite(n)) return '—';
    return `${(n * 100).toFixed(1)}%`;
  }

  function buildExportUrl(/** @type {string} */ metric, /** @type {string} */ bucket = '') {
    const u = new URLSearchParams();
    u.set('metric', metric);
    if (bucket) u.set('bucket', bucket);
    u.set('fmt', 'csv');
    for (const key of ['from', 'to', 'priority', 'team', 'agent']) {
      const v = data.filters[/** @type {keyof typeof data.filters} */ (key)];
      if (v) u.set(key, v);
    }
    return `/api/cases/analytics/export/?${u.toString()}`;
  }
</script>

<PageHeader title={m.tkt_an_heading()}>
  {#snippet titleIcon()}
    <BarChart3 class="size-4" />
  {/snippet}
  {#snippet actions()}
    <a
      href="/tickets"
      class="text-xs font-medium text-[var(--text-secondary)] hover:underline"
    >
      {m.tkt_an_back_to_tickets()}
    </a>
  {/snippet}
</PageHeader>

<div class="space-y-6 p-6">
  <!-- Filter bar -->
  <section
    class="flex flex-wrap items-end gap-3 rounded-lg border border-[var(--border-default)] bg-[var(--surface-default)] p-4"
  >
    <div>
      <Label for="from" class="text-xs">{m.tkt_an_from()}</Label>
      <Input
        id="from"
        type="date"
        bind:value={filters.from}
        class="h-8 w-36 text-xs"
      />
    </div>
    <div>
      <Label for="to" class="text-xs">{m.tkt_an_to()}</Label>
      <Input
        id="to"
        type="date"
        bind:value={filters.to}
        class="h-8 w-36 text-xs"
      />
    </div>
    <div>
      <Label for="priority" class="text-xs">{m.tkt_an_priority()}</Label>
      <select
        id="priority"
        bind:value={filters.priority}
        class="h-8 rounded-md border border-[var(--border-default)] bg-[var(--surface-default)] px-2 text-xs"
      >
        <option value="">{m.tkt_an_all()}</option>
        {#each data.priorities as p (p)}
          <option value={p}>{p}</option>
        {/each}
      </select>
    </div>
    <div>
      <Label for="agent" class="text-xs">{m.tkt_an_agent()}</Label>
      <select
        id="agent"
        bind:value={filters.agent}
        class="h-8 rounded-md border border-[var(--border-default)] bg-[var(--surface-default)] px-2 text-xs"
      >
        <option value="">{m.tkt_an_all()}</option>
        {#each data.formOptions.users as u (u.id)}
          <option value={u.id}>{u.email}</option>
        {/each}
      </select>
    </div>
    <div>
      <Label for="team" class="text-xs">{m.tkt_an_team()}</Label>
      <select
        id="team"
        bind:value={filters.team}
        class="h-8 rounded-md border border-[var(--border-default)] bg-[var(--surface-default)] px-2 text-xs"
      >
        <option value="">{m.tkt_an_all()}</option>
        {#each data.formOptions.teams as t (t.id)}
          <option value={t.id}>{t.name}</option>
        {/each}
      </select>
    </div>
    <Button size="sm" onclick={applyFilters}>{m.tkt_an_apply()}</Button>
    <Button size="sm" variant="ghost" onclick={resetFilters}>{m.tkt_an_reset()}</Button>
  </section>

  <!-- Tile grid -->
  <div class="grid grid-cols-1 gap-4 lg:grid-cols-2">
    <!-- FRT tile -->
    <section
      class="space-y-3 rounded-lg border border-[var(--border-default)] bg-[var(--surface-default)] p-4"
    >
      <header class="flex items-center justify-between">
        <div class="flex items-center gap-2">
          <Clock class="size-4 text-[var(--color-primary-default)]" />
          <h2 class="text-sm font-semibold">{m.tkt_an_frt_title()}</h2>
        </div>
        <a
          href={buildExportUrl('frt')}
          download
          class="inline-flex items-center gap-1 text-xs text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
        >
          <Download class="size-3" /> {m.tkt_an_export()}
        </a>
      </header>
      <div class="grid grid-cols-3 gap-2">
        <div>
          <div class="text-xs text-[var(--text-secondary)]">{m.tkt_an_median()}</div>
          <div class="text-lg font-bold tabular-nums">
            {fmtHours(data.metrics.frt.median_hours)}
          </div>
        </div>
        <div>
          <div class="text-xs text-[var(--text-secondary)]">{m.tkt_an_p90()}</div>
          <div class="text-lg font-bold tabular-nums">
            {fmtHours(data.metrics.frt.p90_hours)}
          </div>
        </div>
        <div>
          <div class="text-xs text-[var(--text-secondary)]">{m.tkt_an_tickets()}</div>
          <div class="text-lg font-bold tabular-nums">{data.metrics.frt.count}</div>
        </div>
      </div>
      <Sparkline
        points={data.metrics.frt.series.map((s) => ({ x: s.bucket, y: s.median }))}
        format={fmtHours}
        label={m.tkt_an_frt_trend()}
      />
      {#if data.metrics.frt.breach_count > 0}
        <div class="flex items-center gap-2 text-xs text-amber-700">
          <AlertTriangle class="size-3.5" />
          {m.tkt_an_frt_breached({ count: data.metrics.frt.breach_count })}
        </div>
      {/if}
    </section>

    <!-- MTTR tile -->
    <section
      class="space-y-3 rounded-lg border border-[var(--border-default)] bg-[var(--surface-default)] p-4"
    >
      <header class="flex items-center justify-between">
        <div class="flex items-center gap-2">
          <Activity class="size-4 text-[var(--color-primary-default)]" />
          <h2 class="text-sm font-semibold">{m.tkt_an_mttr_title()}</h2>
        </div>
        <a
          href={buildExportUrl('mttr')}
          download
          class="inline-flex items-center gap-1 text-xs text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
        >
          <Download class="size-3" /> {m.tkt_an_export()}
        </a>
      </header>
      <div class="grid grid-cols-3 gap-2">
        <div>
          <div class="text-xs text-[var(--text-secondary)]">{m.tkt_an_mean()}</div>
          <div class="text-lg font-bold tabular-nums">
            {fmtHours(data.metrics.mttr.mean_hours)}
          </div>
        </div>
        <div>
          <div class="text-xs text-[var(--text-secondary)]">{m.tkt_an_median()}</div>
          <div class="text-lg font-bold tabular-nums">
            {fmtHours(data.metrics.mttr.median_hours)}
          </div>
        </div>
        <div>
          <div class="text-xs text-[var(--text-secondary)]">{m.tkt_an_p90()}</div>
          <div class="text-lg font-bold tabular-nums">
            {fmtHours(data.metrics.mttr.p90_hours)}
          </div>
        </div>
      </div>
      <HBarChart
        bars={data.priorities.map((p) => ({
          label: p,
          value: data.metrics.mttr.by_priority?.[p]?.median_hours ?? null
        }))}
        format={fmtHours}
      />
    </section>

    <!-- Backlog tile -->
    <section
      class="space-y-3 rounded-lg border border-[var(--border-default)] bg-[var(--surface-default)] p-4"
    >
      <header class="flex items-center justify-between">
        <div class="flex items-center gap-2">
          <LineChart class="size-4 text-[var(--color-primary-default)]" />
          <h2 class="text-sm font-semibold">{m.tkt_an_backlog_title()}</h2>
        </div>
      </header>
      <Sparkline
        points={data.metrics.backlog.series.map((s) => ({ x: s.date, y: s.open_count }))}
        format={(n) => Math.round(n).toString()}
        label={m.tkt_an_open_backlog()}
      />
      {#if data.metrics.backlog.series.some((s) => s.urgent_count > 0)}
        <div class="text-xs text-[var(--text-secondary)]">
          {m.tkt_an_peak_urgent()} <span class="font-semibold text-red-600">
            {Math.max(...data.metrics.backlog.series.map((s) => s.urgent_count))}
          </span>
        </div>
      {/if}
    </section>

    <!-- SLA tile -->
    <section
      class="space-y-3 rounded-lg border border-[var(--border-default)] bg-[var(--surface-default)] p-4"
    >
      <header class="flex items-center justify-between">
        <div class="flex items-center gap-2">
          <AlertTriangle class="size-4 text-[var(--color-primary-default)]" />
          <h2 class="text-sm font-semibold">{m.tkt_an_sla_title()}</h2>
        </div>
        <a
          href={buildExportUrl('sla', 'frt_breach')}
          download
          class="inline-flex items-center gap-1 text-xs text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
          title={m.tkt_an_export_frt_title()}
        >
          <Download class="size-3" /> {m.tkt_an_export_frt_breaches()}
        </a>
      </header>
      <div class="grid grid-cols-2 gap-2">
        <div>
          <div class="text-xs text-[var(--text-secondary)]">{m.tkt_an_frt_breach_rate()}</div>
          <div class="text-lg font-bold tabular-nums">
            {fmtPercent(data.metrics.sla.frt_breach_rate)}
          </div>
          <div class="text-xs text-[var(--text-secondary)]">
            {m.tkt_an_breach_count({ count: data.metrics.sla.frt_breach_count, total: data.metrics.sla.total })}
          </div>
        </div>
        <div>
          <div class="text-xs text-[var(--text-secondary)]">{m.tkt_an_resolution_breach_rate()}</div>
          <div class="text-lg font-bold tabular-nums">
            {fmtPercent(data.metrics.sla.resolution_breach_rate)}
          </div>
          <div class="text-xs text-[var(--text-secondary)]">
            {m.tkt_an_breach_count({ count: data.metrics.sla.resolution_breach_count, total: data.metrics.sla.total })}
          </div>
        </div>
      </div>
      <HBarChart
        bars={data.priorities.map((p) => ({
          label: p,
          value: data.metrics.sla.by_priority?.[p]?.frt_breach_rate ?? null
        }))}
        format={fmtPercent}
      />
    </section>
  </div>

  <!-- Per-agent table -->
  <section
    class="space-y-3 rounded-lg border border-[var(--border-default)] bg-[var(--surface-default)] p-4"
  >
    <header class="flex items-center justify-between">
      <div class="flex items-center gap-2">
        <Users class="size-4 text-[var(--color-primary-default)]" />
        <h2 class="text-sm font-semibold">{m.tkt_an_per_agent()}</h2>
      </div>
    </header>
    {#if data.metrics.agents.results.length === 0}
      <div class="p-3 text-center text-xs italic text-[var(--text-secondary)]">
        {m.tkt_an_no_assigned()}
      </div>
    {:else}
      <table class="w-full text-sm">
        <thead>
          <tr class="border-b border-[var(--border-default)] text-left text-xs text-[var(--text-secondary)]">
            <th class="py-1.5 font-medium">{m.tkt_an_th_agent()}</th>
            <th class="py-1.5 text-right font-medium">{m.tkt_an_th_handled()}</th>
            <th class="py-1.5 text-right font-medium">{m.tkt_an_th_avg_frt()}</th>
            <th class="py-1.5 text-right font-medium">{m.tkt_an_th_breach_rate()}</th>
            <th class="py-1.5 text-right font-medium">{m.tkt_an_th_csat()}</th>
          </tr>
        </thead>
        <tbody>
          {#each data.metrics.agents.results as row (row.profile_id)}
            <tr class="border-b border-[var(--border-default)]/40">
              <td class="py-1.5">{row.email || row.name}</td>
              <td class="py-1.5 text-right tabular-nums">{row.handled}</td>
              <td class="py-1.5 text-right tabular-nums">
                {fmtHours(row.avg_frt_hours)}
              </td>
              <td class="py-1.5 text-right tabular-nums">
                {fmtPercent(row.breach_rate)}
              </td>
              <td class="py-1.5 text-right tabular-nums text-[var(--text-secondary)]">
                {row.csat_avg ?? '—'}
              </td>
            </tr>
          {/each}
        </tbody>
      </table>
      <p class="text-[10px] italic text-[var(--text-secondary)]">
        {m.tkt_an_csat_footnote()}
      </p>
    {/if}
  </section>
</div>
