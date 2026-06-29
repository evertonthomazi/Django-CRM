<script>
  import { enhance } from '$app/forms';
  import { invalidateAll } from '$app/navigation';
  import { page } from '$app/stores';
  import { tick, onMount, untrack } from 'svelte';
  import { toast } from 'svelte-sonner';
  import {
    Plus,
    Eye,
    Upload,
    User,
    Mail,
    Phone,
    Building2,
    Briefcase,
    MapPin,
    FileText,
    PhoneOff,
    Calendar,
    Tag
  } from '@lucide/svelte';
  import { LinkedinIcon as Linkedin } from '$lib/components/icons';
  import { PageHeader, FilterStrip, ViewTabs, FilterPill } from '$lib/components/layout';
  import { CrmDrawer } from '$lib/components/ui/crm-drawer';
  import { CustomFieldsPanel } from '$lib/components/custom-fields';
  import { CommentSection } from '$lib/components/ui/comment-section';
  import ContactImportDrawer from '$lib/components/contacts/ContactImportDrawer.svelte';
  import { getCurrentUser } from '$lib/api.js';
  import { Button } from '$lib/components/ui/button/index.js';
  import * as DropdownMenu from '$lib/components/ui/dropdown-menu/index.js';
  import { CrmTable } from '$lib/components/ui/crm-table';
  import { SearchInput, DateRangeFilter, TagFilter } from '$lib/components/ui/filter';
  import { Pagination } from '$lib/components/ui/pagination';
  import { formatRelativeDate, formatPhone, getNameInitials } from '$lib/utils/formatting.js';
  import { goto } from '$app/navigation';
  import { COUNTRIES } from '$lib/constants/countries.js';
  import { browser } from '$app/environment';
  import * as m from '$lib/paraglide/messages';

  // Column visibility configuration
  const STORAGE_KEY = 'contacts-column-config';

  /**
   * @typedef {'text' | 'email' | 'number' | 'date' | 'select' | 'checkbox' | 'relation'} ColumnType
   * @typedef {{ key: string, label: string, type?: ColumnType, width?: string, editable?: boolean, canHide?: boolean, getValue?: (row: any) => any, emptyText?: string, relationIcon?: string }} ColumnDef
   */

  /** @type {ColumnDef[]} */
  const columns = [
    {
      key: 'name',
      label: m.contacts_col_contact(),
      type: 'text',
      width: 'w-48',
      editable: false,
      canHide: false,
      getValue: (row) => `${row.firstName || ''} ${row.lastName || ''}`.trim(),
      emptyText: m.contacts_unnamed()
    },
    {
      key: 'organization',
      label: m.contacts_col_company(),
      type: 'text',
      width: 'w-40',
      emptyText: ''
    },
    { key: 'title', label: m.contacts_col_title(), type: 'text', width: 'w-36', emptyText: '' },
    { key: 'email', label: m.contacts_col_email(), type: 'email', width: 'w-52', emptyText: '' },
    { key: 'phone', label: m.contacts_col_phone(), type: 'text', width: 'w-36', emptyText: '' },
    {
      key: 'createdAt',
      label: m.contacts_col_created(),
      type: 'date',
      width: 'w-32',
      editable: false
    },
    // Hidden by default
    {
      key: 'owner',
      label: m.contacts_col_owner(),
      type: 'relation',
      width: 'w-36',
      relationIcon: 'user',
      canHide: true,
      getValue: (row) => row.owner?.name || row.owner?.email,
      emptyText: ''
    }
  ];

  // Default visible columns (excludes owner)
  const DEFAULT_VISIBLE_COLUMNS = ['name', 'organization', 'title', 'email', 'phone', 'createdAt'];

  // Country options for drawer
  const countryOptions = COUNTRIES.map((c) => ({ value: c.code, label: c.name }));

  /** @type {{ data: import('./$types').PageData }} */
  let { data } = $props();

  // Lazy-loaded dropdown options (fetched when drawer opens)
  let loadedOwners = $state(/** @type {any[]} */ ([]));
  let loadedTags = $state(/** @type {any[]} */ ([]));
  let dropdownOptionsLoaded = $state(false);
  let dropdownOptionsLoading = $state(false);

  // CSV bulk-import drawer
  let importOpen = $state(false);

  // Account from URL param (for quick action from account page)
  let accountFromUrl = $state(false);
  let accountName = $state('');
  let accountId = $state('');

  // Server-provided accounts for quick action lookup
  const accounts = $derived(data.accounts || []);

  // Use lazy-loaded data
  const allTags = $derived(loadedTags);

  /**
   * Fetch dropdown options for the drawer (lazy load)
   */
  async function loadDropdownOptions() {
    if (!browser || dropdownOptionsLoaded || dropdownOptionsLoading) return;

    dropdownOptionsLoading = true;
    try {
      // Dynamic import to avoid SSR fetch warning
      const { apiRequest } = await import('$lib/api.js');
      const [ownersResponse, tagsResponse] = await Promise.all([
        apiRequest('/users/'),
        apiRequest('/tags/').catch(() => ({ tags: [] }))
      ]);

      // Transform owners
      const activeUsers = ownersResponse.active_users?.active_users || [];
      loadedOwners = activeUsers.map((/** @type {any} */ user) => ({
        id: user.id,
        name: user.user_details?.email || user.email,
        email: user.user_details?.email || user.email
      }));

      // Transform tags
      loadedTags = (tagsResponse.tags || tagsResponse || []).map((/** @type {any} */ tag) => ({
        id: tag.id,
        name: tag.name
      }));

      dropdownOptionsLoaded = true;
    } catch (err) {
      console.error('Failed to load dropdown options:', err);
    } finally {
      dropdownOptionsLoading = false;
    }
  }

  /**
   * Lookup account name from server-provided accounts list
   * @param {string} id
   */
  function fetchAccountName(id) {
    const account = accounts.find((a) => a.id === id);
    if (account) {
      accountName = account.name;
    } else {
      accountName = m.contacts_unknown_account();
    }
  }

  /**
   * Clear URL params for accountId and action
   */
  function clearUrlParams() {
    const url = new URL($page.url);
    url.searchParams.delete('action');
    url.searchParams.delete('accountId');
    goto(url.pathname, { replaceState: true, invalidateAll: true });
    accountFromUrl = false;
    accountName = '';
    accountId = '';
  }

  // Drawer column definitions for CrmDrawer (derived to include allTags and account field)
  const drawerColumns = $derived([
    // Show account field as readonly when coming from account page
    ...(accountFromUrl
      ? [
          {
            key: 'accountDisplay',
            label: m.contacts_field_account(),
            type: 'readonly',
            icon: Building2,
            getValue: () => accountName || m.contacts_loading()
          }
        ]
      : []),
    {
      key: 'firstName',
      label: m.contacts_field_first_name(),
      type: 'text',
      icon: User,
      placeholder: m.contacts_ph_first_name()
    },
    {
      key: 'lastName',
      label: m.contacts_field_last_name(),
      type: 'text',
      placeholder: m.contacts_ph_last_name()
    },
    {
      key: 'email',
      label: m.contacts_field_email(),
      type: 'email',
      icon: Mail,
      placeholder: m.contacts_ph_email()
    },
    {
      key: 'phone',
      label: m.contacts_field_phone(),
      type: 'text',
      icon: Phone,
      placeholder: m.contacts_ph_phone()
    },
    {
      key: 'organization',
      label: m.contacts_field_company(),
      type: 'text',
      icon: Building2,
      placeholder: m.contacts_ph_company()
    },
    {
      key: 'title',
      label: m.contacts_field_job_title(),
      type: 'text',
      icon: Briefcase,
      placeholder: m.contacts_ph_job_title()
    },
    {
      key: 'department',
      label: m.contacts_field_department(),
      type: 'text',
      placeholder: m.contacts_ph_department()
    },
    {
      key: 'doNotCall',
      label: m.contacts_field_do_not_call(),
      type: 'checkbox',
      icon: PhoneOff
    },
    {
      key: 'linkedInUrl',
      label: m.contacts_field_linkedin(),
      type: 'text',
      icon: Linkedin,
      placeholder: m.contacts_ph_linkedin()
    },
    {
      key: 'addressLine',
      label: m.contacts_field_address(),
      type: 'text',
      icon: MapPin,
      placeholder: m.contacts_ph_address()
    },
    { key: 'city', label: m.contacts_field_city(), type: 'text', placeholder: m.contacts_ph_city() },
    {
      key: 'state',
      label: m.contacts_field_state(),
      type: 'text',
      placeholder: m.contacts_ph_state()
    },
    {
      key: 'postcode',
      label: m.contacts_field_postal_code(),
      type: 'text',
      placeholder: m.contacts_ph_postal_code()
    },
    {
      key: 'country',
      label: m.contacts_field_country(),
      type: 'select',
      options: countryOptions,
      placeholder: m.contacts_ph_country()
    },
    {
      key: 'tags',
      label: m.contacts_field_tags(),
      type: 'multiselect',
      icon: Tag,
      options: allTags.map((/** @type {any} */ t) => ({ id: t.id, name: t.name })),
      emptyText: m.contacts_no_tags()
    },
    {
      key: 'description',
      label: m.contacts_field_notes(),
      type: 'textarea',
      icon: FileText,
      placeholder: m.contacts_ph_notes()
    }
  ]);

  // Column visibility state - use defaults (excludes owner)
  let visibleColumns = $state([...DEFAULT_VISIBLE_COLUMNS]);
  let currentUser = $state(null);

  // Load column visibility from localStorage
  onMount(() => {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (saved) {
      try {
        visibleColumns = JSON.parse(saved);
      } catch (e) {
        console.error('Failed to parse saved columns:', e);
      }
    }
    currentUser = getCurrentUser();
  });

  // Save column visibility when changed
  $effect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(visibleColumns));
  });

  /**
   * @param {string} key
   */
  function toggleColumn(key) {
    const col = columns.find((c) => c.key === key);
    if (col?.canHide === false) return;

    if (visibleColumns.includes(key)) {
      visibleColumns = visibleColumns.filter((k) => k !== key);
    } else {
      visibleColumns = [...visibleColumns, key];
    }
  }

  // Computed values from data (contacts and owners)
  const contacts = $derived(data.contacts || []);
  const pagination = $derived(data.pagination || { page: 1, limit: 10, total: 0, totalPages: 0 });
  const owners = $derived(loadedOwners);

  // Read the URL synchronously at init so deep links (?view=ID / ?action=create)
  // prime the drawer state on the first frame instead of waiting for a $effect tick.
  const initialUrlParams = $page.url.searchParams;
  const initialViewId = initialUrlParams.get('view');
  const initialAction = initialUrlParams.get('action');
  const initialAccountId = initialUrlParams.get('accountId');
  const initialContact = initialViewId
    ? untrack(
        () =>
          (data.contacts || []).find(
            (/** @type {any} */ c) => c.id === initialViewId
          ) || null
      )
    : null;

  // If we're entering create mode pre-filled from an account, mirror what the
  // $effect URL sync would normally do — but synchronously, so the first paint
  // already shows the read-only Account row.
  if (initialAction === 'create' && initialAccountId) {
    accountId = initialAccountId;
    accountFromUrl = true;
    const acct = untrack(() =>
      (data.accounts || []).find(
        (/** @type {any} */ a) => a.id === initialAccountId
      )
    );
    accountName = acct ? acct.name : m.contacts_unknown_account();
  }

  // Drawer state (simplified - single drawer)
  let drawerOpen = $state(initialAction === 'create' || !!initialContact);

  // Load dropdown options when drawer opens (lazy load)
  $effect(() => {
    if (drawerOpen && !dropdownOptionsLoaded) {
      loadDropdownOptions();
    }
  });
  /** @type {'view' | 'create'} */
  let drawerMode = $state(initialAction === 'create' ? 'create' : 'view');
  /** @type {any} */
  let selectedContact = $state(initialContact);
  let drawerLoading = $state(false);
  let isSubmitting = $state(false);

  // Empty contact template for create mode
  const emptyContact = {
    firstName: '',
    lastName: '',
    email: '',
    phone: '',
    organization: '',
    title: '',
    department: '',
    doNotCall: false,
    linkedInUrl: '',
    addressLine: '',
    city: '',
    state: '',
    postcode: '',
    country: '',
    description: '',
    tags: /** @type {string[]} */ ([])
  };

  // Drawer form data - mutable copy for editing
  let drawerFormData = $state({ ...emptyContact });

  // Reset form data when contact changes or drawer opens
  $effect(() => {
    if (drawerOpen) {
      if (drawerMode === 'create') {
        drawerFormData = { ...emptyContact };
      } else if (selectedContact) {
        drawerFormData = {
          ...selectedContact,
          // Extract tag IDs from tag objects
          tags: (selectedContact.tags || []).map((/** @type {any} */ t) => t.id)
        };
      }
    }
  });

  // Computed display name for drawer title
  const drawerTitle = $derived(
    `${drawerFormData.firstName || ''} ${drawerFormData.lastName || ''}`.trim() || ''
  );

  // URL sync — handles client-side navigation changes after first paint.
  // Initial deep links are seeded synchronously above.
  $effect(() => {
    const viewId = $page.url.searchParams.get('view');
    const action = $page.url.searchParams.get('action');
    const accountIdParam = $page.url.searchParams.get('accountId');

    if (action === 'create' && !drawerOpen) {
      // Handle account pre-fill from URL BEFORE opening drawer
      if (accountIdParam) {
        accountId = accountIdParam;
        accountFromUrl = true;
        fetchAccountName(accountIdParam);
      }

      selectedContact = null;
      drawerMode = 'create';
      drawerOpen = true;
    } else if (viewId && contacts.length > 0 && !drawerOpen) {
      const contact = contacts.find((c) => c.id === viewId);
      if (contact) {
        selectedContact = contact;
        drawerMode = 'view';
        drawerOpen = true;
      }
    }
  });

  /**
   * Update URL
   * @param {string | null} viewId
   * @param {string | null} action
   * @returns {Promise<void>}
   */
  async function updateUrl(viewId, action) {
    const url = new URL($page.url);
    if (viewId) {
      url.searchParams.set('view', viewId);
      url.searchParams.delete('action');
    } else if (action) {
      url.searchParams.set('action', action);
      url.searchParams.delete('view');
    } else {
      url.searchParams.delete('view');
      url.searchParams.delete('action');
    }
    await goto(url.toString(), { replaceState: true, noScroll: true });
  }

  /**
   * Open drawer for viewing/editing a contact
   * @param {any} contact
   */
  function openContact(contact) {
    selectedContact = contact;
    drawerMode = 'view';
    drawerOpen = true;
    updateUrl(contact.id, null);
  }

  /**
   * Open drawer for creating a new contact
   */
  function openCreate() {
    selectedContact = null;
    drawerMode = 'create';
    drawerOpen = true;
    updateUrl(null, 'create');
  }

  /**
   * Close drawer
   * @returns {Promise<void>}
   */
  async function closeDrawer() {
    drawerOpen = false;
    // Clear account URL params if they were set
    if (accountFromUrl) {
      clearUrlParams();
    } else {
      await updateUrl(null, null);
    }
  }

  /**
   * Handle drawer open change
   * @param {boolean} open
   */
  function handleDrawerChange(open) {
    drawerOpen = open;
    if (!open) {
      if (accountFromUrl) {
        clearUrlParams();
      } else {
        updateUrl(null, null);
      }
    }
  }

  // URL-based filter state from server
  const filters = $derived(data.filters);

  // Count active filters
  const activeFiltersCount = $derived.by(() => {
    let count = 0;
    if (filters.search) count++;
    if (filters.assigned_to?.length > 0) count++;
    if (filters.tags?.length > 0) count++;
    if (filters.created_at_gte || filters.created_at_lte) count++;
    return count;
  });

  /**
   * Update URL with new filters
   * @param {Record<string, any>} newFilters
   */
  async function updateFilters(newFilters) {
    const url = new URL($page.url);
    // Clear existing filter params (preserve view/action)
    ['search', 'assigned_to', 'tags', 'created_at_gte', 'created_at_lte'].forEach((key) =>
      url.searchParams.delete(key)
    );
    // Set new params
    Object.entries(newFilters).forEach(([key, value]) => {
      if (Array.isArray(value)) {
        value.forEach((v) => url.searchParams.append(key, v));
      } else if (value) {
        url.searchParams.set(key, value);
      }
    });
    await goto(url.toString(), { replaceState: true, noScroll: true, invalidateAll: true });
  }

  /**
   * Clear all filters
   */
  function clearFilters() {
    updateFilters({});
  }

  /**
   * Handle page change
   * @param {number} newPage
   */
  async function handlePageChange(newPage) {
    const url = new URL($page.url);
    url.searchParams.set('page', newPage.toString());
    await goto(url.toString(), { replaceState: true, noScroll: true, invalidateAll: true });
  }

  /**
   * Handle limit change
   * @param {number} newLimit
   */
  async function handleLimitChange(newLimit) {
    const url = new URL($page.url);
    url.searchParams.set('limit', newLimit.toString());
    url.searchParams.set('page', '1'); // Reset to first page
    await goto(url.toString(), { replaceState: true, noScroll: true, invalidateAll: true });
  }

  // Contacts are already filtered server-side
  const filteredContacts = $derived(contacts);

  // Active row (highlighted in the table) — seeded from ?view= so the deep-linked
  // row is highlighted immediately on first paint.
  /** @type {string | null} */
  let activeRowId = $state(initialViewId || null);

  // Form references for server actions
  /** @type {HTMLFormElement} */
  let createForm;
  /** @type {HTMLFormElement} */
  let updateForm;
  /** @type {HTMLFormElement} */
  let deleteForm;

  // Form data state
  let formState = $state({
    contactId: '',
    accountId: '',
    firstName: '',
    lastName: '',
    email: '',
    phone: '',
    organization: '',
    title: '',
    department: '',
    doNotCall: false,
    linkedInUrl: '',
    addressLine: '',
    city: '',
    state: '',
    postcode: '',
    country: '',
    description: '',
    tags: /** @type {string[]} */ ([])
  });

  /**
   * Get full name
   * @param {any} contact
   */
  function getFullName(contact) {
    return `${contact.firstName} ${contact.lastName}`.trim();
  }

  /**
   * Get initials for contact
   * @param {any} contact
   */
  function getContactInitials(contact) {
    return getNameInitials(contact.firstName, contact.lastName);
  }

  /**
   * Convert contact to form state for quick edit
   * @param {any} contact
   */
  function contactToFormState(contact) {
    return {
      contactId: contact.id,
      firstName: contact.firstName || '',
      lastName: contact.lastName || '',
      email: contact.email || '',
      phone: contact.phone || '',
      organization: contact.organization || '',
      title: contact.title || '',
      department: contact.department || '',
      doNotCall: contact.doNotCall || false,
      linkedInUrl: contact.linkedInUrl || '',
      addressLine: contact.addressLine || '',
      city: contact.city || '',
      state: contact.state || '',
      postcode: contact.postcode || '',
      country: contact.country || '',
      description: contact.description || '',
      tags: (contact.tags || []).map((/** @type {any} */ t) => t.id || t)
    };
  }

  /**
   * Handle quick edit from cell (inline editing)
   * @param {any} contact
   * @param {string} field
   * @param {any} value
   */
  async function handleQuickEdit(contact, field, value) {
    // Populate form state with current contact data
    const currentState = contactToFormState(contact);

    // Update the specific field
    currentState[field] = value;

    // Copy to form state
    Object.assign(formState, currentState);

    await tick();
    updateForm.requestSubmit();
  }

  /**
   * Handle row change from CrmTable (inline editing)
   * @param {any} row
   * @param {string} field
   * @param {any} value
   */
  async function handleRowChange(row, field, value) {
    await handleQuickEdit(row, field, value);
  }

  /**
   * Handle field change from CrmDrawer - just updates local state
   * @param {string} field
   * @param {any} value
   */
  function handleDrawerFieldChange(field, value) {
    // Update local form data only - no auto-save
    drawerFormData = { ...drawerFormData, [field]: value };
  }

  /**
   * Handle save for view/edit mode
   */
  async function handleDrawerUpdate() {
    if (drawerMode !== 'view' || !selectedContact) return;

    isSubmitting = true;
    formState.contactId = selectedContact.id;
    formState.firstName = drawerFormData.firstName || '';
    formState.lastName = drawerFormData.lastName || '';
    formState.email = drawerFormData.email || '';
    formState.phone = drawerFormData.phone || '';
    formState.organization = drawerFormData.organization || '';
    formState.title = drawerFormData.title || '';
    formState.department = drawerFormData.department || '';
    formState.doNotCall = drawerFormData.doNotCall || false;
    formState.linkedInUrl = drawerFormData.linkedInUrl || '';
    formState.addressLine = drawerFormData.addressLine || '';
    formState.city = drawerFormData.city || '';
    formState.state = drawerFormData.state || '';
    formState.postcode = drawerFormData.postcode || '';
    formState.country = drawerFormData.country || '';
    formState.description = drawerFormData.description || '';
    formState.tags = drawerFormData.tags || [];

    await tick();
    updateForm.requestSubmit();
  }

  /**
   * Handle save for create mode
   */
  async function handleDrawerSave() {
    if (drawerMode !== 'create') return;

    isSubmitting = true;
    formState.accountId = accountFromUrl ? accountId : '';
    formState.firstName = drawerFormData.firstName || '';
    formState.lastName = drawerFormData.lastName || '';
    formState.email = drawerFormData.email || '';
    formState.phone = drawerFormData.phone || '';
    formState.organization = drawerFormData.organization || '';
    formState.title = drawerFormData.title || '';
    formState.department = drawerFormData.department || '';
    formState.doNotCall = drawerFormData.doNotCall || false;
    formState.linkedInUrl = drawerFormData.linkedInUrl || '';
    formState.addressLine = drawerFormData.addressLine || '';
    formState.city = drawerFormData.city || '';
    formState.state = drawerFormData.state || '';
    formState.postcode = drawerFormData.postcode || '';
    formState.country = drawerFormData.country || '';
    formState.description = drawerFormData.description || '';
    formState.tags = drawerFormData.tags || [];

    await tick();
    createForm.requestSubmit();
  }

  /**
   * Handle contact delete
   */
  async function handleDelete() {
    if (!selectedContact) return;
    if (!confirm(m.contacts_confirm_delete({ name: getFullName(selectedContact) }))) return;

    formState.contactId = selectedContact.id;
    await tick();
    deleteForm.requestSubmit();
  }

  /**
   * Create enhance handler for form actions
   * @param {string} successMessage
   * @param {boolean} closeOnSuccess
   */
  function createEnhanceHandler(successMessage, closeOnSuccess = true) {
    return () => {
      return async ({ result }) => {
        isSubmitting = false;
        if (result.type === 'success') {
          toast.success(successMessage);
          if (closeOnSuccess) {
            await closeDrawer();
          }
          await invalidateAll();
        } else if (result.type === 'failure') {
          toast.error(result.data?.error || m.contacts_toast_operation_failed());
        } else if (result.type === 'error') {
          toast.error(m.contacts_toast_unexpected_error());
        }
      };
    };
  }
</script>

<svelte:head>
  <title>{m.contacts_page_title()}</title>
</svelte:head>

<div class="flex flex-col">
<PageHeader
  title={m.contacts_heading()}
  subtitle={m.contacts_count_summary({ shown: filteredContacts.length, total: contacts.length })}
>
  {#snippet actions()}
    <DropdownMenu.Root>
      <DropdownMenu.Trigger>
        {#snippet child({ props })}
          <Button {...props} variant="outline" size="sm" class="gap-2">
            <Eye class="h-4 w-4" />
            {m.contacts_columns()}
            {#if visibleColumns.length < columns.length}
              <span
                class="rounded-full bg-[var(--color-primary-light)] px-1.5 py-0.5 text-xs font-medium text-[var(--color-primary-default)] dark:bg-[var(--color-primary-default)]/15"
              >
                {visibleColumns.length}/{columns.length}
              </span>
            {/if}
          </Button>
        {/snippet}
      </DropdownMenu.Trigger>
      <DropdownMenu.Content align="end" class="w-48">
        <DropdownMenu.Label>{m.contacts_toggle_columns()}</DropdownMenu.Label>
        <DropdownMenu.Separator />
        {#each columns as column (column.key)}
          <DropdownMenu.CheckboxItem
            class=""
            checked={visibleColumns.includes(column.key)}
            onCheckedChange={() => toggleColumn(column.key)}
            disabled={column.canHide === false}
          >
            {column.label}
          </DropdownMenu.CheckboxItem>
        {/each}
      </DropdownMenu.Content>
    </DropdownMenu.Root>
    <Button variant="outline" size="sm" class="gap-2" onclick={() => (importOpen = true)}>
      <Upload class="h-4 w-4" />
      {m.contacts_import_csv()}
    </Button>
    <Button onclick={openCreate}>
      <Plus class="mr-2 h-4 w-4" />
      {m.contacts_new_contact()}
    </Button>
  {/snippet}
  {#snippet tabs()}
    <ViewTabs views={[{ id: 'all', label: m.contacts_tab_all(), count: pagination.total }]} active="all" />
  {/snippet}
</PageHeader>

<div class="flex-1">
  <FilterStrip>
    <SearchInput
      value={filters.search}
      placeholder={m.contacts_search_placeholder()}
      onchange={(value) => updateFilters({ ...filters, search: value })}
      class="w-56"
    />
    <DateRangeFilter
      label={m.contacts_col_created()}
      startDate={filters.created_at_gte}
      endDate={filters.created_at_lte}
      onchange={(start, end) =>
        updateFilters({ ...filters, created_at_gte: start, created_at_lte: end })}
    />
    <TagFilter
      tags={data.allTags || []}
      value={filters.tags}
      onchange={(ids) => updateFilters({ ...filters, tags: ids })}
    />
    {#if activeFiltersCount > 0}
      <FilterPill label={m.contacts_clear_all()} dashed onclick={clearFilters} />
    {/if}
    {#snippet meta()}
      <span>{m.contacts_count_summary({ shown: filteredContacts.length, total: contacts.length })}</span>
    {/snippet}
  </FilterStrip>

  <!-- Table -->
  {#if filteredContacts.length === 0}
    <div class="flex flex-col items-center justify-center py-16 text-center">
      <div
        class="mb-4 flex size-16 items-center justify-center rounded-[var(--radius-xl)] bg-[var(--surface-sunken)]"
      >
        <User class="size-8 text-[var(--text-tertiary)]" />
      </div>
      <h3 class="text-lg font-medium text-[var(--text-primary)]">{m.contacts_empty_title()}</h3>
      <p class="mt-1 text-sm text-[var(--text-secondary)]">{m.contacts_empty_subtitle()}</p>
    </div>
  {:else}
    <CrmTable
      data={filteredContacts}
      {columns}
      bind:visibleColumns
      bind:activeRowId
      onRowChange={handleRowChange}
      onRowClick={(row) => openContact(row)}
    >
      {#snippet emptyState()}
        <div class="flex flex-col items-center justify-center py-16 text-center">
          <div
            class="mb-4 flex size-12 items-center justify-center rounded-[var(--radius-lg)] bg-[var(--surface-sunken)]"
          >
            <User class="size-6 text-[var(--text-tertiary)]" />
          </div>
          <h3 class="text-lg font-medium text-[var(--text-primary)]">{m.contacts_empty_title()}</h3>
        </div>
      {/snippet}
    </CrmTable>
  {/if}

  <!-- Pagination -->
  <Pagination
    page={pagination.page}
    limit={pagination.limit}
    total={pagination.total}
    onPageChange={handlePageChange}
    onLimitChange={handleLimitChange}
  />
</div>

</div>

<!-- Contact Drawer -->
<CrmDrawer
  bind:open={drawerOpen}
  onOpenChange={handleDrawerChange}
  data={{ ...drawerFormData, displayName: drawerTitle }}
  columns={drawerColumns}
  titleKey="displayName"
  titlePlaceholder={m.contacts_new_contact()}
  titleEditable={false}
  headerLabel={m.contacts_drawer_header_label()}
  mode={drawerMode}
  loading={drawerLoading || isSubmitting}
  onFieldChange={handleDrawerFieldChange}
  onDelete={handleDelete}
  onClose={closeDrawer}
>
  {#snippet activitySection()}
    <!-- Metadata (view mode only) -->
    {#if drawerMode !== 'create' && selectedContact}
      <div>
        <p class="mb-2 text-xs font-medium tracking-wider text-[var(--text-tertiary)] uppercase">
          {m.contacts_details()}
        </p>
        <div class="grid grid-cols-2 gap-3 text-sm">
          <div>
            <p class="text-xs text-[var(--text-tertiary)]">{m.contacts_col_owner()}</p>
            <p class="font-medium text-[var(--text-primary)]">
              {selectedContact.owner?.name || m.contacts_unassigned()}
            </p>
          </div>
          <div>
            <p class="text-xs text-[var(--text-tertiary)]">{m.contacts_col_created()}</p>
            <p class="font-medium text-[var(--text-primary)]">
              {formatRelativeDate(selectedContact.createdAt)}
            </p>
          </div>
        </div>
      </div>

      <!-- Custom fields -->
      {#if (data.customFieldDefinitions || []).length > 0}
        <div class="mt-6 border-t border-[var(--border-default)] pt-4">
          <CustomFieldsPanel
            target="Contact"
            definitions={data.customFieldDefinitions || []}
            values={selectedContact.customFields || {}}
            formAction={`?/updateCustomFields&id=${selectedContact.id}`}
            title={m.contacts_custom_fields()}
          />
        </div>
      {/if}

      <!-- Comments Section -->
      <div class="mt-6 border-t border-[var(--border-default)] pt-4">
        <CommentSection
          entityId={selectedContact.id}
          entityType="contacts"
          initialComments={selectedContact.comments || []}
          currentUserEmail={currentUser?.email}
          isAdmin={currentUser?.organizations?.some((o) => o.role === 'ADMIN')}
        />
      </div>
    {/if}
  {/snippet}

  {#snippet footerActions()}
    {#if drawerMode === 'create'}
      <Button variant="outline" onclick={closeDrawer} disabled={isSubmitting}>{m.contacts_cancel()}</Button>
      <Button
        onclick={handleDrawerSave}
        disabled={isSubmitting || !drawerFormData.firstName?.trim()}
      >
        {isSubmitting ? m.contacts_creating() : m.contacts_create_contact()}
      </Button>
    {:else}
      <Button variant="outline" onclick={closeDrawer} disabled={isSubmitting}>{m.contacts_cancel()}</Button>
      <Button
        onclick={handleDrawerUpdate}
        disabled={isSubmitting || !drawerFormData.firstName?.trim()}
      >
        {isSubmitting ? m.contacts_saving() : m.contacts_save()}
      </Button>
    {/if}
  {/snippet}
</CrmDrawer>

<!-- Hidden forms for server actions -->
<form
  method="POST"
  action="?/create"
  bind:this={createForm}
  use:enhance={createEnhanceHandler(m.contacts_toast_created())}
  class="hidden"
>
  <input type="hidden" name="accountId" value={formState.accountId} />
  <input type="hidden" name="firstName" value={formState.firstName} />
  <input type="hidden" name="lastName" value={formState.lastName} />
  <input type="hidden" name="email" value={formState.email} />
  <input type="hidden" name="phone" value={formState.phone} />
  <input type="hidden" name="organization" value={formState.organization} />
  <input type="hidden" name="title" value={formState.title} />
  <input type="hidden" name="department" value={formState.department} />
  <input type="hidden" name="doNotCall" value={formState.doNotCall} />
  <input type="hidden" name="linkedInUrl" value={formState.linkedInUrl} />
  <input type="hidden" name="addressLine" value={formState.addressLine} />
  <input type="hidden" name="city" value={formState.city} />
  <input type="hidden" name="state" value={formState.state} />
  <input type="hidden" name="postcode" value={formState.postcode} />
  <input type="hidden" name="country" value={formState.country} />
  <input type="hidden" name="description" value={formState.description} />
  <input type="hidden" name="tags" value={JSON.stringify(formState.tags)} />
</form>

<form
  method="POST"
  action="?/update"
  bind:this={updateForm}
  use:enhance={createEnhanceHandler(m.contacts_toast_updated(), true)}
  class="hidden"
>
  <input type="hidden" name="contactId" value={formState.contactId} />
  <input type="hidden" name="firstName" value={formState.firstName} />
  <input type="hidden" name="lastName" value={formState.lastName} />
  <input type="hidden" name="email" value={formState.email} />
  <input type="hidden" name="phone" value={formState.phone} />
  <input type="hidden" name="organization" value={formState.organization} />
  <input type="hidden" name="title" value={formState.title} />
  <input type="hidden" name="department" value={formState.department} />
  <input type="hidden" name="doNotCall" value={formState.doNotCall} />
  <input type="hidden" name="linkedInUrl" value={formState.linkedInUrl} />
  <input type="hidden" name="addressLine" value={formState.addressLine} />
  <input type="hidden" name="city" value={formState.city} />
  <input type="hidden" name="state" value={formState.state} />
  <input type="hidden" name="postcode" value={formState.postcode} />
  <input type="hidden" name="country" value={formState.country} />
  <input type="hidden" name="description" value={formState.description} />
  <input type="hidden" name="tags" value={JSON.stringify(formState.tags)} />
</form>

<form
  method="POST"
  action="?/delete"
  bind:this={deleteForm}
  use:enhance={createEnhanceHandler(m.contacts_toast_deleted())}
  class="hidden"
>
  <input type="hidden" name="contactId" value={formState.contactId} />
</form>

<ContactImportDrawer bind:open={importOpen} />
