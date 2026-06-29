<script>
  import { goto, invalidateAll } from '$app/navigation';
  import { enhance } from '$app/forms';
  import { tick } from 'svelte';
  import { toast } from 'svelte-sonner';

  import { Button } from '$lib/components/ui/button';
  import PageHeader from '$lib/components/layout/PageHeader.svelte';
  import { Input } from '$lib/components/ui/input';
  import { Label } from '$lib/components/ui/label';
  import { Textarea } from '$lib/components/ui/textarea';
  import * as Select from '$lib/components/ui/select';
  import * as Card from '$lib/components/ui/card';
  import { Separator } from '$lib/components/ui/separator';
  import { formatCurrency } from '$lib/utils/formatting.js';
  import { CURRENCY_CODES } from '$lib/constants/filters.js';
  import { orgSettings } from '$lib/stores/org.js';
  import {
    Plus,
    Trash2,
    Send,
    Save,
    Eye,
    FileText,
    Building2,
    User,
    Calendar,
    Hash
  } from '@lucide/svelte';
  import * as m from '$lib/paraglide/messages';

  /** @type {{ data: import('./$types').PageData }} */
  let { data } = $props();

  // Get default template for pre-populating notes/terms
  const template = $derived(data.template);

  // Currency options
  const currencyOptions = CURRENCY_CODES.filter((c) => c.value);

  // Payment terms options
  const PAYMENT_TERMS = [
    { value: 'DUE_ON_RECEIPT', label: m.inv_new_terms_due_on_receipt() },
    { value: 'NET_15', label: m.inv_new_terms_net_15() },
    { value: 'NET_30', label: m.inv_new_terms_net_30() },
    { value: 'NET_45', label: m.inv_new_terms_net_45() },
    { value: 'NET_60', label: m.inv_new_terms_net_60() },
    { value: 'CUSTOM', label: m.inv_new_terms_custom() }
  ];

  // Form state
  let invoice = $state({
    invoiceTitle: '',
    status: 'Draft',
    accountId: '',
    contactId: '',
    currency: $orgSettings.default_currency || 'USD',
    paymentTerms: 'NET_30',
    issueDate: new Date().toISOString().split('T')[0],
    dueDate: '',
    // Client details (auto-filled from contact)
    clientName: '',
    clientEmail: '',
    clientPhone: '',
    clientAddressLine: '',
    clientCity: '',
    clientState: '',
    clientPostcode: '',
    clientCountry: '',
    // Notes
    notes: '',
    terms: '',
    // Additional metadata
    billingPeriod: '',
    poNumber: ''
  });

  // Line items
  /** @type {Array<{id: string, name: string, description: string, quantity: number, rate: number, amount: number}>} */
  let lineItems = $state([
    { id: crypto.randomUUID(), name: '', description: '', quantity: 1, rate: 0, amount: 0 }
  ]);

  // Form refs
  let createForm;
  let isSaving = $state(false);

  // Derived: accounts and contacts from data
  const accounts = $derived(data.accounts || []);
  const contacts = $derived(data.contacts || []);

  // Derived: filtered contacts based on selected account
  const filteredContacts = $derived(
    invoice.accountId
      ? contacts.filter((c) => c.accountId === invoice.accountId || !c.accountId)
      : contacts
  );

  // Derived: Calculate totals
  const subtotal = $derived(lineItems.reduce((sum, item) => sum + item.quantity * item.rate, 0));
  let taxRate = $state(0);
  const taxAmount = $derived(subtotal * (taxRate / 100));
  const total = $derived(subtotal + taxAmount);

  // Calculate due date based on payment terms
  function calculateDueDate(issueDate, terms) {
    if (!issueDate) return '';
    const date = new Date(issueDate);
    switch (terms) {
      case 'DUE_ON_RECEIPT':
        return issueDate;
      case 'NET_15':
        date.setDate(date.getDate() + 15);
        break;
      case 'NET_30':
        date.setDate(date.getDate() + 30);
        break;
      case 'NET_45':
        date.setDate(date.getDate() + 45);
        break;
      case 'NET_60':
        date.setDate(date.getDate() + 60);
        break;
      default:
        return '';
    }
    return date.toISOString().split('T')[0];
  }

  // Auto-update due date when issue date or payment terms change
  $effect(() => {
    if (invoice.paymentTerms !== 'CUSTOM') {
      invoice.dueDate = calculateDueDate(invoice.issueDate, invoice.paymentTerms);
    }
  });

  // Pre-populate notes and terms from default template (only on initial mount)
  let templateApplied = $state(false);
  $effect(() => {
    if (!templateApplied && template) {
      if (template.defaultNotes && !invoice.notes) {
        invoice.notes = template.defaultNotes;
      }
      if (template.defaultTerms && !invoice.terms) {
        invoice.terms = template.defaultTerms;
      }
      templateApplied = true;
    }
  });

  // Update line item amount when quantity or rate changes
  function updateLineItemAmount(index) {
    lineItems[index].amount = lineItems[index].quantity * lineItems[index].rate;
  }

  // Add new line item
  function addLineItem() {
    lineItems = [
      ...lineItems,
      { id: crypto.randomUUID(), name: '', description: '', quantity: 1, rate: 0, amount: 0 }
    ];
  }

  // Remove line item
  function removeLineItem(index) {
    if (lineItems.length > 1) {
      lineItems = lineItems.filter((_, i) => i !== index);
    }
  }

  // Handle account selection - auto-fill client info
  function handleAccountChange(accountId) {
    invoice.accountId = accountId;
    const account = accounts.find((a) => a.id === accountId);
    if (account) {
      invoice.clientName = account.name || '';
      // Could also populate address from account if available
    }
  }

  // Handle contact selection - auto-fill client email/phone
  function handleContactChange(contactId) {
    invoice.contactId = contactId;
    const contact = contacts.find((c) => c.id === contactId);
    if (contact) {
      invoice.clientEmail = contact.email || '';
      invoice.clientPhone = contact.phone || '';
      if (!invoice.clientName) {
        invoice.clientName = contact.name || '';
      }
    }
  }

  // Validate line items - at least one with name/description and rate > 0
  function hasValidLineItems() {
    return lineItems.some((item) => (item.name || item.description) && item.rate > 0);
  }

  // Save as draft
  async function saveDraft() {
    if (!invoice.accountId || !invoice.contactId) {
      toast.error(m.inv_new_toast_select_account_contact());
      return;
    }
    if (!hasValidLineItems()) {
      toast.error(m.inv_new_toast_add_line_item());
      return;
    }
    isSaving = true;
    invoice.status = 'Draft';
    await tick();
    createForm.requestSubmit();
  }

  // Send invoice
  async function sendInvoice() {
    if (!invoice.accountId || !invoice.contactId) {
      toast.error(m.inv_new_toast_select_account_contact());
      return;
    }
    if (!hasValidLineItems()) {
      toast.error(m.inv_new_toast_add_line_item());
      return;
    }
    isSaving = true;
    invoice.status = 'Sent';
    await tick();
    createForm.requestSubmit();
  }

</script>

<svelte:head>
  <title>{m.inv_new_page_title()}</title>
</svelte:head>

<!-- Hidden Form -->
<form
  bind:this={createForm}
  method="POST"
  action="?/create"
  class="hidden"
  use:enhance={() => {
    return async ({ result }) => {
      isSaving = false;
      if (result.type === 'success') {
        toast.success(
          invoice.status === 'Sent' ? m.inv_new_toast_created_sent() : m.inv_new_toast_saved_draft()
        );
        goto('/invoices');
      } else if (result.type === 'failure') {
        toast.error(/** @type {string} */ (result.data?.error) || m.inv_new_toast_create_failed());
      }
    };
  }}
>
  <input type="hidden" name="invoiceTitle" value={invoice.invoiceTitle} />
  <input type="hidden" name="status" value={invoice.status} />
  <input type="hidden" name="accountId" value={invoice.accountId} />
  <input type="hidden" name="contactId" value={invoice.contactId} />
  <input type="hidden" name="currency" value={invoice.currency} />
  <input type="hidden" name="paymentTerms" value={invoice.paymentTerms} />
  <input type="hidden" name="issueDate" value={invoice.issueDate} />
  <input type="hidden" name="dueDate" value={invoice.dueDate} />
  <input type="hidden" name="clientName" value={invoice.clientName} />
  <input type="hidden" name="clientEmail" value={invoice.clientEmail} />
  <input type="hidden" name="clientPhone" value={invoice.clientPhone} />
  <input type="hidden" name="clientAddressLine" value={invoice.clientAddressLine} />
  <input type="hidden" name="clientCity" value={invoice.clientCity} />
  <input type="hidden" name="clientState" value={invoice.clientState} />
  <input type="hidden" name="clientPostcode" value={invoice.clientPostcode} />
  <input type="hidden" name="clientCountry" value={invoice.clientCountry} />
  <input type="hidden" name="taxRate" value={taxRate} />
  <input type="hidden" name="notes" value={invoice.notes} />
  <input type="hidden" name="terms" value={invoice.terms} />
  <input type="hidden" name="billingPeriod" value={invoice.billingPeriod} />
  <input type="hidden" name="poNumber" value={invoice.poNumber} />
  <input
    type="hidden"
    name="lineItems"
    value={JSON.stringify(
      lineItems.filter((item) => item.name || item.description || item.rate > 0)
    )}
  />
</form>

<PageHeader
  title={m.inv_new_header_title()}
  subtitle={m.inv_new_header_subtitle()}
  breadcrumb={[
    { label: m.inv_new_breadcrumb_invoices(), href: '/invoices' },
    { label: m.inv_new_breadcrumb_new() }
  ]}
>
  {#snippet actions()}
    <Button variant="outline" onclick={saveDraft} disabled={isSaving}>
      <Save class="mr-2 size-4" />
      {m.inv_new_btn_save_draft()}
    </Button>
    <Button onclick={sendInvoice} disabled={isSaving}>
      <Send class="mr-2 size-4" />
      {m.inv_new_btn_create_invoice()}
    </Button>
  {/snippet}
</PageHeader>

<div class="bg-muted/30 min-h-screen">
  <!-- Invoice Editor -->
  <div class="mx-auto max-w-6xl px-6 py-8">
    <div class="bg-background rounded-lg border shadow-sm">
      <!-- Invoice Header -->
      <div class="border-b p-6">
        <div class="flex items-start justify-between">
          <!-- Invoice Title & Number -->
          <div class="space-y-4">
            <div class="text-primary flex items-center gap-2 text-2xl font-bold">
              <FileText class="size-8" />
              <span>{m.inv_new_invoice_word()}</span>
            </div>
            <div class="space-y-2">
              <div class="flex items-center gap-2">
                <Label class="text-muted-foreground w-24">{m.inv_new_label_invoice_number()}</Label>
                <span class="text-muted-foreground font-medium">{m.inv_new_auto_generated()}</span>
              </div>
              <div class="flex items-center gap-2">
                <Label class="text-muted-foreground w-24">{m.inv_new_label_title()}</Label>
                <Input
                  bind:value={invoice.invoiceTitle}
                  placeholder={m.inv_new_ph_invoice_title()}
                  class="max-w-xs"
                />
              </div>
              <div class="flex items-center gap-2">
                <Label class="text-muted-foreground w-24">{m.inv_new_label_po_number()}</Label>
                <Input
                  bind:value={invoice.poNumber}
                  placeholder={m.inv_new_ph_po_number()}
                  class="max-w-xs"
                />
              </div>
              <div class="flex items-center gap-2">
                <Label class="text-muted-foreground w-24">{m.inv_new_label_billing_period()}</Label>
                <Input
                  bind:value={invoice.billingPeriod}
                  placeholder={m.inv_new_ph_billing_period()}
                  class="max-w-xs"
                />
              </div>
            </div>
          </div>

          <!-- Currency & Dates -->
          <div class="space-y-3 text-right">
            <div class="flex items-center justify-end gap-2">
              <Label class="text-muted-foreground">{m.inv_new_label_currency()}</Label>
              <Select.Root
                type="single"
                value={invoice.currency}
                onValueChange={(v) => (invoice.currency = v)}
              >
                <Select.Trigger class="w-40">
                  {currencyOptions.find((c) => c.value === invoice.currency)?.label ||
                    m.inv_new_select_placeholder()}
                </Select.Trigger>
                <Select.Content>
                  {#each currencyOptions as option}
                    <Select.Item value={option.value}>{option.label}</Select.Item>
                  {/each}
                </Select.Content>
              </Select.Root>
            </div>
            <div class="flex items-center justify-end gap-2">
              <Label class="text-muted-foreground">{m.inv_new_label_issue_date()}</Label>
              <Input type="date" bind:value={invoice.issueDate} class="w-40" />
            </div>
            <div class="flex items-center justify-end gap-2">
              <Label class="text-muted-foreground">{m.inv_new_label_due_date()}</Label>
              <Input type="date" bind:value={invoice.dueDate} class="w-40" />
            </div>
            <div class="flex items-center justify-end gap-2">
              <Label class="text-muted-foreground">{m.inv_new_label_terms()}</Label>
              <Select.Root
                type="single"
                value={invoice.paymentTerms}
                onValueChange={(v) => (invoice.paymentTerms = v)}
              >
                <Select.Trigger class="w-40">
                  {PAYMENT_TERMS.find((t) => t.value === invoice.paymentTerms)?.label ||
                    m.inv_new_select_placeholder()}
                </Select.Trigger>
                <Select.Content>
                  {#each PAYMENT_TERMS as term}
                    <Select.Item value={term.value}>{term.label}</Select.Item>
                  {/each}
                </Select.Content>
              </Select.Root>
            </div>
          </div>
        </div>
      </div>

      <!-- From / To Section -->
      <div class="grid grid-cols-2 gap-8 border-b p-6">
        <!-- Bill From (Account) -->
        <div class="space-y-4">
          <div class="flex items-center gap-2 font-medium">
            <Building2 class="text-muted-foreground size-4" />
            <span>{m.inv_new_bill_from()}</span>
            <span class="text-destructive">*</span>
          </div>
          <Select.Root type="single" value={invoice.accountId} onValueChange={handleAccountChange}>
            <Select.Trigger class="w-full">
              {accounts.find((a) => a.id === invoice.accountId)?.name || m.inv_new_select_account()}
            </Select.Trigger>
            <Select.Content>
              {#each accounts as account}
                <Select.Item value={account.id}>{account.name}</Select.Item>
              {/each}
            </Select.Content>
          </Select.Root>
          {#if invoice.accountId}
            <div class="bg-muted/50 rounded-md p-3 text-sm">
              <p class="font-medium">{invoice.clientName || m.inv_new_account_name()}</p>
              <!-- Account address would go here if available -->
            </div>
          {/if}
        </div>

        <!-- Bill To (Contact) -->
        <div class="space-y-4">
          <div class="flex items-center gap-2 font-medium">
            <User class="text-muted-foreground size-4" />
            <span>{m.inv_new_bill_to()}</span>
            <span class="text-destructive">*</span>
          </div>
          <Select.Root type="single" value={invoice.contactId} onValueChange={handleContactChange}>
            <Select.Trigger class="w-full">
              {contacts.find((c) => c.id === invoice.contactId)?.name || m.inv_new_select_contact()}
            </Select.Trigger>
            <Select.Content>
              {#each filteredContacts as contact}
                <Select.Item value={contact.id}>{contact.name}</Select.Item>
              {/each}
            </Select.Content>
          </Select.Root>
          {#if invoice.contactId}
            <div class="space-y-2">
              <Input bind:value={invoice.clientName} placeholder={m.inv_new_ph_client_name()} />
              <Input bind:value={invoice.clientEmail} placeholder={m.inv_new_ph_email()} type="email" />
              <Input bind:value={invoice.clientPhone} placeholder={m.inv_new_ph_phone()} />
              <Input bind:value={invoice.clientAddressLine} placeholder={m.inv_new_ph_address()} />
              <div class="grid grid-cols-2 gap-2">
                <Input bind:value={invoice.clientCity} placeholder={m.inv_new_ph_city()} />
                <Input bind:value={invoice.clientState} placeholder={m.inv_new_ph_state()} />
              </div>
              <div class="grid grid-cols-2 gap-2">
                <Input bind:value={invoice.clientPostcode} placeholder={m.inv_new_ph_postcode()} />
                <Input bind:value={invoice.clientCountry} placeholder={m.inv_new_ph_country()} />
              </div>
            </div>
          {/if}
        </div>
      </div>

      <!-- Line Items -->
      <div class="p-6">
        <h3 class="mb-4 font-medium">{m.inv_new_line_items_heading()}</h3>
        <div class="rounded-md border">
          <!-- Table Header -->
          <div
            class="bg-muted/50 text-muted-foreground grid grid-cols-12 gap-4 border-b px-4 py-3 text-sm font-medium"
          >
            <div class="col-span-5">{m.inv_new_col_description()}</div>
            <div class="col-span-2 text-right">{m.inv_new_col_quantity()}</div>
            <div class="col-span-2 text-right">{m.inv_new_col_rate()}</div>
            <div class="col-span-2 text-right">{m.inv_new_col_amount()}</div>
            <div class="col-span-1"></div>
          </div>

          <!-- Line Items -->
          {#each lineItems as item, index (item.id)}
            <div class="grid grid-cols-12 items-start gap-4 border-b px-4 py-3 last:border-b-0">
              <div class="col-span-5 space-y-2">
                <Input
                  bind:value={item.name}
                  placeholder={m.inv_new_ph_item_name()}
                  class="border-0 bg-transparent px-0 font-medium focus-visible:ring-0"
                />
                <Input
                  bind:value={item.description}
                  placeholder={m.inv_new_ph_item_description()}
                  class="text-muted-foreground border-0 bg-transparent px-0 text-xs focus-visible:ring-0"
                />
              </div>
              <div class="col-span-2">
                <Input
                  type="number"
                  bind:value={item.quantity}
                  min="0"
                  step="1"
                  class="border-0 bg-transparent px-0 text-right focus-visible:ring-0"
                  oninput={() => updateLineItemAmount(index)}
                />
              </div>
              <div class="col-span-2">
                <Input
                  type="number"
                  bind:value={item.rate}
                  min="0"
                  step="0.01"
                  class="border-0 bg-transparent px-0 text-right focus-visible:ring-0"
                  oninput={() => updateLineItemAmount(index)}
                />
              </div>
              <div class="col-span-2 text-right font-medium">
                {formatCurrency(item.quantity * item.rate, invoice.currency)}
              </div>
              <div class="col-span-1 text-right">
                <Button
                  variant="ghost"
                  size="icon"
                  class="text-muted-foreground hover:text-destructive size-8"
                  onclick={() => removeLineItem(index)}
                  disabled={lineItems.length === 1}
                >
                  <Trash2 class="size-4" />
                </Button>
              </div>
            </div>
          {/each}

          <!-- Add Line Button -->
          <div class="px-4 py-3">
            <Button variant="ghost" size="sm" onclick={addLineItem} class="text-primary">
              <Plus class="mr-2 size-4" />
              {m.inv_new_btn_add_line_item()}
            </Button>
          </div>
        </div>
      </div>

      <!-- Totals -->
      <div class="flex justify-end border-t p-6">
        <div class="w-80 space-y-3">
          <div class="flex justify-between text-sm">
            <span class="text-muted-foreground">{m.inv_new_subtotal()}</span>
            <span class="font-medium">{formatCurrency(subtotal, invoice.currency)}</span>
          </div>
          <div class="flex items-center justify-between text-sm">
            <div class="flex items-center gap-2">
              <span class="text-muted-foreground">{m.inv_new_tax()}</span>
              <Input
                type="number"
                bind:value={taxRate}
                min="0"
                max="100"
                step="0.1"
                class="h-7 w-16 text-right text-xs"
              />
              <span class="text-muted-foreground">%</span>
            </div>
            <span class="font-medium">{formatCurrency(taxAmount, invoice.currency)}</span>
          </div>
          <Separator />
          <div class="flex justify-between text-lg font-semibold">
            <span>{m.inv_new_total()}</span>
            <span class="text-primary">{formatCurrency(total, invoice.currency)}</span>
          </div>
        </div>
      </div>

      <!-- Notes & Terms -->
      <div class="grid grid-cols-2 gap-8 border-t p-6">
        <div class="space-y-2">
          <Label class="text-sm font-medium">{m.inv_new_notes_label()}</Label>
          <Textarea
            bind:value={invoice.notes}
            placeholder={m.inv_new_ph_notes()}
            rows={4}
          />
        </div>
        <div class="space-y-2">
          <Label class="text-sm font-medium">{m.inv_new_terms_label()}</Label>
          <Textarea
            bind:value={invoice.terms}
            placeholder={m.inv_new_ph_terms()}
            rows={4}
          />
        </div>
      </div>
    </div>
  </div>
</div>
