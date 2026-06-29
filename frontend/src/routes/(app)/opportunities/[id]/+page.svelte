<script>
  import { goto } from '$app/navigation';
  import {
    Pencil,
    Mail,
    Phone,
    MoreHorizontal,
    Paperclip,
    MessageSquare,
    Calendar
  } from '@lucide/svelte';
  import { PageHeader } from '$lib/components/layout';
  import { StageStepper } from '$lib/components/ui/stage-stepper';
  import { Timeline, TimelineItem } from '$lib/components/ui/timeline';
  import { SectionCard } from '$lib/components/ui/section-card/index.js';
  import CustomFieldsPanel from '$lib/components/custom-fields/CustomFieldsPanel.svelte';
  import * as Tabs from '$lib/components/ui/tabs/index.js';
  import { Button } from '$lib/components/ui/button/index.js';
  import { Badge } from '$lib/components/ui/badge/index.js';
  import { formatCurrency, formatDate, formatRelativeDate, getNameInitials } from '$lib/utils/formatting.js';
  import { OPPORTUNITY_STAGES } from '$lib/constants/filters.js';
  import * as m from '$lib/paraglide/messages';

  /** @type {{ data: { opportunity: any, comments: any[], attachments: any[], contacts: any[], users: any[], commentPermission: boolean, customFieldDefinitions: any[], customFieldValues: Record<string, any> } }} */
  let { data } = $props();

  const opp = $derived(data.opportunity || {});
  const comments = $derived(data.comments || []);
  const attachments = $derived(data.attachments || []);
  const contacts = $derived(data.contacts || []);
  const customFieldDefinitions = $derived(data.customFieldDefinitions || []);
  const customFieldValues = $derived(data.customFieldValues || {});

  let tab = $state('overview');

  // Build the 6 stepper cells from OPPORTUNITY_STAGES (skipping the 'ALL' filter sentinel)
  const stepperStages = $derived(
    OPPORTUNITY_STAGES.filter((s) => s.value !== 'ALL').map((s) => ({
      value: s.value,
      label: s.label
    }))
  );

  // Timeline items: comments + attachments + created event, sorted DESC by timestamp.
  const timelineItems = $derived.by(() => {
    /** @type {Array<{ id: string, ts: string, kind: 'comment' | 'attachment' | 'created', payload: any }>} */
    const items = [];
    for (const c of comments) {
      items.push({ id: `comment-${c.id}`, ts: c.commented_on || c.commented_on_arrow || '', kind: 'comment', payload: c });
    }
    for (const a of attachments) {
      items.push({ id: `attachment-${a.id}`, ts: a.created_on || a.created_at || '', kind: 'attachment', payload: a });
    }
    if (opp?.created_at || opp?.created_on) {
      items.push({ id: `created-${opp.id}`, ts: opp.created_at || opp.created_on, kind: 'created', payload: opp });
    }
    return items.sort((a, b) => new Date(b.ts).getTime() - new Date(a.ts).getTime());
  });
</script>

<svelte:head>
  <title>{opp?.name ? `${opp.name} · BottleCRM` : m.opp_detail_title()}</title>
</svelte:head>

<PageHeader
  title={opp?.name || m.opp_header_label()}
  breadcrumb={[
    { label: m.opp_heading(), href: '/opportunities' },
    { label: opp?.name || '—' }
  ]}
>
  {#snippet meta()}
    <div class="flex flex-wrap items-center gap-3 text-[12px] leading-none text-[color:var(--text-subtle)]">
      {#if opp?.created_at || opp?.created_on}
        <span>{m.opp_created_at({ date: formatRelativeDate(opp.created_at || opp.created_on) })}</span>
      {/if}
      {#if opp?.account?.name}
        <span>·</span>
        <a href={`/accounts`} class="hover:text-[color:var(--text-muted)]">{opp.account.name}</a>
      {/if}
      {#if opp?.assigned_to?.[0]}
        <span>·</span>
        <span class="flex items-center gap-1.5">
          <span class="flex size-4 items-center justify-center rounded-full bg-[color:var(--bg-elevated)] text-[9px] font-medium text-[color:var(--text-muted)]">
            {getNameInitials(opp.assigned_to[0].user_details?.email || '?', '')}
          </span>
          {opp.assigned_to[0].user_details?.email || m.opp_unassigned()}
        </span>
      {/if}
    </div>
  {/snippet}

  {#snippet amount()}
    {#if opp?.amount != null}
      <span class="text-[28px] font-bold leading-none tabular-nums text-[color:var(--text)]">
        {formatCurrency(opp.amount, opp.currency || 'USD')}
      </span>
      {#if opp?.probability != null}
        <span class="text-[11px] leading-none text-[color:var(--text-subtle)]">
          {m.opp_probability_pct({ value: opp.probability })}
        </span>
      {/if}
    {/if}
  {/snippet}

  {#snippet actions()}
    <div class="flex items-center gap-1.5">
      <Button variant="ghost" size="icon" aria-label={m.opp_action_email()}><Mail class="size-4" /></Button>
      <Button variant="ghost" size="icon" aria-label={m.opp_action_call()}><Phone class="size-4" /></Button>
      <Button variant="ghost" size="icon" aria-label={m.opp_action_more()}><MoreHorizontal class="size-4" /></Button>
      <Button variant="outline" size="sm" onclick={() => opp?.id && goto(`/opportunities/${opp.id}/edit`)}>
        <Pencil class="mr-1.5 size-3.5" /> {m.opp_edit()}
      </Button>
    </div>
  {/snippet}
</PageHeader>

<!-- Stage stepper -->
<div class="px-7 pb-3 md:px-8">
  <StageStepper stages={stepperStages} current={opp?.stage || ''} />
</div>

<!-- Tabs -->
<Tabs.Root bind:value={tab} class="px-7 md:px-8">
  <Tabs.List class="">
    <Tabs.Trigger class="" value="overview">{m.opp_tab_overview()}</Tabs.Trigger>
    <Tabs.Trigger class="" value="activity">
      {m.opp_tab_activity()}
      <span class="ml-1.5 inline-flex h-4 min-w-[16px] items-center justify-center rounded-full bg-[color:var(--bg-elevated)] px-1 text-[10px] tabular-nums text-[color:var(--text-subtle)]">
        {timelineItems.length}
      </span>
    </Tabs.Trigger>
    <Tabs.Trigger class="" value="files">
      {m.opp_tab_files()}
      <span class="ml-1.5 inline-flex h-4 min-w-[16px] items-center justify-center rounded-full bg-[color:var(--bg-elevated)] px-1 text-[10px] tabular-nums text-[color:var(--text-subtle)]">
        {attachments.length}
      </span>
    </Tabs.Trigger>
  </Tabs.List>

  <Tabs.Content class="" value="overview">
    <div class="grid grid-cols-1 gap-6 pt-4 pb-8 lg:grid-cols-[1fr_320px]">
      <!-- Main column -->
      <div class="flex flex-col gap-6">
        <!-- About card -->
        <SectionCard title={m.opp_card_about()}>
            {#if opp?.description}
              <p class="text-[13px] leading-[1.6] text-[color:var(--text-muted)]">{opp.description}</p>
            {:else}
              <p class="text-[12px] italic text-[color:var(--text-subtle)]">{m.opp_no_description()}</p>
            {/if}
          </SectionCard>

        {#if customFieldDefinitions.length > 0}
          <CustomFieldsPanel
            target="Opportunity"
            definitions={customFieldDefinitions}
            values={customFieldValues}
            title={m.opp_custom_fields()}
          />
        {/if}

        <!-- Activity timeline card -->
        <SectionCard title={m.opp_card_activity()} class="px-4 py-2">
            <Timeline isEmpty={timelineItems.length === 0}>
              {#each timelineItems as item (item.id)}
                {#if item.kind === 'comment'}
                  <TimelineItem
                    variant="violet"
                    time={item.ts ? formatRelativeDate(item.ts) : ''}
                    quote={item.payload.comment || ''}
                  >
                    {#snippet icon()}<MessageSquare class="size-3.5" />{/snippet}
                    {#snippet text()}
                      <strong>{item.payload.commented_by_user || m.opp_someone()}</strong> {m.opp_commented()}
                    {/snippet}
                  </TimelineItem>
                {:else if item.kind === 'attachment'}
                  <TimelineItem
                    time={item.ts ? formatRelativeDate(item.ts) : ''}
                  >
                    {#snippet icon()}<Paperclip class="size-3.5" />{/snippet}
                    {#snippet text()}
                      <strong>{item.payload.created_by_user || m.opp_someone()}</strong> {m.opp_uploaded()}
                      <strong>{item.payload.file_name || m.opp_a_file()}</strong>
                    {/snippet}
                  </TimelineItem>
                {:else}
                  <TimelineItem
                    variant="success"
                    time={item.ts ? formatRelativeDate(item.ts) : ''}
                  >
                    {#snippet icon()}<Calendar class="size-3.5" />{/snippet}
                    {#snippet text()}
                      {m.opp_created_event()}
                    {/snippet}
                  </TimelineItem>
                {/if}
              {/each}
            </Timeline>
          </SectionCard>
      </div>

      <!-- Right rail -->
      <div class="flex flex-col gap-6">
        <SectionCard title={m.opp_details()}>
            <dl class="grid grid-cols-1 gap-y-3 text-[12px]">
              <div class="flex items-baseline justify-between gap-3">
                <dt class="text-[color:var(--text-subtle)]">{m.opp_col_account()}</dt>
                <dd class="truncate text-right font-medium text-[color:var(--text)]">{opp?.account?.name || '—'}</dd>
              </div>
              <div class="flex items-baseline justify-between gap-3">
                <dt class="text-[color:var(--text-subtle)]">{m.opp_col_stage()}</dt>
                <dd class="truncate text-right text-[color:var(--text-muted)]">
                  {OPPORTUNITY_STAGES.find((s) => s.value === opp?.stage)?.label || opp?.stage || '—'}
                </dd>
              </div>
              <div class="flex items-baseline justify-between gap-3">
                <dt class="text-[color:var(--text-subtle)]">{m.opp_col_close_date()}</dt>
                <dd class="text-right text-[color:var(--text-muted)]">{opp?.closed_on ? formatDate(opp.closed_on) : '—'}</dd>
              </div>
              <div class="flex items-baseline justify-between gap-3">
                <dt class="text-[color:var(--text-subtle)]">{m.opp_col_probability()}</dt>
                <dd class="text-right tabular-nums text-[color:var(--text-muted)]">{opp?.probability != null ? `${opp.probability}%` : '—'}</dd>
              </div>
              <div class="flex items-baseline justify-between gap-3">
                <dt class="text-[color:var(--text-subtle)]">{m.opp_source()}</dt>
                <dd class="truncate text-right text-[color:var(--text-muted)]">{opp?.lead_source || '—'}</dd>
              </div>
            </dl>
          </SectionCard>

        <SectionCard title={m.opp_field_contacts()}>
            {#if contacts.length === 0}
              <p class="text-[12px] italic text-[color:var(--text-subtle)]">{m.opp_no_contacts_linked()}</p>
            {:else}
              <ul class="flex flex-col gap-2">
                {#each contacts as ct (ct.id)}
                  <li class="flex items-center gap-2 text-[12px]">
                    <span class="flex size-6 items-center justify-center rounded-full bg-[color:var(--bg-elevated)] text-[10px] font-medium text-[color:var(--text-muted)]">
                      {getNameInitials(ct.first_name || ct.email || '?', ct.last_name || '')}
                    </span>
                    <span class="truncate text-[color:var(--text)]">{`${ct.first_name || ''} ${ct.last_name || ''}`.trim() || ct.email || m.opp_contact_fallback()}</span>
                  </li>
                {/each}
              </ul>
            {/if}
          </SectionCard>

        <SectionCard title={m.opp_field_tags()}>
            {#if (opp?.tags || []).length === 0}
              <p class="text-[12px] italic text-[color:var(--text-subtle)]">{m.opp_no_tags()}</p>
            {:else}
              <div class="flex flex-wrap gap-1.5">
                {#each opp.tags as tag, i (tag.id ?? tag.slug ?? tag.name ?? i)}
                  <Badge variant="secondary" class="bg-[color:var(--bg-elevated)] text-[color:var(--text-muted)]">
                    {tag.name}
                  </Badge>
                {/each}
              </div>
            {/if}
          </SectionCard>
      </div>
    </div>
  </Tabs.Content>

  <Tabs.Content class="" value="activity">
    <div class="pt-4 pb-8">
      <SectionCard title={m.opp_all_activity()} class="px-4 py-2">
          <Timeline isEmpty={timelineItems.length === 0}>
            {#each timelineItems as item (item.id)}
              {#if item.kind === 'comment'}
                <TimelineItem variant="violet" time={item.ts ? formatRelativeDate(item.ts) : ''} quote={item.payload.comment || ''}>
                  {#snippet icon()}<MessageSquare class="size-3.5" />{/snippet}
                  {#snippet text()}<strong>{item.payload.commented_by_user || m.opp_someone()}</strong> {m.opp_commented()}{/snippet}
                </TimelineItem>
              {:else if item.kind === 'attachment'}
                <TimelineItem time={item.ts ? formatRelativeDate(item.ts) : ''}>
                  {#snippet icon()}<Paperclip class="size-3.5" />{/snippet}
                  {#snippet text()}<strong>{item.payload.created_by_user || m.opp_someone()}</strong> {m.opp_uploaded()} <strong>{item.payload.file_name || m.opp_a_file()}</strong>{/snippet}
                </TimelineItem>
              {:else}
                <TimelineItem variant="success" time={item.ts ? formatRelativeDate(item.ts) : ''}>
                  {#snippet icon()}<Calendar class="size-3.5" />{/snippet}
                  {#snippet text()}{m.opp_created_event()}{/snippet}
                </TimelineItem>
              {/if}
            {/each}
          </Timeline>
        </SectionCard>
    </div>
  </Tabs.Content>

  <Tabs.Content class="" value="files">
    <div class="pt-4 pb-8">
      <SectionCard title={m.opp_tab_files()}>
          {#if attachments.length === 0}
            <p class="text-[12px] italic text-[color:var(--text-subtle)]">{m.opp_no_files()}</p>
          {:else}
            <ul class="flex flex-col divide-y divide-[color:var(--border-faint)]">
              {#each attachments as a (a.id)}
                <li class="flex items-center gap-3 py-2.5 text-[12px]">
                  <Paperclip class="size-3.5 shrink-0 text-[color:var(--text-subtle)]" />
                  <span class="flex-1 truncate text-[color:var(--text)]">{a.file_name || m.opp_file_fallback()}</span>
                  <span class="text-[11px] text-[color:var(--text-subtle)]">{a.created_on ? formatRelativeDate(a.created_on) : ''}</span>
                </li>
              {/each}
            </ul>
          {/if}
        </SectionCard>
    </div>
  </Tabs.Content>
</Tabs.Root>
