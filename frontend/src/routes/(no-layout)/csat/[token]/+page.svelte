<script>
  import { enhance } from '$app/forms';
  import { untrack } from 'svelte';
  import { Star, CheckCircle2 } from '@lucide/svelte';
  import * as m from '$lib/paraglide/messages';

  /** @type {{ data: import('./$types').PageData, form: import('./$types').ActionData }} */
  let { data, form } = $props();

  // Local rating state, seeded from the loader if the customer already
  // submitted within the edit window.
  let rating = $state(untrack(() => data.survey?.rating ?? 0));
  let comment = $state(untrack(() => data.survey?.comment ?? ''));
  let hover = $state(0);
  let submitting = $state(false);
</script>

<svelte:head>
  <title>{m.pub_csat_title()} — {data.survey?.orgName ?? m.pub_csat_title_fallback()}</title>
  <meta name="robots" content="noindex" />
</svelte:head>

<main class="mx-auto flex min-h-screen max-w-md flex-col justify-center px-4 py-10">
  {#if data.gone}
    <section class="rounded-lg border border-[var(--border-default)] bg-[var(--surface-default)] p-6 text-center">
      <h1 class="text-lg font-semibold">{m.pub_csat_expired_title()}</h1>
      <p class="mt-2 text-sm text-[var(--text-secondary)]">
        {m.pub_csat_expired_body()}
      </p>
    </section>
  {:else if data.invalid}
    <section class="rounded-lg border border-[var(--border-default)] bg-[var(--surface-default)] p-6 text-center">
      <h1 class="text-lg font-semibold">{m.pub_csat_invalid_title()}</h1>
      <p class="mt-2 text-sm text-[var(--text-secondary)]">
        {m.pub_csat_invalid_body()}
      </p>
    </section>
  {:else if data.error}
    <section class="rounded-lg border border-red-200 bg-red-50 p-6 text-center">
      <h1 class="text-lg font-semibold text-red-700">{m.pub_csat_error_title()}</h1>
      <p class="mt-2 text-sm text-red-700/80">{data.error}</p>
    </section>
  {:else if form?.success}
    <section
      class="flex flex-col items-center gap-3 rounded-lg border border-[var(--border-default)] bg-[var(--surface-default)] p-8 text-center"
    >
      <CheckCircle2 class="size-10 text-green-600" />
      <h1 class="text-lg font-semibold">{m.pub_csat_thanks_title()}</h1>
      <p class="text-sm text-[var(--text-secondary)]">
        {@html m.pub_csat_thanks_body({ rating: `<strong>${form.rating}/5</strong>` })}
      </p>
    </section>
  {:else if data.survey}
    <header class="mb-4 text-center">
      <h1 class="text-lg font-semibold">{m.pub_csat_heading()}</h1>
      <p class="mt-1 text-sm text-[var(--text-secondary)]">
        {data.survey.orgName} · {m.pub_csat_ticket({ subject: data.survey.ticketSubject })}
      </p>
      <p class="mt-1 text-xs text-[var(--text-secondary)]">
        {m.pub_csat_agent({ name: data.survey.agentName })}
      </p>
    </header>

    <form
      method="POST"
      action="?/submit"
      use:enhance={() => {
        submitting = true;
        return async ({ result, update }) => {
          submitting = false;
          await update();
        };
      }}
      class="space-y-4 rounded-lg border border-[var(--border-default)] bg-[var(--surface-default)] p-6"
    >
      <input type="hidden" name="rating" value={rating} />

      <div class="flex justify-center gap-1" aria-label={m.pub_csat_rate_aria()}>
        {#each [1, 2, 3, 4, 5] as n (n)}
          <button
            type="button"
            class="rounded p-1 transition focus:outline-none focus-visible:ring-2 focus-visible:ring-[var(--color-primary-default)]"
            aria-label={n === 1 ? m.pub_csat_rate_star_one({ count: n }) : m.pub_csat_rate_star_other({ count: n })}
            onclick={() => (rating = n)}
            onmouseenter={() => (hover = n)}
            onmouseleave={() => (hover = 0)}
          >
            <Star
              class="size-9 transition-colors {(hover || rating) >= n
                ? 'fill-amber-400 text-amber-400'
                : 'text-[var(--text-secondary)]'}"
            />
          </button>
        {/each}
      </div>

      <div>
        <label for="comment" class="text-xs font-medium text-[var(--text-secondary)]">
          {m.pub_csat_comment_label()}
        </label>
        <textarea
          id="comment"
          name="comment"
          rows="3"
          bind:value={comment}
          placeholder={m.pub_csat_comment_placeholder()}
          class="mt-1 w-full rounded-md border border-[var(--border-default)] bg-[var(--surface-default)] p-2 text-sm focus:border-[var(--color-primary-default)] focus:outline-none"
        ></textarea>
      </div>

      {#if form?.error}
        <div class="rounded border border-red-200 bg-red-50 p-2 text-xs text-red-700">
          {form.error}
        </div>
      {/if}

      <button
        type="submit"
        disabled={!rating || submitting}
        class="w-full rounded-md bg-[var(--color-primary-default)] px-3 py-2 text-sm font-medium text-white transition hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-50"
      >
        {submitting ? m.pub_csat_submitting() : m.pub_csat_submit()}
      </button>

      <p class="text-center text-[10px] text-[var(--text-secondary)]">
        {m.pub_csat_footer()}
      </p>
    </form>
  {/if}
</main>
