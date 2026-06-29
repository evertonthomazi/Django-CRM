<script>
  import { enhance } from '$app/forms';
  import { invalidateAll } from '$app/navigation';
  import { toast } from 'svelte-sonner';
  import { Loader2, Clock, Check, Plus, Trash2 } from '@lucide/svelte';
  import { PageHeader } from '$lib/components/layout';
  import { Button } from '$lib/components/ui/button/index.js';
  import { Input } from '$lib/components/ui/input/index.js';
  import { Label } from '$lib/components/ui/label/index.js';
  import * as m from '$lib/paraglide/messages';

  /** @type {{ data: any, form: any }} */
  let { data, form } = $props();

  const calendar = $derived(data.calendar || {});
  const calendarId = $derived(calendar.id || '');

  const WEEKDAYS = [
    { key: 'monday', label: m.setb_bh_monday() },
    { key: 'tuesday', label: m.setb_bh_tuesday() },
    { key: 'wednesday', label: m.setb_bh_wednesday() },
    { key: 'thursday', label: m.setb_bh_thursday() },
    { key: 'friday', label: m.setb_bh_friday() },
    { key: 'saturday', label: m.setb_bh_saturday() },
    { key: 'sunday', label: m.setb_bh_sunday() }
  ];

  // A short whitelist of common IANA zones; the API accepts any valid zone but
  // a real picker isn't worth it here.
  const TIMEZONES = [
    'UTC',
    'America/New_York',
    'America/Chicago',
    'America/Denver',
    'America/Los_Angeles',
    'Europe/London',
    'Europe/Paris',
    'Europe/Berlin',
    'Asia/Tokyo',
    'Asia/Singapore',
    'Asia/Kolkata',
    'Australia/Sydney'
  ];

  /** @param {string|null|undefined} t */
  const trimSeconds = (t) => (t ? String(t).slice(0, 5) : '');

  let timezone = $state('UTC');
  let name = $state('Default');
  /** @type {Record<string, { open: string, close: string, closed: boolean }>} */
  let days = $state({});
  let saving = $state(false);

  let newHolidayDate = $state('');
  let newHolidayName = $state('');

  $effect(() => {
    timezone = calendar.timezone || 'UTC';
    name = calendar.name || 'Default';
    /** @type {Record<string, { open: string, close: string, closed: boolean }>} */
    const next = {};
    for (const d of WEEKDAYS) {
      const open = trimSeconds(calendar[`${d.key}_open`]);
      const close = trimSeconds(calendar[`${d.key}_close`]);
      next[d.key] = {
        open: open || '09:00',
        close: close || '17:00',
        closed: !open || !close
      };
    }
    days = next;
  });
</script>

<svelte:head>
  <title>{m.setb_bh_page_title()}</title>
</svelte:head>

<PageHeader
  title={m.setb_bh_header_title()}
  subtitle={m.setb_bh_header_subtitle()}
>
  {#snippet actions()}
    <Button type="submit" form="business-hours-form" disabled={saving} class="gap-2">
      {#if saving}
        <Loader2 class="h-4 w-4 animate-spin" />
        {m.setb_bh_saving()}
      {:else}
        <Check class="h-4 w-4" />
        {m.setb_bh_save_changes()}
      {/if}
    </Button>
  {/snippet}
</PageHeader>

<div class="flex-1 p-4 md:p-6 lg:p-8">
  <form
    id="business-hours-form"
    method="POST"
    action="?/update"
    use:enhance={() => {
      saving = true;
      return async ({ result, update }) => {
        await update();
        saving = false;
        if (result.type === 'success') {
          toast.success(m.setb_bh_toast_saved());
          await invalidateAll();
        } else if (result.type === 'failure') {
          toast.error(form?.error || m.setb_bh_toast_save_failed());
        }
      };
    }}
    class="mx-auto max-w-3xl space-y-6"
  >
    <input type="hidden" name="id" value={calendarId} />
    <input type="hidden" name="name" value={name} />

    <section
      class="rounded-lg border border-[var(--border-default)] bg-[var(--surface-default)] p-6 space-y-5"
    >
      <header class="flex items-start gap-3">
        <div
          class="flex h-9 w-9 items-center justify-center rounded-full bg-blue-100 text-blue-700 dark:bg-blue-900/40 dark:text-blue-300"
        >
          <Clock class="h-4 w-4" />
        </div>
        <div>
          <h2 class="text-base font-medium text-[var(--text-primary)]">
            {m.setb_bh_working_hours()}
          </h2>
          <p class="text-sm text-[var(--text-secondary)]">
            {m.setb_bh_working_hours_desc()}
          </p>
        </div>
      </header>

      <div class="space-y-2">
        <Label for="timezone" class="text-sm">{m.setb_bh_timezone()}</Label>
        <select
          id="timezone"
          name="timezone"
          bind:value={timezone}
          class="w-72 rounded-md border border-[var(--border-default)] bg-[var(--surface-default)] px-3 py-2 text-sm focus:ring-2 focus:ring-[var(--color-primary-default)]"
        >
          {#each TIMEZONES as tz (tz)}
            <option value={tz}>{tz}</option>
          {/each}
        </select>
      </div>

      <div class="overflow-hidden rounded-md border border-[var(--border-default)]">
        <table class="w-full text-sm">
          <thead class="bg-[var(--surface-muted)] text-xs uppercase tracking-wide text-[var(--text-secondary)]">
            <tr>
              <th class="px-3 py-2 text-left">{m.setb_bh_th_day()}</th>
              <th class="px-3 py-2 text-left">{m.setb_bh_th_closed()}</th>
              <th class="px-3 py-2 text-left">{m.setb_bh_th_open()}</th>
              <th class="px-3 py-2 text-left">{m.setb_bh_th_close()}</th>
            </tr>
          </thead>
          <tbody>
            {#each WEEKDAYS as d (d.key)}
              <tr class="border-t border-[var(--border-default)]">
                <td class="px-3 py-2">{d.label}</td>
                <td class="px-3 py-2">
                  <input
                    type="checkbox"
                    bind:checked={days[d.key].closed}
                    class="h-4 w-4 rounded border-[var(--border-default)]"
                    aria-label={m.setb_bh_mark_closed_aria({ day: d.label })}
                  />
                  <input
                    type="hidden"
                    name={`${d.key}_closed`}
                    value={days[d.key].closed ? 'true' : 'false'}
                  />
                </td>
                <td class="px-3 py-2">
                  <Input
                    type="time"
                    name={`${d.key}_open`}
                    bind:value={days[d.key].open}
                    disabled={days[d.key].closed}
                    class="w-32"
                  />
                </td>
                <td class="px-3 py-2">
                  <Input
                    type="time"
                    name={`${d.key}_close`}
                    bind:value={days[d.key].close}
                    disabled={days[d.key].closed}
                    class="w-32"
                  />
                </td>
              </tr>
            {/each}
          </tbody>
        </table>
      </div>
    </section>

    {#if form?.error}
      <p class="text-sm text-[var(--color-danger-default)]">{form.error}</p>
    {/if}
  </form>

  <section
    class="mx-auto mt-6 max-w-3xl rounded-lg border border-[var(--border-default)] bg-[var(--surface-default)] p-6 space-y-4"
  >
    <header>
      <h2 class="text-base font-medium text-[var(--text-primary)]">{m.setb_bh_holidays()}</h2>
      <p class="text-sm text-[var(--text-secondary)]">
        {m.setb_bh_holidays_desc()}
      </p>
    </header>

    <form
      method="POST"
      action="?/addHoliday"
      use:enhance={() => async ({ result, update }) => {
        await update();
        if (result.type === 'success') {
          newHolidayDate = '';
          newHolidayName = '';
          toast.success(m.setb_bh_toast_holiday_added());
          await invalidateAll();
        } else if (result.type === 'failure') {
          toast.error(m.setb_bh_toast_holiday_add_failed());
        }
      }}
      class="flex flex-wrap items-end gap-3"
    >
      <input type="hidden" name="id" value={calendarId} />
      <div class="space-y-1">
        <Label for="holiday_date" class="text-xs">{m.setb_bh_date()}</Label>
        <Input
          id="holiday_date"
          name="date"
          type="date"
          bind:value={newHolidayDate}
          required
          class="w-48"
        />
      </div>
      <div class="flex-1 space-y-1">
        <Label for="holiday_name" class="text-xs">{m.setb_name()}</Label>
        <Input
          id="holiday_name"
          name="name"
          type="text"
          maxlength="100"
          placeholder={m.setb_bh_holiday_name_placeholder()}
          bind:value={newHolidayName}
          required
        />
      </div>
      <Button type="submit" variant="outline" class="gap-1">
        <Plus class="h-4 w-4" />
        {m.setb_add()}
      </Button>
    </form>

    {#if (calendar.holidays || []).length === 0}
      <p class="text-sm text-[var(--text-secondary)]">{m.setb_bh_no_holidays()}</p>
    {:else}
      <ul class="divide-y divide-[var(--border-default)] rounded-md border border-[var(--border-default)]">
        {#each calendar.holidays as h (h.id)}
          <li class="flex items-center justify-between gap-2 px-3 py-2 text-sm">
            <span class="flex items-center gap-3">
              <span class="font-mono text-xs text-[var(--text-secondary)]">{h.date}</span>
              <span>{h.name}</span>
            </span>
            <form
              method="POST"
              action="?/removeHoliday"
              use:enhance={() => async ({ result, update }) => {
                await update();
                if (result.type === 'success') {
                  toast.success(m.setb_bh_toast_holiday_removed());
                  await invalidateAll();
                } else if (result.type === 'failure') {
                  toast.error(m.setb_bh_toast_holiday_remove_failed());
                }
              }}
            >
              <input type="hidden" name="id" value={calendarId} />
              <input type="hidden" name="hid" value={h.id} />
              <Button
                type="submit"
                variant="ghost"
                size="sm"
                class="h-7 w-7 p-0 text-[var(--text-secondary)] hover:text-[var(--color-danger-default)]"
                aria-label={m.setb_bh_remove_holiday()}
                title={m.setb_bh_remove_holiday()}
              >
                <Trash2 class="h-4 w-4" />
              </Button>
            </form>
          </li>
        {/each}
      </ul>
    {/if}
  </section>
</div>
