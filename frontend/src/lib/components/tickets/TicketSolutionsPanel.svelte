<script>
  import { enhance } from '$app/forms';
  import { invalidateAll } from '$app/navigation';
  import { toast } from 'svelte-sonner';
  import { Plus, X, BookOpen } from '@lucide/svelte';
  import { Button } from '$lib/components/ui/button/index.js';
  import * as m from '$lib/paraglide/messages';

  /** @type {{ ticketId: string, linked: any[], available: any[] }} */
  let { ticketId, linked, available } = $props();

  let pickerOpen = $state(false);
  let search = $state('');

  const linkedIds = $derived(new Set(linked.map((s) => s.id)));
  const filteredAvailable = $derived(
    available.filter(
      (s) =>
        !linkedIds.has(s.id) &&
        (search === '' || s.title.toLowerCase().includes(search.toLowerCase()))
    )
  );
</script>

<section class="rounded-lg border border-[var(--border-default)] bg-[var(--surface-default)] p-4">
  <div class="mb-3 flex items-center justify-between">
    <h3 class="text-sm font-medium text-[var(--text-secondary)]">
      {m.tktc_kb_heading({ n: linked.length })}
    </h3>
    <Button size="sm" variant="ghost" onclick={() => (pickerOpen = !pickerOpen)}>
      <Plus class="mr-1 h-3 w-3" />
      {m.tktc_link_solution()}
    </Button>
  </div>

  {#if pickerOpen}
    <div class="mb-3 rounded-md border border-[var(--border-default)] p-2">
      <input
        type="text"
        bind:value={search}
        placeholder={m.tktc_search_published_solutions()}
        class="mb-2 w-full rounded-md border border-[var(--border-default)] px-2 py-1 text-sm"
      />
      {#if available.length === 0}
        <div class="px-1 py-2 text-xs text-[var(--text-secondary)]">
          {m.tktc_no_published_solutions()}
          <a href="/solutions" class="text-[var(--text-primary)] underline">
            {m.tktc_visit_kb()}
          </a>
          {m.tktc_to_publish_one()}
        </div>
      {:else if filteredAvailable.length === 0}
        <p class="px-1 py-2 text-xs text-[var(--text-secondary)]">
          {linkedIds.size > 0 && search === ''
            ? m.tktc_all_solutions_linked()
            : m.tktc_no_matching_solutions()}
        </p>
      {:else}
        <ul class="max-h-48 overflow-y-auto">
          {#each filteredAvailable as sol (sol.id)}
            <li class="flex items-center justify-between gap-2 rounded px-2 py-1 hover:bg-[var(--surface-sunken)]">
              <span class="truncate text-sm">{sol.title}</span>
              <form
                method="POST"
                action="?/linkSolution"
                use:enhance={() =>
                  async ({ result }) => {
                    if (result.type === 'success') {
                      toast.success(m.tktc_solution_linked());
                      pickerOpen = false;
                      search = '';
                      await invalidateAll();
                    } else {
                      toast.error(m.tktc_link_failed());
                    }
                  }}
              >
                <input type="hidden" name="solutionId" value={sol.id} />
                <Button type="submit" size="sm" variant="outline">{m.tktc_link()}</Button>
              </form>
            </li>
          {/each}
        </ul>
      {/if}
    </div>
  {/if}

  {#if linked.length === 0}
    <div class="flex flex-col items-center gap-1 py-4 text-center">
      <BookOpen class="h-6 w-6 text-[var(--text-tertiary)]" />
      <p class="text-xs text-[var(--text-secondary)]">{m.tktc_no_kb_linked()}</p>
    </div>
  {:else}
    <ul class="space-y-2">
      {#each linked as sol (sol.id)}
        <li class="flex items-start justify-between gap-2 rounded-md bg-[var(--surface-sunken)] p-2">
          <div class="min-w-0">
            <p class="truncate text-sm font-medium">{sol.title}</p>
            {#if sol.description}
              <p class="truncate text-xs text-[var(--text-secondary)]">
                {sol.description.slice(0, 100)}
              </p>
            {/if}
          </div>
          <form
            method="POST"
            action="?/unlinkSolution"
            use:enhance={() =>
              async ({ result }) => {
                if (result.type === 'success') {
                  toast.success(m.tktc_solution_unlinked());
                  await invalidateAll();
                }
              }}
          >
            <input type="hidden" name="solutionId" value={sol.id} />
            <Button type="submit" size="sm" variant="ghost" aria-label={m.tktc_unlink()}>
              <X class="h-3 w-3" />
            </Button>
          </form>
        </li>
      {/each}
    </ul>
  {/if}
</section>
