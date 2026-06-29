<script>
  import * as m from '$lib/paraglide/messages';
  import { goto } from '$app/navigation';
  import { enhance } from '$app/forms';
  import { toast } from 'svelte-sonner';
  import { Loader2 } from '@lucide/svelte';
  import { Button } from '$lib/components/ui/button/index.js';
  import PageHeader from '$lib/components/layout/PageHeader.svelte';

  /** @type {{ data: any, form: any }} */
  let { data, form } = $props();

  let submitting = $state(false);

  /** @type {import('@sveltejs/kit').SubmitFunction} */
  function handleSubmit() {
    submitting = true;
    return async ({ result, update }) => {
      submitting = false;
      if (result.type === 'redirect') {
        toast.success(m.sol_toast_created());
        await update();
      } else if (result.type === 'failure') {
        toast.error(/** @type {any} */ (result.data)?.error || m.sol_toast_create_failed());
        await update({ reset: false });
      }
    };
  }
</script>

<svelte:head>
  <title>{m.sol_new_page_title()}</title>
</svelte:head>

<PageHeader
  title={m.sol_new_solution()}
  breadcrumb={[{ label: m.sol_kb_title(), href: '/solutions' }, { label: m.sol_new_solution() }]}
/>

<div class="mx-auto flex max-w-2xl flex-col gap-4 p-4">
  <form method="POST" use:enhance={handleSubmit} class="flex flex-col gap-4 rounded-md border border-[var(--border-default)] bg-[var(--surface-default)] p-4">
    <label class="flex flex-col gap-1 text-sm">
      <span class="font-medium">{m.sol_title()} <span class="text-red-600">*</span></span>
      <input
        type="text"
        name="title"
        required
        maxlength="255"
        placeholder={m.sol_title_placeholder()}
        value={form?.title ?? ''}
        class="rounded border border-[var(--border-default)] bg-[var(--surface-default)] px-2 py-1.5 text-sm"
      />
    </label>

    <label class="flex flex-col gap-1 text-sm">
      <span class="font-medium">{m.sol_description()}</span>
      <textarea
        name="description"
        rows="10"
        placeholder={m.sol_description_placeholder()}
        class="resize-y rounded border border-[var(--border-default)] bg-[var(--surface-default)] p-2 text-sm font-mono"
      >{form?.description ?? ''}</textarea>
      <span class="text-xs text-[var(--text-secondary)]">
        {m.sol_description_help()}
      </span>
    </label>

    <label class="flex flex-col gap-1 text-sm">
      <span class="font-medium">{m.sol_status()}</span>
      <select
        name="status"
        value={form?.status ?? 'draft'}
        class="rounded border border-[var(--border-default)] bg-[var(--surface-default)] px-2 py-1.5 text-sm"
      >
        <option value="draft">{m.sol_status_draft()}</option>
        <option value="reviewed">{m.sol_status_reviewed()}</option>
        <option value="approved">{m.sol_status_approved()}</option>
      </select>
      <span class="text-xs text-[var(--text-secondary)]">
        {m.sol_status_help()}
      </span>
    </label>

    {#if form?.error}
      <p class="rounded bg-red-50 p-2 text-sm text-red-900 dark:bg-red-900/30 dark:text-red-200">
        {form.error}
      </p>
    {/if}

    <div class="flex items-center justify-end gap-2">
      <Button type="button" variant="ghost" onclick={() => goto('/solutions')}>{m.sol_cancel()}</Button>
      <Button type="submit" disabled={submitting}>
        {#if submitting}<Loader2 class="mr-1 h-3.5 w-3.5 animate-spin" />{/if}
        {m.sol_create_solution()}
      </Button>
    </div>
  </form>
</div>
