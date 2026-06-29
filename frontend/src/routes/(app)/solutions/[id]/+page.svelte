<script>
  import * as m from '$lib/paraglide/messages';
  import { invalidateAll } from '$app/navigation';
  import { enhance } from '$app/forms';
  import { untrack } from 'svelte';
  import { toast } from 'svelte-sonner';
  import {
    Eye,
    EyeOff,
    Trash2,
    Loader2,
    CheckCircle2,
    Briefcase
  } from '@lucide/svelte';
  import { Button } from '$lib/components/ui/button/index.js';
  import PageHeader from '$lib/components/layout/PageHeader.svelte';

  /** @type {{ data: any }} */
  let { data } = $props();

  const sol = $derived(data.solution);

  let title = $state(untrack(() => sol.title));
  let description = $state(untrack(() => sol.description || ''));
  let statusVal = $state(untrack(() => sol.status));
  let saving = $state(false);

  // Re-seed local form state if the server-loaded solution changes (after a
  // status change via publish/unpublish actions, invalidateAll re-runs load
  // and we want the form to reflect the fresh values).
  $effect(() => {
    title = sol.title;
    description = sol.description || '';
    statusVal = sol.status;
  });

  const dirty = $derived(
    title !== sol.title ||
      (description || '') !== (sol.description || '') ||
      statusVal !== sol.status
  );

  /** @type {import('@sveltejs/kit').SubmitFunction} */
  function handleSave() {
    saving = true;
    return async ({ result, update }) => {
      saving = false;
      await update();
      if (result.type === 'success') {
        toast.success(m.sol_toast_saved());
        await invalidateAll();
      } else if (result.type === 'failure') {
        toast.error(/** @type {any} */ (result.data)?.error || m.sol_toast_save_failed());
      }
    };
  }

  /** @type {import('@sveltejs/kit').SubmitFunction} */
  function handlePublish() {
    return async ({ result, update }) => {
      await update();
      if (result.type === 'success') {
        toast.success(m.sol_toast_published());
        await invalidateAll();
      } else if (result.type === 'failure') {
        toast.error(/** @type {any} */ (result.data)?.error || m.sol_toast_publish_failed());
      }
    };
  }

  /** @type {import('@sveltejs/kit').SubmitFunction} */
  function handleUnpublish() {
    return async ({ result, update }) => {
      await update();
      if (result.type === 'success') {
        toast.success(m.sol_toast_unpublished());
        await invalidateAll();
      } else if (result.type === 'failure') {
        toast.error(/** @type {any} */ (result.data)?.error || m.sol_toast_unpublish_failed());
      }
    };
  }

  /** @type {import('@sveltejs/kit').SubmitFunction} */
  function handleDelete({ cancel }) {
    if (!window.confirm(m.sol_confirm_delete_detail())) {
      cancel();
      return;
    }
    return async ({ result }) => {
      if (result.type === 'redirect') {
        toast.success(m.sol_toast_deleted());
      } else if (result.type === 'failure') {
        toast.error(/** @type {any} */ (result.data)?.error || m.sol_toast_delete_failed());
      }
    };
  }

  /** @param {string} state */
  function statusBadgeClass(state) {
    switch (state) {
      case 'draft':
        return 'bg-slate-100 text-slate-800 dark:bg-slate-800 dark:text-slate-200';
      case 'reviewed':
        return 'bg-blue-100 text-blue-900 dark:bg-blue-900/30 dark:text-blue-200';
      case 'approved':
        return 'bg-emerald-100 text-emerald-900 dark:bg-emerald-900/30 dark:text-emerald-200';
      default:
        return 'bg-[var(--surface-muted)] text-[var(--text-secondary)]';
    }
  }

  /** @param {string} state */
  function statusLabel(state) {
    switch (state) {
      case 'draft':
        return m.sol_status_draft();
      case 'reviewed':
        return m.sol_status_reviewed();
      case 'approved':
        return m.sol_status_approved();
      default:
        return state;
    }
  }

  /** @param {string | null | undefined} d */
  const formatDate = (d) => (d ? new Date(d).toLocaleString() : '—');
</script>

<svelte:head>
  <title>{m.sol_detail_page_title({ title: sol.title })}</title>
</svelte:head>

<PageHeader
  title={sol.title}
  breadcrumb={[{ label: m.sol_kb_title(), href: '/solutions' }, { label: sol.title }]}
>
  {#snippet meta()}
    <span class={`rounded px-2 py-0.5 text-[10px] font-medium uppercase ${statusBadgeClass(sol.status)}`}>
      {statusLabel(sol.status)}
    </span>
    {#if sol.is_published}
      <span class="inline-flex items-center gap-1 rounded bg-green-100 px-2 py-0.5 text-[10px] font-medium uppercase text-green-900 dark:bg-green-900/30 dark:text-green-200">
        <CheckCircle2 class="h-3 w-3" />
        {m.sol_live()}
      </span>
    {/if}
  {/snippet}
  {#snippet actions()}
    {#if sol.is_published}
      <form method="POST" action="?/unpublish" use:enhance={handleUnpublish}>
        <Button type="submit" variant="outline" size="sm" class="gap-1">
          <EyeOff class="h-4 w-4" />
          {m.sol_unpublish()}
        </Button>
      </form>
    {:else}
      <form method="POST" action="?/publish" use:enhance={handlePublish}>
        <Button
          type="submit"
          size="sm"
          class="gap-1"
          disabled={sol.status !== 'approved'}
          title={sol.status !== 'approved'
            ? m.sol_publish_disabled_hint()
            : m.sol_publish_hint()}
        >
          <Eye class="h-4 w-4" />
          {m.sol_publish()}
        </Button>
      </form>
    {/if}
    <form method="POST" action="?/delete" use:enhance={handleDelete}>
      <Button type="submit" variant="ghost" size="sm" class="gap-1">
        <Trash2 class="h-4 w-4 text-red-600" />
        {m.sol_delete()}
      </Button>
    </form>
  {/snippet}
</PageHeader>

<div class="flex flex-col gap-4 p-4">
  <div class="grid grid-cols-1 gap-4 lg:grid-cols-[1fr_320px]">
    <form
      method="POST"
      action="?/update"
      use:enhance={handleSave}
      class="flex flex-col gap-4 rounded-md border border-[var(--border-default)] bg-[var(--surface-default)] p-4"
    >
      <label class="flex flex-col gap-1 text-sm">
        <span class="font-medium">{m.sol_title()}</span>
        <input
          type="text"
          name="title"
          required
          maxlength="255"
          bind:value={title}
          class="rounded border border-[var(--border-default)] bg-[var(--surface-default)] px-2 py-1.5 text-sm"
        />
      </label>

      <label class="flex flex-col gap-1 text-sm">
        <span class="font-medium">{m.sol_description()}</span>
        <textarea
          name="description"
          rows="14"
          bind:value={description}
          class="resize-y rounded border border-[var(--border-default)] bg-[var(--surface-default)] p-2 text-sm font-mono"
        ></textarea>
      </label>

      <label class="flex max-w-xs flex-col gap-1 text-sm">
        <span class="font-medium">{m.sol_status()}</span>
        <select
          name="status"
          bind:value={statusVal}
          class="rounded border border-[var(--border-default)] bg-[var(--surface-default)] px-2 py-1.5 text-sm"
        >
          <option value="draft">{m.sol_status_draft()}</option>
          <option value="reviewed">{m.sol_status_reviewed()}</option>
          <option value="approved">{m.sol_status_approved()}</option>
        </select>
        {#if sol.is_published && statusVal !== 'approved'}
          <span class="text-xs text-amber-700 dark:text-amber-300">
            {m.sol_unpublish_warning()}
          </span>
        {/if}
      </label>

      <div class="flex items-center justify-end gap-2">
        <Button
          type="button"
          variant="ghost"
          disabled={!dirty || saving}
          onclick={() => {
            title = sol.title;
            description = sol.description || '';
            statusVal = sol.status;
          }}
        >
          {m.sol_reset()}
        </Button>
        <Button type="submit" disabled={!dirty || saving}>
          {#if saving}<Loader2 class="mr-1 h-3.5 w-3.5 animate-spin" />{/if}
          {m.sol_save_changes()}
        </Button>
      </div>
    </form>

    <aside class="flex flex-col gap-4">
      <section class="rounded-md border border-[var(--border-default)] bg-[var(--surface-default)] p-3 text-sm">
        <h3 class="mb-2 text-xs font-medium uppercase tracking-wide text-[var(--text-secondary)]">
          {m.sol_metadata()}
        </h3>
        <dl class="space-y-1 text-xs">
          <div class="flex justify-between gap-2">
            <dt class="text-[var(--text-secondary)]">{m.sol_created()}</dt>
            <dd>{formatDate(sol.created_at)}</dd>
          </div>
          <div class="flex justify-between gap-2">
            <dt class="text-[var(--text-secondary)]">{m.sol_updated()}</dt>
            <dd>{formatDate(sol.updated_at)}</dd>
          </div>
          <div class="flex justify-between gap-2">
            <dt class="text-[var(--text-secondary)]">{m.sol_linked_tickets()}</dt>
            <dd>{(sol.linked_cases || []).length}</dd>
          </div>
        </dl>
      </section>

      <section class="rounded-md border border-[var(--border-default)] bg-[var(--surface-default)] p-3 text-sm">
        <h3 class="mb-2 flex items-center gap-1 text-xs font-medium uppercase tracking-wide text-[var(--text-secondary)]">
          <Briefcase class="h-3 w-3" />
          {m.sol_linked_tickets()}
        </h3>
        {#if !sol.linked_cases || sol.linked_cases.length === 0}
          <p class="text-xs text-[var(--text-secondary)]">{m.sol_no_linked_tickets()}</p>
        {:else}
          <ul class="space-y-1">
            {#each sol.linked_cases as c (c.id)}
              <li>
                <a
                  href={`/tickets/${c.id}`}
                  class="block truncate rounded px-1 py-0.5 text-xs hover:bg-[var(--surface-sunken)]"
                >
                  {c.name || c.subject || m.sol_untitled_ticket()}
                </a>
              </li>
            {/each}
          </ul>
          <p class="mt-2 text-[10px] text-[var(--text-secondary)]">
            {m.sol_linked_tickets_note()}
          </p>
        {/if}
      </section>
    </aside>
  </div>
</div>
