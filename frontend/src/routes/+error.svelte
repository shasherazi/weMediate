<script lang="ts">
  import { page } from '$app/state';
</script>

<div class="flex min-h-screen flex-col items-center justify-center p-4 pt-16">
  <h1 class="text-3xl font-bold text-error-600-400">
    Error:
    {page.error?.message ?? 'Internal Error'}
  </h1>
</div>
