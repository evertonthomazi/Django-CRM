<script>
  import { page } from '$app/stores';
  import ErrorPage from '$lib/components/ErrorPage.svelte';
  import * as m from '$lib/paraglide/messages';
</script>

<svelte:head>
  <title>{$page.status} {$page.status === 404 ? m.uib_not_found() : m.uib_error()} | BottleCRM</title>
</svelte:head>

<ErrorPage status={$page.status} message={$page.error?.message ?? ''} />
