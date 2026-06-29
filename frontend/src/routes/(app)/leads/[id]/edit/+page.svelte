<script>
  import { goto } from '$app/navigation';
  import { toast } from 'svelte-sonner';
  import { Loader2 } from '@lucide/svelte';

  import PageHeader from '$lib/components/layout/PageHeader.svelte';
  import { FormShell } from '$lib/components/ui/form-shell/index.js';
  import { Input } from '$lib/components/ui/input/index.js';
  import { Label } from '$lib/components/ui/label/index.js';
  import { Button } from '$lib/components/ui/button/index.js';
  import { LEAD_STATUSES, LEAD_SOURCES, LEAD_RATINGS, CURRENCY_CODES } from '$lib/constants/filters.js';
  import * as m from '$lib/paraglide/messages';

  /** @type {{ data: any, form: any }} */
  let { data, form } = $props();

  const lead = $derived(data?.lead);
  const initial = $derived(form?.values || {});

  const displayName = $derived(
    [lead?.first_name, lead?.last_name].filter(Boolean).join(' ') ||
    lead?.email ||
    lead?.title ||
    m.leads_detail_fallback_name()
  );

  const statusChoices = LEAD_STATUSES.filter((s) => s.value !== 'ALL');
  const sourceChoices = LEAD_SOURCES.filter((s) => s.value !== 'ALL');
  const ratingChoices = LEAD_RATINGS.filter((r) => r.value !== 'ALL');
  const currencyChoices = CURRENCY_CODES.filter((c) => c.value !== '');

  let submitting = $state(false);

  /** @type {import('@sveltejs/kit').SubmitFunction} */
  function handleSubmit() {
    submitting = true;
    return async ({ result, update }) => {
      submitting = false;
      if (result.type === 'redirect') {
        toast.success(m.leads_toast_updated());
        await update();
      } else if (result.type === 'failure') {
        toast.error(/** @type {any} */ (result.data)?.error || m.leads_toast_update_failed());
        await update({ reset: false });
      }
    };
  }

  function fv(/** @type {string} */ key, /** @type {any} */ fallback) {
    if (initial[key] !== undefined && initial[key] !== null) return initial[key];
    return fallback ?? '';
  }

  /** Normalize status: backend stores "in process", constants use "IN_PROCESS" */
  function normalizeStatus(/** @type {any} */ value) {
    return (value || '').toString().toUpperCase().replace(/\s+/g, '_');
  }

  /** Normalize rating: backend stores lowercase */
  function normalizeRating(/** @type {any} */ value) {
    return (value || '').toString().toUpperCase();
  }
</script>

<svelte:head>
  <title>{m.leads_edit_page_title({ name: displayName })}</title>
</svelte:head>

<PageHeader
  title={m.leads_edit_header({ name: displayName })}
  breadcrumb={[
    { label: m.leads_breadcrumb(), href: '/leads' },
    { label: displayName, href: lead?.id ? `/leads/${lead.id}` : '/leads' },
    { label: m.leads_breadcrumb_edit() }
  ]}
/>

<FormShell errorMessage={form?.error || ''} useEnhance={handleSubmit}>
  {#snippet children()}
    <!-- Section 1: Basics -->
    <section class="flex flex-col gap-3">
      <h3 class="text-[11px] font-semibold uppercase tracking-wider text-[color:var(--text-subtle)]">{m.leads_edit_section_basics()}</h3>

      <div class="flex flex-col gap-1.5">
        <Label for="lead-title">{m.leads_field_title()} <span class="text-[color:var(--red)]">*</span></Label>
        <Input id="lead-title" name="title" required maxlength="200"
               value={fv('title', lead?.title)} placeholder={m.leads_ph_lead_title()} />
      </div>

      <div class="grid grid-cols-[100px_1fr_1fr] gap-3">
        <div class="flex flex-col gap-1.5">
          <Label for="lead-salutation">{m.leads_field_salutation()}</Label>
          <select id="lead-salutation" name="salutation"
                  class="flex h-9 w-full rounded-[var(--r-md)] border border-[color:var(--border)] bg-[color:var(--bg-input)] px-3 text-[13px] text-[color:var(--text)] outline-none hover:border-[color:var(--border-strong)] focus-visible:border-[color:var(--text)] focus-visible:shadow-[0_0_0_3px_var(--focus-ring)]">
            <option value="" selected={!fv('salutation', lead?.salutation)}></option>
            {#each ['Mr.', 'Mrs.', 'Ms.', 'Dr.'] as sal (sal)}
              <option value={sal} selected={sal === fv('salutation', lead?.salutation)}>{sal}</option>
            {/each}
          </select>
        </div>
        <div class="flex flex-col gap-1.5">
          <Label for="lead-first-name">{m.leads_field_first_name()}</Label>
          <Input id="lead-first-name" name="firstName" maxlength="50"
                 value={fv('firstName', lead?.first_name)} />
        </div>
        <div class="flex flex-col gap-1.5">
          <Label for="lead-last-name">{m.leads_field_last_name()}</Label>
          <Input id="lead-last-name" name="lastName" maxlength="50"
                 value={fv('lastName', lead?.last_name)} />
        </div>
      </div>
    </section>

    <!-- Section 2: Contact -->
    <section class="flex flex-col gap-3">
      <h3 class="text-[11px] font-semibold uppercase tracking-wider text-[color:var(--text-subtle)]">{m.leads_edit_section_contact()}</h3>

      <div class="grid grid-cols-2 gap-3">
        <div class="flex flex-col gap-1.5">
          <Label for="lead-email">{m.leads_field_email()}</Label>
          <Input id="lead-email" name="email" type="email" maxlength="254"
                 value={fv('email', lead?.email)} />
        </div>
        <div class="flex flex-col gap-1.5">
          <Label for="lead-phone">{m.leads_field_phone()}</Label>
          <Input id="lead-phone" name="phone" type="tel" maxlength="20"
                 value={fv('phone', lead?.phone)} />
        </div>
      </div>

      <div class="flex flex-col gap-1.5">
        <Label for="lead-job-title">{m.leads_field_job_title()}</Label>
        <Input id="lead-job-title" name="jobTitle" maxlength="100"
               value={fv('jobTitle', lead?.job_title)} />
      </div>
    </section>

    <!-- Section 3: Company -->
    <section class="flex flex-col gap-3">
      <h3 class="text-[11px] font-semibold uppercase tracking-wider text-[color:var(--text-subtle)]">{m.leads_edit_section_company()}</h3>

      <div class="flex flex-col gap-1.5">
        <Label for="lead-company">{m.leads_field_company()}</Label>
        <Input id="lead-company" name="company" maxlength="255"
               value={fv('company', lead?.company_name)} />
      </div>

      <div class="grid grid-cols-2 gap-3">
        <div class="flex flex-col gap-1.5">
          <Label for="lead-website">{m.leads_field_website()}</Label>
          <Input id="lead-website" name="website" type="url" maxlength="255" placeholder="https://"
                 value={fv('website', lead?.website)} />
        </div>
        <div class="flex flex-col gap-1.5">
          <Label for="lead-linkedin">{m.leads_field_linkedin()}</Label>
          <Input id="lead-linkedin" name="linkedinUrl" type="url" maxlength="255" placeholder="https://linkedin.com/in/..."
                 value={fv('linkedinUrl', lead?.linkedin_url)} />
        </div>
      </div>

      <div class="flex flex-col gap-1.5">
        <Label for="lead-industry">{m.leads_field_industry()}</Label>
        <Input id="lead-industry" name="industry" maxlength="100" placeholder={m.leads_ph_industry()}
               value={fv('industry', lead?.industry)} />
      </div>
    </section>

    <!-- Section 4: Classification -->
    <section class="flex flex-col gap-3">
      <h3 class="text-[11px] font-semibold uppercase tracking-wider text-[color:var(--text-subtle)]">{m.leads_edit_section_classification()}</h3>

      <div class="grid grid-cols-3 gap-3">
        <div class="flex flex-col gap-1.5">
          <Label for="lead-status">{m.leads_field_status()}</Label>
          <select id="lead-status" name="status"
                  class="flex h-9 w-full rounded-[var(--r-md)] border border-[color:var(--border)] bg-[color:var(--bg-input)] px-3 text-[13px] text-[color:var(--text)] outline-none hover:border-[color:var(--border-strong)] focus-visible:border-[color:var(--text)] focus-visible:shadow-[0_0_0_3px_var(--focus-ring)]">
            {#each statusChoices as opt (opt.value)}
              <option value={opt.value} selected={opt.value === normalizeStatus(fv('status', lead?.status))}>{opt.label}</option>
            {/each}
          </select>
        </div>
        <div class="flex flex-col gap-1.5">
          <Label for="lead-source">{m.leads_field_source()}</Label>
          <select id="lead-source" name="source"
                  class="flex h-9 w-full rounded-[var(--r-md)] border border-[color:var(--border)] bg-[color:var(--bg-input)] px-3 text-[13px] text-[color:var(--text)] outline-none hover:border-[color:var(--border-strong)] focus-visible:border-[color:var(--text)] focus-visible:shadow-[0_0_0_3px_var(--focus-ring)]">
            <option value="">—</option>
            {#each sourceChoices as opt (opt.value)}
              <option value={opt.value} selected={opt.value === fv('source', lead?.source)}>{opt.label}</option>
            {/each}
          </select>
        </div>
        <div class="flex flex-col gap-1.5">
          <Label for="lead-rating">{m.leads_field_rating()}</Label>
          <select id="lead-rating" name="rating"
                  class="flex h-9 w-full rounded-[var(--r-md)] border border-[color:var(--border)] bg-[color:var(--bg-input)] px-3 text-[13px] text-[color:var(--text)] outline-none hover:border-[color:var(--border-strong)] focus-visible:border-[color:var(--text)] focus-visible:shadow-[0_0_0_3px_var(--focus-ring)]">
            <option value="">—</option>
            {#each ratingChoices as opt (opt.value)}
              <option value={opt.value} selected={opt.value === normalizeRating(fv('rating', lead?.rating))}>{opt.label}</option>
            {/each}
          </select>
        </div>
      </div>
    </section>

    <!-- Section 5: Opportunity -->
    <section class="flex flex-col gap-3">
      <h3 class="text-[11px] font-semibold uppercase tracking-wider text-[color:var(--text-subtle)]">{m.leads_edit_section_opportunity()}</h3>

      <div class="grid grid-cols-[1fr_140px] gap-3">
        <div class="flex flex-col gap-1.5">
          <Label for="lead-opp-amount">{m.leads_field_estimated_value()}</Label>
          <Input id="lead-opp-amount" name="opportunityAmount" type="number" min="0" step="0.01"
                 value={fv('opportunityAmount', lead?.opportunity_amount)} placeholder="0.00" />
        </div>
        <div class="flex flex-col gap-1.5">
          <Label for="lead-currency">{m.leads_field_currency()}</Label>
          <select id="lead-currency" name="currency"
                  class="flex h-9 w-full rounded-[var(--r-md)] border border-[color:var(--border)] bg-[color:var(--bg-input)] px-3 text-[13px] text-[color:var(--text)] outline-none hover:border-[color:var(--border-strong)] focus-visible:border-[color:var(--text)] focus-visible:shadow-[0_0_0_3px_var(--focus-ring)]">
            {#each currencyChoices as c (c.value)}
              <option value={c.value} selected={c.value === fv('currency', lead?.currency || 'USD')}>{c.value}</option>
            {/each}
          </select>
        </div>
      </div>

      <div class="grid grid-cols-2 gap-3">
        <div class="flex flex-col gap-1.5">
          <Label for="lead-probability">{m.leads_field_probability()}</Label>
          <Input id="lead-probability" name="probability" type="number" min="0" max="100" step="1"
                 value={fv('probability', lead?.probability)} placeholder="0–100" />
        </div>
        <div class="flex flex-col gap-1.5">
          <Label for="lead-close-date">{m.leads_field_close_date()}</Label>
          <Input id="lead-close-date" name="closeDate" type="date"
                 value={fv('closeDate', lead?.close_date)} />
        </div>
      </div>
    </section>

    <!-- Section 6: Address -->
    <section class="flex flex-col gap-3">
      <h3 class="text-[11px] font-semibold uppercase tracking-wider text-[color:var(--text-subtle)]">{m.leads_edit_section_address()}</h3>

      <div class="flex flex-col gap-1.5">
        <Label for="lead-address-line">{m.leads_field_street()}</Label>
        <Input id="lead-address-line" name="addressLine" maxlength="255"
               value={fv('addressLine', lead?.address_line)} />
      </div>

      <div class="grid grid-cols-[1fr_120px_140px] gap-3">
        <div class="flex flex-col gap-1.5">
          <Label for="lead-city">{m.leads_field_city()}</Label>
          <Input id="lead-city" name="city" maxlength="100"
                 value={fv('city', lead?.city)} />
        </div>
        <div class="flex flex-col gap-1.5">
          <Label for="lead-state">{m.leads_field_state()}</Label>
          <Input id="lead-state" name="state" maxlength="100"
                 value={fv('state', lead?.state)} />
        </div>
        <div class="flex flex-col gap-1.5">
          <Label for="lead-postcode">{m.leads_field_postcode()}</Label>
          <Input id="lead-postcode" name="postcode" maxlength="20"
                 value={fv('postcode', lead?.postcode)} />
        </div>
      </div>

      <div class="flex flex-col gap-1.5">
        <Label for="lead-country">{m.leads_field_country()}</Label>
        <Input id="lead-country" name="country" maxlength="100"
               value={fv('country', lead?.country)} />
      </div>
    </section>

    <!-- Section 7: Activity -->
    <section class="flex flex-col gap-3">
      <h3 class="text-[11px] font-semibold uppercase tracking-wider text-[color:var(--text-subtle)]">{m.leads_edit_section_activity()}</h3>

      <div class="grid grid-cols-2 gap-3">
        <div class="flex flex-col gap-1.5">
          <Label for="lead-last-contacted">{m.leads_field_last_contacted()}</Label>
          <Input id="lead-last-contacted" name="lastContacted" type="date"
                 value={fv('lastContacted', lead?.last_contacted)} />
        </div>
        <div class="flex flex-col gap-1.5">
          <Label for="lead-next-follow-up">{m.leads_next_follow_up()}</Label>
          <Input id="lead-next-follow-up" name="nextFollowUp" type="date"
                 value={fv('nextFollowUp', lead?.next_follow_up)} />
        </div>
      </div>

      <div class="flex flex-col gap-1.5">
        <Label for="lead-description">{m.leads_field_description()}</Label>
        <textarea id="lead-description" name="description" rows="5"
                  class="flex w-full resize-y rounded-[var(--r-md)] border border-[color:var(--border)] bg-[color:var(--bg-input)] px-3 py-2 text-[13px] text-[color:var(--text)] outline-none hover:border-[color:var(--border-strong)] focus-visible:border-[color:var(--text)] focus-visible:shadow-[0_0_0_3px_var(--focus-ring)]">{fv('description', lead?.description)}</textarea>
      </div>
    </section>
  {/snippet}

  {#snippet actions()}
    <Button type="button" variant="ghost" onclick={() => goto(lead?.id ? `/leads/${lead.id}` : '/leads')}>
      {m.leads_cancel()}
    </Button>
    <Button type="submit" disabled={submitting}>
      {#if submitting}<Loader2 class="mr-1 size-3.5 animate-spin" />{/if}
      {m.leads_save_changes()}
    </Button>
  {/snippet}
</FormShell>
