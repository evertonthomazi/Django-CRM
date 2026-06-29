<script>
  import { enhance } from '$app/forms';
  import { invalidateAll } from '$app/navigation';
  import { toast } from 'svelte-sonner';
  import { Plus, Mail, Trash2, Copy, Save, AlertTriangle } from '@lucide/svelte';
  import { PageHeader } from '$lib/components/layout';
  import { Button } from '$lib/components/ui/button/index.js';
  import { Input } from '$lib/components/ui/input/index.js';
  import { Label } from '$lib/components/ui/label/index.js';
  import * as Dialog from '$lib/components/ui/dialog/index.js';
  import * as m from '$lib/paraglide/messages';

  /** @type {{ data: any, form: any }} */
  let { data, form } = $props();

  const priorities = $derived(data.priorities || []);
  const ticketTypes = $derived(data.ticketTypes || []);
  const mailboxes = $derived(data.mailboxes || []);
  const profiles = $derived(data.profiles || []);
  const origin = $derived(data.origin || '');

  let dialogOpen = $state(false);
  let dialogAddress = $state('');
  let dialogPriority = $state('Normal');
  let dialogTicketType = $state('');
  let dialogAssigneeId = $state('');

  function openCreate() {
    dialogAddress = '';
    dialogPriority = 'Normal';
    dialogTicketType = '';
    dialogAssigneeId = '';
    dialogOpen = true;
  }

  /** @param {string} mailboxId */
  function webhookUrl(mailboxId) {
    return `${origin}/api/cases/inbound/${mailboxId}/`;
  }

  /** @param {string} value */
  async function copyToClipboard(value) {
    try {
      await navigator.clipboard.writeText(value);
      toast.success(m.setb_ie_toast_copied());
    } catch {
      toast.error(m.setb_ie_toast_copy_failed());
    }
  }

  $effect(() => {
    if (form?.success) {
      toast.success(m.setb_ie_toast_mailbox_saved());
      dialogOpen = false;
      invalidateAll();
    } else if (form?.error) {
      const msg = typeof form.error === 'string' ? form.error : JSON.stringify(form.error);
      toast.error(msg);
    }
  });
</script>

<svelte:head>
  <title>{m.setb_ie_page_title()}</title>
</svelte:head>

<PageHeader
  title={m.setb_ie_header_title()}
  subtitle={m.setb_ie_header_subtitle()}
>
  {#snippet actions()}
    <Button onclick={openCreate} class="gap-2">
      <Plus class="h-4 w-4" />
      {m.setb_ie_new_mailbox()}
    </Button>
  {/snippet}
</PageHeader>

<div class="flex-1 p-4 md:p-6 lg:p-8">
  <div class="mx-auto max-w-4xl space-y-6">
    <section
      class="rounded-lg border border-amber-200 bg-amber-50 p-4 text-sm text-amber-900 dark:border-amber-900/40 dark:bg-amber-900/20 dark:text-amber-200"
    >
      <div class="flex gap-2">
        <AlertTriangle class="h-4 w-4 flex-shrink-0" />
        <div>
          <p class="font-medium">{m.setb_ie_ses_required()}</p>
          <p>
            {m.setb_ie_ses_body_1()}<strong>{m.setb_ie_ses_action()}</strong>{m.setb_ie_ses_body_2()}<code>SubscriptionConfirmation</code>{m.setb_ie_ses_body_3()}
          </p>
        </div>
      </div>
    </section>

    {#if mailboxes.length === 0}
      <section
        class="rounded-lg border border-[var(--border-default)] bg-[var(--surface-default)] p-8 text-center text-sm text-[var(--text-secondary)]"
      >
        <Mail class="mx-auto mb-3 h-10 w-10 text-[var(--text-tertiary)]" />
        <p>{m.setb_ie_empty_title()}</p>
        <p class="mt-1">{m.setb_ie_empty_hint_1()}<strong>{m.setb_ie_new_mailbox()}</strong>{m.setb_ie_empty_hint_2()}</p>
      </section>
    {:else}
      <ul class="space-y-3">
        {#each mailboxes as mailbox (mailbox.id)}
          <li
            class="rounded-lg border border-[var(--border-default)] bg-[var(--surface-default)] p-4"
          >
            <form
              method="POST"
              action="?/update"
              use:enhance={() => async ({ update }) => {
                await update();
              }}
              class="space-y-3"
            >
              <input type="hidden" name="id" value={mailbox.id} />

              <header class="flex items-center justify-between gap-2">
                <div class="flex items-center gap-2">
                  <Mail class="h-4 w-4 text-[var(--text-secondary)]" />
                  <span class="font-medium text-[var(--text-primary)]">
                    {mailbox.address}
                  </span>
                  <span
                    class="rounded-full bg-[var(--surface-muted)] px-2 py-0.5 text-xs uppercase text-[var(--text-secondary)]"
                  >
                    {mailbox.provider}
                  </span>
                  {#if !mailbox.is_active}
                    <span class="rounded-full bg-slate-200 px-2 py-0.5 text-xs text-slate-700 dark:bg-slate-700 dark:text-slate-200">
                      {m.setb_ie_inactive()}
                    </span>
                  {/if}
                </div>
                <div class="flex items-center gap-1">
                  <Button type="submit" size="sm" class="gap-1">
                    <Save class="h-3.5 w-3.5" />
                    {m.setb_save()}
                  </Button>
                </div>
              </header>

              <div class="grid grid-cols-1 gap-3 text-xs sm:grid-cols-2">
                <div class="space-y-1">
                  <Label class="text-xs">{m.setb_ie_webhook_url()}</Label>
                  <div class="flex items-center gap-1">
                    <code class="flex-1 truncate rounded bg-[var(--surface-muted)] px-2 py-1 text-[11px]">
                      {webhookUrl(mailbox.id)}
                    </code>
                    <Button
                      type="button"
                      variant="ghost"
                      size="sm"
                      onclick={() => copyToClipboard(webhookUrl(mailbox.id))}
                      title={m.setb_ie_copy_url()}
                    >
                      <Copy class="h-3.5 w-3.5" />
                    </Button>
                  </div>
                </div>
                <div class="space-y-1">
                  <Label class="text-xs">{m.setb_ie_webhook_secret()}</Label>
                  <div class="flex items-center gap-1">
                    <code class="flex-1 truncate rounded bg-[var(--surface-muted)] px-2 py-1 text-[11px]">
                      {mailbox.webhook_secret}
                    </code>
                    <Button
                      type="button"
                      variant="ghost"
                      size="sm"
                      onclick={() => copyToClipboard(mailbox.webhook_secret)}
                      title={m.setb_ie_copy_secret()}
                    >
                      <Copy class="h-3.5 w-3.5" />
                    </Button>
                  </div>
                </div>

                <div class="space-y-1">
                  <Label class="text-xs">{m.setb_ie_default_priority()}</Label>
                  <select
                    name="default_priority"
                    value={mailbox.default_priority}
                    class="w-full rounded-md border border-[var(--border-default)] bg-[var(--surface-default)] px-3 py-2 text-sm"
                  >
                    {#each priorities as p (p)}
                      <option value={p}>{p}</option>
                    {/each}
                  </select>
                </div>

                <div class="space-y-1">
                  <Label class="text-xs">{m.setb_ie_default_ticket_type()}</Label>
                  <select
                    name="default_case_type"
                    value={mailbox.default_case_type || ''}
                    class="w-full rounded-md border border-[var(--border-default)] bg-[var(--surface-default)] px-3 py-2 text-sm"
                  >
                    {#each ticketTypes as t (t)}
                      <option value={t}>{t || m.setb_ie_opt_none()}</option>
                    {/each}
                  </select>
                </div>

                <div class="space-y-1 sm:col-span-2">
                  <Label class="text-xs">{m.setb_ie_default_assignee()}</Label>
                  <select
                    name="default_assignee_id"
                    value={mailbox.default_assignee?.id || ''}
                    class="w-full rounded-md border border-[var(--border-default)] bg-[var(--surface-default)] px-3 py-2 text-sm"
                  >
                    <option value="">{m.setb_ie_opt_unassigned()}</option>
                    {#each profiles as p (p.id)}
                      <option value={p.id}>{p.name}</option>
                    {/each}
                  </select>
                </div>

                <input
                  type="hidden"
                  name="address"
                  value={mailbox.address}
                />
                <input type="hidden" name="provider" value={mailbox.provider} />
                <input
                  type="hidden"
                  name="is_active"
                  value={mailbox.is_active === false ? 'false' : 'true'}
                />
              </div>
            </form>

            <div class="mt-3 flex justify-end border-t border-[var(--border-default)] pt-3">
              <form method="POST" action="?/delete" use:enhance class="inline">
                <input type="hidden" name="id" value={mailbox.id} />
                <Button
                  type="submit"
                  variant="outline"
                  size="sm"
                  class="gap-1 text-[var(--color-danger-default)]"
                >
                  <Trash2 class="h-3.5 w-3.5" />
                  {m.setb_ie_delete_mailbox()}
                </Button>
              </form>
            </div>
          </li>
        {/each}
      </ul>
    {/if}
  </div>
</div>

<Dialog.Root bind:open={dialogOpen}>
  <Dialog.Content class="sm:max-w-md">
    <Dialog.Header>
      <Dialog.Title>{m.setb_ie_dialog_title()}</Dialog.Title>
      <Dialog.Description>
        {m.setb_ie_dialog_desc()}
      </Dialog.Description>
    </Dialog.Header>

    <form
      method="POST"
      action="?/create"
      use:enhance={() => async ({ update }) => {
        await update();
      }}
      class="space-y-4"
    >
      <input type="hidden" name="provider" value="ses" />
      <input type="hidden" name="is_active" value="true" />

      <div class="space-y-1.5">
        <Label for="address">{m.setb_ie_email_address()}</Label>
        <Input
          id="address"
          name="address"
          type="email"
          required
          placeholder="support@your-domain.com"
          bind:value={dialogAddress}
        />
        <p class="text-xs text-[var(--text-secondary)]">
          {m.setb_ie_email_address_help()}
        </p>
      </div>

      <div class="space-y-1.5">
        <Label for="default_priority">{m.setb_ie_default_priority()}</Label>
        <select
          id="default_priority"
          name="default_priority"
          bind:value={dialogPriority}
          class="w-full rounded-md border border-[var(--border-default)] bg-[var(--surface-default)] px-3 py-2 text-sm"
        >
          {#each priorities as p (p)}
            <option value={p}>{p}</option>
          {/each}
        </select>
      </div>

      <div class="space-y-1.5">
        <Label for="default_case_type">{m.setb_ie_default_ticket_type()}</Label>
        <select
          id="default_case_type"
          name="default_case_type"
          bind:value={dialogTicketType}
          class="w-full rounded-md border border-[var(--border-default)] bg-[var(--surface-default)] px-3 py-2 text-sm"
        >
          {#each ticketTypes as t (t)}
            <option value={t}>{t || m.setb_ie_opt_none()}</option>
          {/each}
        </select>
      </div>

      <div class="space-y-1.5">
        <Label for="default_assignee_id">{m.setb_ie_default_assignee()}</Label>
        <select
          id="default_assignee_id"
          name="default_assignee_id"
          bind:value={dialogAssigneeId}
          class="w-full rounded-md border border-[var(--border-default)] bg-[var(--surface-default)] px-3 py-2 text-sm"
        >
          <option value="">{m.setb_ie_opt_unassigned()}</option>
          {#each profiles as p (p.id)}
            <option value={p.id}>{p.name}</option>
          {/each}
        </select>
      </div>

      <Dialog.Footer>
        <Button type="button" variant="outline" onclick={() => (dialogOpen = false)}>
          {m.setb_cancel()}
        </Button>
        <Button type="submit">{m.setb_create()}</Button>
      </Dialog.Footer>
    </form>
  </Dialog.Content>
</Dialog.Root>
