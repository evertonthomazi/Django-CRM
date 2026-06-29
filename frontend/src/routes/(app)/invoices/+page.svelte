<script>
  import { page } from '$app/stores';
  import { goto } from '$app/navigation';

  import { PageHeader, FilterStrip, ViewTabs, FilterPill } from '$lib/components/layout';
  import { CrmTable } from '$lib/components/ui/crm-table';
  import { SearchInput, DateRangeFilter, SelectFilter } from '$lib/components/ui/filter';
  import { Pagination } from '$lib/components/ui/pagination';
  import { Button } from '$lib/components/ui/button';
  import * as DropdownMenu from '$lib/components/ui/dropdown-menu';
  import { InvoiceFromTimeEntriesDialog } from '$lib/components/invoices';
  import { formatCurrency, formatDate } from '$lib/utils/formatting.js';
  import { Plus, Columns3, Clock } from '@lucide/svelte';
  import * as m from '$lib/paraglide/messages';

  let fromTimeEntriesOpen = $state(false);

  /** @type {{ data: import('./$types').PageData }} */
  let { data } = $props();

  // Invoice status options - using design system tokens
  const INVOICE_STATUSES = [
    {
      value: 'Draft',
      label: m.inv_status_draft(),
      color: 'bg-[var(--surface-sunken)] text-[var(--text-secondary)]'
    },
    {
      value: 'Sent',
      label: m.inv_status_sent(),
      color:
        'bg-[var(--stage-contacted-bg)] text-[var(--stage-contacted)] dark:bg-[var(--stage-contacted)]/15'
    },
    {
      value: 'Viewed',
      label: m.inv_status_viewed(),
      color:
        'bg-[var(--stage-qualified-bg)] text-[var(--stage-qualified)] dark:bg-[var(--stage-qualified)]/15'
    },
    {
      value: 'Partially_Paid',
      label: m.inv_status_partially_paid(),
      color:
        'bg-[var(--stage-negotiation-bg)] text-[var(--stage-negotiation)] dark:bg-[var(--stage-negotiation)]/15'
    },
    {
      value: 'Paid',
      label: m.inv_status_paid(),
      color:
        'bg-[var(--color-success-light)] text-[var(--color-success-default)] dark:bg-[var(--color-success-default)]/15'
    },
    {
      value: 'Overdue',
      label: m.inv_status_overdue(),
      color:
        'bg-[var(--color-negative-light)] text-[var(--color-negative-default)] dark:bg-[var(--color-negative-default)]/15'
    },
    {
      value: 'Cancelled',
      label: m.inv_status_cancelled(),
      color: 'bg-[var(--surface-sunken)] text-[var(--text-tertiary)]'
    }
  ];

  /**
   * @typedef {'text' | 'email' | 'number' | 'date' | 'select' | 'checkbox' | 'relation'} ColumnType
   * @typedef {{ key: string, label: string, type?: ColumnType, width?: string, editable?: boolean, canHide?: boolean, getValue?: (row: any) => any, emptyText?: string, relationIcon?: string, options?: Array<{value: string, label: string, color: string}> }} ColumnDef
   */

  /** @type {ColumnDef[]} */
  const columns = [
    {
      key: 'invoiceNumber',
      label: m.inv_col_invoice_number(),
      type: 'text',
      width: 'w-28',
      editable: false,
      canHide: false
    },
    {
      key: 'clientName',
      label: m.inv_col_client(),
      type: 'text',
      width: 'w-40',
      editable: false,
      canHide: false
    },
    {
      key: 'account',
      label: m.inv_col_account(),
      type: 'relation',
      width: 'w-36',
      relationIcon: 'building',
      canHide: true,
      getValue: (row) => row.account?.name
    },
    {
      key: 'status',
      label: m.inv_col_status(),
      type: 'select',
      width: 'w-28',
      options: INVOICE_STATUSES,
      canHide: true,
      getValue: (row) => row.status
    },
    {
      key: 'issueDate',
      label: m.inv_col_issue_date(),
      type: 'date',
      width: 'w-28',
      canHide: true,
      getValue: (row) => row.issueDate
    },
    {
      key: 'dueDate',
      label: m.inv_col_due_date(),
      type: 'date',
      width: 'w-28',
      canHide: true,
      getValue: (row) => row.dueDate
    },
    {
      key: 'totalAmount',
      label: m.inv_col_total(),
      type: 'number',
      width: 'w-28',
      canHide: false
    },
    {
      key: 'amountDue',
      label: m.inv_col_amount_due(),
      type: 'number',
      width: 'w-28',
      canHide: true
    }
  ];

  // Default visible columns
  const DEFAULT_VISIBLE_COLUMNS = [
    'invoiceNumber',
    'clientName',
    'status',
    'issueDate',
    'dueDate',
    'totalAmount'
  ];

  // Status chip filter definitions
  const STATUS_CHIPS = [
    { key: 'ALL', label: m.inv_chip_all() },
    { key: 'OPEN', label: m.inv_chip_open(), statuses: ['Draft', 'Sent', 'Viewed'] },
    { key: 'PAID', label: m.inv_chip_paid(), statuses: ['Paid', 'Partially_Paid'] },
    { key: 'OVERDUE', label: m.inv_chip_overdue(), statuses: ['Overdue'] },
    { key: 'CANCELLED', label: m.inv_chip_cancelled(), statuses: ['Cancelled'] }
  ];

  // State
  let visibleColumns = $state([...DEFAULT_VISIBLE_COLUMNS]);
  let statusChipFilter = $state('ALL');

  // Derived values
  const filters = $derived(data.filters);
  const pagination = $derived(data.pagination);
  const allInvoices = $derived(data.invoices);

  // Filter invoices by chip selection (client-side filtering)
  const invoices = $derived.by(() => {
    if (statusChipFilter === 'ALL') {
      return allInvoices;
    }
    const chip = STATUS_CHIPS.find((c) => c.key === statusChipFilter);
    if (!chip?.statuses) return allInvoices;
    return allInvoices.filter((inv) => chip.statuses.includes(inv.status));
  });

  // Count invoices per chip category
  const chipCounts = $derived.by(() => {
    const counts = { ALL: allInvoices.length };
    STATUS_CHIPS.forEach((chip) => {
      if (chip.statuses) {
        counts[chip.key] = allInvoices.filter((inv) => chip.statuses.includes(inv.status)).length;
      }
    });
    return counts;
  });

  // Count active filters
  const activeFiltersCount = $derived.by(() => {
    let count = 0;
    if (filters.search) count++;
    if (filters.status) count++;
    if (filters.account) count++;
    if (filters.issue_date_gte || filters.issue_date_lte) count++;
    if (filters.due_date_gte || filters.due_date_lte) count++;
    return count;
  });

  // Filter handlers
  async function updateFilters(newFilters) {
    const url = new URL($page.url);

    // Clear existing filter params
    [
      'search',
      'status',
      'account',
      'contact',
      'assigned_to',
      'issue_date_gte',
      'issue_date_lte',
      'due_date_gte',
      'due_date_lte'
    ].forEach((key) => url.searchParams.delete(key));

    // Set new params
    Object.entries(newFilters).forEach(([key, value]) => {
      if (Array.isArray(value)) {
        value.forEach((v) => url.searchParams.append(key, v));
      } else if (value) {
        url.searchParams.set(key, value);
      }
    });

    // Reset to page 1 when filters change
    url.searchParams.set('page', '1');

    await goto(url.toString(), { replaceState: true, noScroll: true, invalidateAll: true });
  }

  async function clearFilters() {
    await updateFilters({});
  }

  // Pagination handlers
  async function handlePageChange(newPage) {
    const url = new URL($page.url);
    url.searchParams.set('page', newPage.toString());
    await goto(url.toString(), { replaceState: true, noScroll: true, invalidateAll: true });
  }

  async function handleLimitChange(newLimit) {
    const url = new URL($page.url);
    url.searchParams.set('limit', newLimit.toString());
    url.searchParams.set('page', '1');
    await goto(url.toString(), { replaceState: true, noScroll: true, invalidateAll: true });
  }

  // Row click - navigate to invoice detail
  function handleRowClick(invoice) {
    goto(`/invoices/${invoice.id}`);
  }

  // Create new invoice - navigate to new page
  function createNewInvoice() {
    goto('/invoices/new');
  }

  // Status badge color
  function getStatusColor(status) {
    const statusObj = INVOICE_STATUSES.find((s) => s.value === status);
    return statusObj?.color || 'bg-gray-100 text-gray-700';
  }

  // Column visibility
  function loadColumnConfig() {
    if (typeof window !== 'undefined') {
      const saved = localStorage.getItem('invoices-column-config');
      if (saved) {
        try {
          visibleColumns = JSON.parse(saved);
        } catch (e) {
          visibleColumns = [...DEFAULT_VISIBLE_COLUMNS];
        }
      }
    }
  }

  function saveColumnConfig() {
    if (typeof window !== 'undefined') {
      localStorage.setItem('invoices-column-config', JSON.stringify(visibleColumns));
    }
  }

  function toggleColumn(key) {
    const column = columns.find((c) => c.key === key);
    if (column && !column.canHide) return;

    if (visibleColumns.includes(key)) {
      visibleColumns = visibleColumns.filter((k) => k !== key);
    } else {
      visibleColumns = [...visibleColumns, key];
    }
    saveColumnConfig();
  }

  // Load column config on mount
  $effect(() => {
    loadColumnConfig();
  });
</script>

<svelte:head>
  <title>{m.inv_page_title()}</title>
</svelte:head>

<!-- Page Content -->
<div class="flex flex-col">
  <!-- Header -->
  <PageHeader
    title={m.inv_heading()}
    subtitle={m.inv_subtitle_count({ shown: invoices.length, total: pagination.total })}
  >
    {#snippet actions()}
      <div class="flex items-center gap-2">
        <!-- Status Filter Chips -->
        <div class="flex gap-1">
          {#each STATUS_CHIPS as chip}
            <button
              type="button"
              onclick={() => (statusChipFilter = chip.key)}
              class="inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-sm font-medium transition-colors {statusChipFilter ===
              chip.key
                ? 'bg-[var(--color-primary-default)] text-white'
                : 'bg-[var(--surface-sunken)] text-[var(--text-secondary)] hover:bg-[var(--surface-raised)]'}"
            >
              {chip.label}
              <span
                class="rounded-full px-1.5 py-0.5 text-xs {statusChipFilter === chip.key
                  ? 'bg-[var(--color-primary-dark)] text-white/90'
                  : 'bg-[var(--border-default)] text-[var(--text-tertiary)]'}"
              >
                {chipCounts[chip.key] || 0}
              </span>
            </button>
          {/each}
        </div>

        <div class="bg-border mx-1 h-6 w-px"></div>

        <!-- Column Visibility -->
        <DropdownMenu.Root>
          <DropdownMenu.Trigger>
            {#snippet child({ props })}
              <Button {...props} variant="outline" size="sm" class="gap-2">
                <Columns3 class="size-4" />
                {m.inv_btn_columns()}
              </Button>
            {/snippet}
          </DropdownMenu.Trigger>
          <DropdownMenu.Content align="end" class="w-48">
            {#each columns as column}
              <DropdownMenu.CheckboxItem
                class=""
                checked={visibleColumns.includes(column.key)}
                disabled={!column.canHide}
                onCheckedChange={() => toggleColumn(column.key)}
              >
                {column.label}
              </DropdownMenu.CheckboxItem>
            {/each}
          </DropdownMenu.Content>
        </DropdownMenu.Root>

        <Button
          variant="outline"
          onclick={() => (fromTimeEntriesOpen = true)}
          class="gap-2"
        >
          <Clock class="size-4" />
          {m.inv_btn_from_time_entries()}
        </Button>

        <!-- New Invoice -->
        <Button onclick={createNewInvoice} class="gap-2">
          <Plus class="size-4" />
          {m.inv_btn_new_invoice()}
        </Button>
      </div>
    {/snippet}
    {#snippet tabs()}
      <ViewTabs
        views={[{ id: 'all', label: m.inv_tab_all(), count: pagination.total }]}
        active="all"
      />
    {/snippet}
  </PageHeader>

  <InvoiceFromTimeEntriesDialog bind:open={fromTimeEntriesOpen} />

  <!-- Filter Strip -->
  <FilterStrip>
    <SearchInput
      value={filters.search}
      placeholder={m.inv_search_placeholder()}
      onchange={(value) => updateFilters({ ...filters, search: value })}
    />

    <SelectFilter
      label={m.inv_col_status()}
      value={filters.status}
      options={INVOICE_STATUSES}
      onchange={(value) => updateFilters({ ...filters, status: value })}
    />

    <DateRangeFilter
      label={m.inv_col_issue_date()}
      startDate={filters.issue_date_gte}
      endDate={filters.issue_date_lte}
      onchange={(start, end) =>
        updateFilters({ ...filters, issue_date_gte: start, issue_date_lte: end })}
    />

    <DateRangeFilter
      label={m.inv_col_due_date()}
      startDate={filters.due_date_gte}
      endDate={filters.due_date_lte}
      onchange={(start, end) =>
        updateFilters({ ...filters, due_date_gte: start, due_date_lte: end })}
    />
    {#if activeFiltersCount > 0}
      <FilterPill label={m.inv_filter_clear_all()} dashed onclick={clearFilters} />
    {/if}
    {#snippet meta()}
      <span>{m.inv_subtitle_count({ shown: invoices.length, total: pagination.total })}</span>
    {/snippet}
  </FilterStrip>

  <!-- Invoice Table -->
  <CrmTable data={invoices} {columns} bind:visibleColumns onRowClick={handleRowClick}>
    {#snippet emptyState()}
      <div class="flex flex-col items-center justify-center py-16 text-center">
        <div
          class="mb-4 flex size-16 items-center justify-center rounded-[var(--radius-xl)] bg-[var(--surface-sunken)]"
        >
          <span class="text-4xl">📄</span>
        </div>
        <h3 class="text-lg font-medium text-[var(--text-primary)]">{m.inv_empty_title()}</h3>
        <p class="mb-4 text-sm text-[var(--text-secondary)]">
          {m.inv_empty_subtitle()}
        </p>
        <Button onclick={createNewInvoice} class="gap-2">
          <Plus class="size-4" />
          {m.inv_btn_create_invoice()}
        </Button>
      </div>
    {/snippet}
    {#snippet cellContent(row, column)}
      {#if column.key === 'status'}
        <span
          class="inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium {getStatusColor(
            row.status
          )}"
        >
          {INVOICE_STATUSES.find((s) => s.value === row.status)?.label ??
            row.status.replace('_', ' ')}
        </span>
      {:else if column.key === 'issueDate' || column.key === 'dueDate'}
        {row[column.key] ? formatDate(row[column.key]) : '-'}
      {:else if column.key === 'totalAmount' || column.key === 'amountDue'}
        <span
          class={column.key === 'amountDue' && parseFloat(row.amountDue || 0) > 0
            ? 'font-medium text-[var(--color-primary-default)]'
            : ''}
        >
          {formatCurrency(row[column.key], row.currency)}
        </span>
      {:else if column.key === 'account' || column.key === 'contact'}
        {row[column.key]?.name || '-'}
      {:else}
        {row[column.key] || '-'}
      {/if}
    {/snippet}
  </CrmTable>

  <!-- Pagination -->
  {#if invoices.length > 0}
    <Pagination
      page={pagination.page}
      limit={pagination.limit}
      total={pagination.total}
      limitOptions={[10, 25, 50, 100]}
      onPageChange={handlePageChange}
      onLimitChange={handleLimitChange}
    />
  {/if}
</div>

