<script>
  import { enhance } from '$app/forms';
  import { toast } from 'svelte-sonner';
  import { Button } from '$lib/components/ui/button/index.js';
  import { SectionCard } from '$lib/components/ui/section-card/index.js';
  import { Badge } from '$lib/components/ui/badge/index.js';
  import * as Dialog from '$lib/components/ui/dialog/index.js';
  import { Input } from '$lib/components/ui/input/index.js';
  import { Label } from '$lib/components/ui/label/index.js';
  import { Separator } from '$lib/components/ui/separator/index.js';
  import { PageHeader } from '$lib/components/layout';
  import { Cloud, ExternalLink, Trash2, Download, Key } from '@lucide/svelte';
  import * as m from '$lib/paraglide/messages';

  /** @type {{ data: any, form: any }} */
  let { data, form } = $props();

  let sfStatus = $derived(data.sfStatus || { connected: false });
  let isConnecting = $state(false);
  let isDisconnecting = $state(false);
  let disconnectDialogOpen = $state(false);

  // Show toast for form results
  $effect(() => {
    if (form?.connected) toast.success(m.setb_sf_toast_connected());
    if (form?.disconnected) toast.success(m.setb_sf_toast_disconnected());
    if (form?.credentialError) toast.error(form.credentialError);
  });

  /**
   * Format a date string for display
   * @param {string} dateStr
   */
  function formatDate(dateStr) {
    if (!dateStr) return m.setb_sf_unknown();
    try {
      return new Date(dateStr).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      });
    } catch {
      return dateStr;
    }
  }
</script>

<svelte:head>
  <title>{m.setb_sf_page_title()}</title>
</svelte:head>

<PageHeader title={m.setb_sf_header_title()} subtitle={m.setb_sf_header_subtitle()} />

<div class="mx-auto max-w-3xl space-y-6 p-6 md:p-8">
  {#if sfStatus.connected}
    <!-- ============================================================ -->
    <!-- CONNECTED -->
    <!-- ============================================================ -->
    <SectionCard>
      {#snippet title()}
        <div class="flex items-center gap-3">
          <div
            class="flex size-10 items-center justify-center rounded-lg bg-blue-100 dark:bg-blue-950"
          >
            <Cloud class="size-5 text-blue-600 dark:text-blue-400" />
          </div>
          <div>
            <h3 class="text-[16px] font-medium leading-[1.3] text-[color:var(--text-primary)]">
              {m.setb_sf_connection_title()}
            </h3>
            <p class="text-[12px] text-[color:var(--text-muted)]">
              {m.setb_sf_connection_subtitle()}
            </p>
          </div>
        </div>
      {/snippet}
      {#snippet actions()}
        <Badge
          class="border-emerald-200 bg-emerald-100 text-emerald-700 dark:border-emerald-800 dark:bg-emerald-950 dark:text-emerald-400"
        >
          {m.setb_sf_connected_badge()}
        </Badge>
      {/snippet}
        <div class="space-y-4">
          <div class="bg-muted/50 rounded-lg p-4">
            <dl class="grid gap-3 sm:grid-cols-2">
              {#if sfStatus.connection?.instance_url}
                <div>
                  <dt class="text-muted-foreground text-sm font-medium">{m.setb_sf_instance_url()}</dt>
                  <dd class="text-foreground mt-1 text-sm">
                    <a
                      href={sfStatus.connection.instance_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      class="inline-flex items-center gap-1 text-blue-600 hover:underline dark:text-blue-400"
                    >
                      {sfStatus.connection.instance_url}
                      <ExternalLink class="size-3" />
                    </a>
                  </dd>
                </div>
              {/if}
              {#if sfStatus.connection?.connected_by_email}
                <div>
                  <dt class="text-muted-foreground text-sm font-medium">{m.setb_sf_connected_by()}</dt>
                  <dd class="text-foreground mt-1 text-sm">{sfStatus.connection.connected_by_email}</dd>
                </div>
              {/if}
              {#if sfStatus.connection?.created_at}
                <div>
                  <dt class="text-muted-foreground text-sm font-medium">{m.setb_sf_connected_on()}</dt>
                  <dd class="text-foreground mt-1 text-sm">{formatDate(sfStatus.connection.created_at)}</dd>
                </div>
              {/if}
            </dl>
          </div>

          <Separator />

          <div class="flex items-center justify-between">
            <Button variant="outline" href="/settings/salesforce/import" class="gap-2">
              <Download class="size-4" />
              {m.setb_sf_import_data()}
            </Button>
            <Button
              variant="outline"
              class="text-destructive hover:bg-destructive/10 gap-2"
              onclick={() => (disconnectDialogOpen = true)}
              type="button"
            >
              <Trash2 class="size-4" />
              {m.setb_sf_disconnect()}
            </Button>
          </div>
        </div>
    </SectionCard>
  {:else}
    <!-- ============================================================ -->
    <!-- NOT CONNECTED - Setup + Credential Form -->
    <!-- ============================================================ -->
    <SectionCard>
      {#snippet title()}
        <div class="flex w-full flex-col items-center text-center">
          <div
            class="mb-4 flex size-16 items-center justify-center rounded-full bg-blue-100 dark:bg-blue-950"
          >
            <Key class="size-8 text-blue-600 dark:text-blue-400" />
          </div>
          <h3 class="text-xl font-medium leading-[1.3] text-[color:var(--text-primary)]">
            {m.setb_sf_connect_title()}
          </h3>
          <p class="mx-auto mt-1 max-w-md text-[13px] text-[color:var(--text-muted)]">
            {m.setb_sf_connect_desc()}
          </p>
        </div>
      {/snippet}
        <div class="space-y-6">
          <!-- Setup instructions -->
          <div class="bg-muted/50 rounded-lg p-4">
            <h4 class="text-foreground mb-3 text-sm font-medium">{m.setb_sf_how_to_title()}</h4>
            <ol class="text-muted-foreground space-y-2 text-sm">
              <li class="flex gap-2">
                <span class="text-foreground shrink-0 font-medium">1.</span>
                <span>{m.setb_sf_step1_a()}<strong class="text-foreground">{m.setb_sf_step1_b()}</strong></span>
              </li>
              <li class="flex gap-2">
                <span class="text-foreground shrink-0 font-medium">2.</span>
                <span>{m.setb_sf_step2_a()}<strong class="text-foreground">{m.setb_sf_step2_b()}</strong> &rarr; <strong class="text-foreground">{m.setb_sf_step2_c()}</strong></span>
              </li>
              <li class="flex gap-2">
                <span class="text-foreground shrink-0 font-medium">3.</span>
                <span>{m.setb_sf_step3_a()}<strong class="text-foreground">{m.setb_sf_step3_b()}</strong>{m.setb_sf_step3_c()}<code class="bg-muted rounded px-1 text-xs">https://login.salesforce.com/services/oauth2/success</code></span>
              </li>
              <li class="flex gap-2">
                <span class="text-foreground shrink-0 font-medium">4.</span>
                <span>{m.setb_sf_step4_a()}<code class="bg-muted rounded px-1 text-xs">api</code>, <code class="bg-muted rounded px-1 text-xs">refresh_token</code></span>
              </li>
              <li class="flex gap-2">
                <span class="text-foreground shrink-0 font-medium">5.</span>
                <span>{m.setb_sf_step5_a()}<strong class="text-foreground">{m.setb_sf_step5_b()}</strong></span>
              </li>
              <li class="flex gap-2">
                <span class="text-foreground shrink-0 font-medium">6.</span>
                <span>{m.setb_sf_step6_a()}<strong class="text-foreground">{m.setb_sf_step6_b()}</strong>{m.setb_sf_step6_c()}</span>
              </li>
              <li class="flex gap-2">
                <span class="text-foreground shrink-0 font-medium">7.</span>
                <span>{m.setb_sf_step7_a()}<strong class="text-foreground">{m.setb_sf_step7_b()}</strong>{m.setb_sf_step7_c()}<strong class="text-foreground">{m.setb_sf_step7_d()}</strong>{m.setb_sf_step7_e()}</span>
              </li>
            </ol>
          </div>

          <Separator />

          <!-- Credential form - saves + connects in one step -->
          <form method="POST" action="?/saveCredentials" use:enhance={() => {
            isConnecting = true;
            return async ({ update }) => {
              isConnecting = false;
              await update();
            };
          }}>
            <div class="space-y-4">
              <div class="space-y-2">
                <Label for="login_url">{m.setb_sf_my_domain_url()}</Label>
                <Input
                  id="login_url"
                  name="login_url"
                  type="url"
                  placeholder="https://yourcompany.my.salesforce.com"
                  required
                  autocomplete="off"
                />
                <p class="text-muted-foreground text-xs">
                  {m.setb_sf_my_domain_help()}<code class="bg-muted rounded px-1">https://yourcompany.my.salesforce.com</code>
                </p>
              </div>
              <div class="space-y-2">
                <Label for="client_id">{m.setb_sf_client_id()}</Label>
                <Input
                  id="client_id"
                  name="client_id"
                  type="text"
                  placeholder="3MVG9..."
                  required
                  autocomplete="off"
                />
              </div>
              <div class="space-y-2">
                <Label for="client_secret">{m.setb_sf_client_secret()}</Label>
                <Input
                  id="client_secret"
                  name="client_secret"
                  type="password"
                  placeholder={m.setb_sf_client_secret_placeholder()}
                  required
                  autocomplete="off"
                />
              </div>
              <Button
                type="submit"
                disabled={isConnecting}
                class="w-full gap-2 border-0 bg-[var(--color-primary-default)] text-white hover:bg-[var(--color-primary-hover)]"
              >
                <Cloud class="size-4" />
                {isConnecting ? m.setb_sf_connecting() : m.setb_sf_connect_button()}
              </Button>
            </div>
          </form>
        </div>
    </SectionCard>

    <SectionCard title={m.setb_sf_what_imported()}>
        <ul class="text-muted-foreground space-y-2 text-sm">
          <li class="flex items-start gap-2">
            <span class="mt-1.5 size-1.5 shrink-0 rounded-full bg-blue-500"></span>
            <span
              ><strong class="text-foreground">{m.setb_sf_obj_accounts()}</strong> - {m.setb_sf_obj_accounts_desc()}</span
            >
          </li>
          <li class="flex items-start gap-2">
            <span class="mt-1.5 size-1.5 shrink-0 rounded-full bg-blue-500"></span>
            <span
              ><strong class="text-foreground">{m.setb_sf_obj_contacts()}</strong> - {m.setb_sf_obj_contacts_desc()}</span
            >
          </li>
          <li class="flex items-start gap-2">
            <span class="mt-1.5 size-1.5 shrink-0 rounded-full bg-blue-500"></span>
            <span
              ><strong class="text-foreground">{m.setb_sf_obj_opportunities()}</strong> - {m.setb_sf_obj_opportunities_desc()}</span
            >
          </li>
          <li class="flex items-start gap-2">
            <span class="mt-1.5 size-1.5 shrink-0 rounded-full bg-blue-500"></span>
            <span><strong class="text-foreground">{m.setb_sf_obj_products()}</strong> - {m.setb_sf_obj_products_desc()}</span>
          </li>
          <li class="flex items-start gap-2">
            <span class="mt-1.5 size-1.5 shrink-0 rounded-full bg-blue-500"></span>
            <span><strong class="text-foreground">{m.setb_sf_obj_orders()}</strong> - {m.setb_sf_obj_orders_desc()}</span>
          </li>
          <li class="flex items-start gap-2">
            <span class="mt-1.5 size-1.5 shrink-0 rounded-full bg-blue-500"></span>
            <span><strong class="text-foreground">{m.setb_sf_obj_quotes()}</strong> - {m.setb_sf_obj_quotes_desc()}</span
            >
          </li>
        </ul>
    </SectionCard>
  {/if}
</div>

<!-- Disconnect Confirmation Dialog -->
<Dialog.Root bind:open={disconnectDialogOpen}>
  <Dialog.Content class="sm:max-w-md">
    <Dialog.Header>
      <Dialog.Title>{m.setb_sf_disconnect_dialog_title()}</Dialog.Title>
      <Dialog.Description>
        {m.setb_sf_disconnect_dialog_desc()}
      </Dialog.Description>
    </Dialog.Header>
    <form method="POST" action="?/disconnect" use:enhance={() => {
      isDisconnecting = true;
      return async ({ update }) => {
        isDisconnecting = false;
        disconnectDialogOpen = false;
        await update();
      };
    }}>
      <div class="flex justify-end gap-2 pt-4">
        <Button variant="outline" type="button" onclick={() => (disconnectDialogOpen = false)}>{m.setb_cancel()}</Button>
        <Button variant="destructive" type="submit" disabled={isDisconnecting}>
          {isDisconnecting ? m.setb_sf_disconnecting() : m.setb_sf_disconnect()}
        </Button>
      </div>
    </form>
  </Dialog.Content>
</Dialog.Root>
