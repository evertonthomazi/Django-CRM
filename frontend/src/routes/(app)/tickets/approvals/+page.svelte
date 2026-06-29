<script>
  import * as m from '$lib/paraglide/messages';
  import { goto, invalidateAll } from '$app/navigation';
  import { page } from '$app/state';
  import { toast } from 'svelte-sonner';
  import { ShieldCheck, Loader2, Check, X, Ban } from '@lucide/svelte';
  import PageHeader from '$lib/components/layout/PageHeader.svelte';
  import { Button } from '$lib/components/ui/button/index.js';

  /** @type {{ data: any }} */
  let { data } = $props();

  const approvals = $derived(data.approvals || []);
  const tab = $derived(data.tab);
  const stateFilter = $derived(data.stateFilter);
  const isAdmin = $derived(!!data.isAdmin);

  let pending = $state(false);
  let rejectReason = $state('');
  let rejectingId = $state(/** @type {string | null} */ (null));

  function setTab(/** @type {'mine'|'all'} */ next) {
    const url = new URL(page.url);
    url.searchParams.set('tab', next);
    goto(url.pathname + '?' + url.searchParams.toString());
  }

  function setState(/** @type {string} */ next) {
    const url = new URL(page.url);
    url.searchParams.set('state', next);
    goto(url.pathname + '?' + url.searchParams.toString());
  }

  /** @param {string} id */
  async function approve(id) {
    pending = true;
    try {
      const res = await fetch(`/api/cases/approvals/${id}/approve/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({})
      });
      if (!res.ok) {
        const body = await res.json().catch(() => ({}));
        toast.error(body?.error || m.tkt_appr_toast_approve_failed());
        return;
      }
      toast.success(m.tkt_appr_toast_approved());
      await invalidateAll();
    } finally {
      pending = false;
    }
  }

  /** @param {string} id */
  async function reject(id) {
    if (!rejectReason.trim()) {
      toast.error(m.tkt_appr_toast_reason_required());
      return;
    }
    pending = true;
    try {
      const res = await fetch(`/api/cases/approvals/${id}/reject/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ reason: rejectReason })
      });
      if (!res.ok) {
        const body = await res.json().catch(() => ({}));
        toast.error(body?.error || m.tkt_appr_toast_reject_failed());
        return;
      }
      toast.success(m.tkt_appr_toast_rejected());
      rejectingId = null;
      rejectReason = '';
      await invalidateAll();
    } finally {
      pending = false;
    }
  }

  /** @param {string} id */
  async function cancel(id) {
    if (!window.confirm(m.tkt_appr_confirm_cancel())) return;
    pending = true;
    try {
      const res = await fetch(`/api/cases/approvals/${id}/cancel/`, {
        method: 'POST'
      });
      if (!res.ok) {
        const body = await res.json().catch(() => ({}));
        toast.error(body?.error || m.tkt_appr_toast_cancel_failed());
        return;
      }
      toast.success(m.tkt_appr_toast_cancelled());
      await invalidateAll();
    } finally {
      pending = false;
    }
  }

  /** @param {string} state */
  function badgeClass(state) {
    if (state === 'pending')
      return 'bg-amber-100 text-amber-900 dark:bg-amber-900/30 dark:text-amber-200';
    if (state === 'approved')
      return 'bg-emerald-100 text-emerald-900 dark:bg-emerald-900/30 dark:text-emerald-200';
    if (state === 'rejected')
      return 'bg-red-100 text-red-900 dark:bg-red-900/30 dark:text-red-200';
    return 'bg-[var(--surface-muted)] text-[var(--text-secondary)]';
  }

  /** @param {string} state */
  function stateLabel(state) {
    if (state === 'pending') return m.tkt_appr_state_pending();
    if (state === 'approved') return m.tkt_appr_state_approved();
    if (state === 'rejected') return m.tkt_appr_state_rejected();
    if (state === 'cancelled') return m.tkt_appr_state_cancelled();
    return state;
  }
</script>

<svelte:head>
  <title>{m.tkt_appr_page_title()}</title>
</svelte:head>

<PageHeader title={m.tkt_appr_heading()}>
  {#snippet titleIcon()}
    <ShieldCheck class="size-4" />
  {/snippet}
</PageHeader>

<div class="flex flex-col gap-4 p-4">
  <div class="flex flex-wrap items-center gap-3 text-sm">
    <div class="inline-flex rounded-md border border-[var(--border-default)] p-0.5">
      <button
        type="button"
        onclick={() => setTab('mine')}
        class="rounded px-3 py-1 text-xs {tab === 'mine'
          ? 'bg-[var(--surface-muted)] font-medium'
          : 'text-[var(--text-secondary)] hover:bg-[var(--surface-muted)]'}"
      >
        {m.tkt_appr_tab_mine()}
      </button>
      <button
        type="button"
        onclick={() => setTab('all')}
        class="rounded px-3 py-1 text-xs {tab === 'all'
          ? 'bg-[var(--surface-muted)] font-medium'
          : 'text-[var(--text-secondary)] hover:bg-[var(--surface-muted)]'}"
      >
        {m.tkt_appr_tab_all()}
      </button>
    </div>

    <select
      value={stateFilter}
      onchange={(e) => setState(/** @type {HTMLSelectElement} */ (e.currentTarget).value)}
      class="rounded-md border border-[var(--border-default)] bg-[var(--surface-default)] px-2 py-1 text-xs"
    >
      <option value="pending">{m.tkt_appr_state_pending()}</option>
      <option value="approved">{m.tkt_appr_state_approved()}</option>
      <option value="rejected">{m.tkt_appr_state_rejected()}</option>
      <option value="cancelled">{m.tkt_appr_state_cancelled()}</option>
      <option value="all">{m.tkt_appr_state_all()}</option>
    </select>

    {#if pending}
      <Loader2 class="h-3.5 w-3.5 animate-spin text-[var(--text-secondary)]" />
    {/if}
  </div>

  {#if data.loadError}
    <p class="rounded-md border border-red-200 bg-red-50 p-3 text-sm text-red-900 dark:border-red-900/40 dark:bg-red-900/20 dark:text-red-200">
      {data.loadError}
    </p>
  {:else if approvals.length === 0}
    <p class="rounded-md border border-[var(--border-default)] bg-[var(--surface-muted)] p-4 text-center text-sm text-[var(--text-secondary)]">
      {m.tkt_appr_empty()}
    </p>
  {:else}
    <ul class="flex flex-col gap-2">
      {#each approvals as a (a.id)}
        <li class="rounded-md border border-[var(--border-default)] bg-[var(--surface-default)] p-3 text-sm">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <div class="flex flex-col">
              <a
                href={`/tickets/${a.case_summary?.id}`}
                class="font-medium hover:underline"
              >
                {a.case_summary?.name || m.tkt_appr_fallback_ticket()}
              </a>
              <span class="text-xs text-[var(--text-secondary)]">
                {a.rule_summary?.name || m.tkt_appr_fallback_rule()} · {a.case_summary?.priority}
              </span>
            </div>
            <span
              class={`rounded px-2 py-0.5 text-[10px] font-medium uppercase ${badgeClass(a.state)}`}
            >
              {stateLabel(a.state)}
            </span>
          </div>

          <p class="mt-1 text-xs text-[var(--text-secondary)]">
            {m.tkt_appr_requested_by({ email: a.requested_by?.email || m.tkt_appr_unknown(), date: new Date(a.created_at).toLocaleDateString() })}
            {#if a.note}
              — <span class="italic">"{a.note}"</span>
            {/if}
          </p>

          {#if a.state === 'rejected' && a.reason}
            <p class="mt-1 rounded bg-red-50 p-2 text-xs text-red-900 dark:bg-red-900/30 dark:text-red-200">
              <strong>{m.tkt_appr_rejected_label()}</strong> {a.reason}
            </p>
          {/if}

          {#if a.state === 'pending'}
            <div class="mt-2 flex flex-wrap gap-2">
              <Button size="sm" disabled={pending} onclick={() => approve(a.id)}>
                <Check class="mr-1 h-3.5 w-3.5" /> {m.tkt_appr_approve()}
              </Button>
              <Button
                size="sm"
                variant="outline"
                disabled={pending}
                onclick={() => (rejectingId = rejectingId === a.id ? null : a.id)}
              >
                <X class="mr-1 h-3.5 w-3.5" /> {m.tkt_appr_reject()}
              </Button>
              {#if a.requested_by?.id === data.currentProfileId || isAdmin}
                <Button
                  size="sm"
                  variant="ghost"
                  disabled={pending}
                  onclick={() => cancel(a.id)}
                >
                  <Ban class="mr-1 h-3.5 w-3.5" /> {m.tkt_appr_cancel()}
                </Button>
              {/if}
            </div>

            {#if rejectingId === a.id}
              <textarea
                bind:value={rejectReason}
                rows="2"
                placeholder={m.tkt_appr_reason_placeholder()}
                class="mt-2 w-full rounded border border-[var(--border-default)] bg-[var(--surface-default)] p-2 text-xs"
              ></textarea>
              <Button
                size="sm"
                variant="outline"
                class="mt-1"
                disabled={pending || !rejectReason.trim()}
                onclick={() => reject(a.id)}
              >
                {m.tkt_appr_confirm_rejection()}
              </Button>
            {/if}
          {/if}
        </li>
      {/each}
    </ul>
  {/if}
</div>
