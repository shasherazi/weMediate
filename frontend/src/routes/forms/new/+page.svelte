<script lang="ts">
  import { PUBLIC_API_BASE_URL } from '$env/static/public';
  import { LucideCopy } from 'lucide-svelte';
  import { page } from '$app/state';

  let isCopied = $state<boolean>(false);
  let submitState = $state<'idle' | 'submitting' | 'success' | 'error'>('idle');

  let sellerDiscordUsername = $state<string>('');
  let product = $state<string>('');
  let price = $state<number>(0);
  let dealId = $state<string>('placeholder deal id');

  // Minimum commission of 1 PKR or 1% of the price
  let commission = $derived(price <= 0 ? 0 : Math.max(1, Math.ceil(price * 0.01)));
  let totalBuyerPays = $derived(price + commission);

  async function handleCopy() {
    try {
      const fullUrl = `${page.url.origin}/forms/${dealId}`;
      await navigator.clipboard.writeText(fullUrl);
      isCopied = true;
      setTimeout(() => (isCopied = false), 2000); // Reset after 2s
    } catch (err) {
      console.error('Failed to copy!', err);
    }
  }

  async function handleSubmit(event: Event) {
    event.preventDefault();

    if (submitState === 'submitting') return;
    submitState = 'submitting';
    const response = await fetch(`${PUBLIC_API_BASE_URL}/deals/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        seller_discord_id: sellerDiscordUsername.trim(),
        product,
        price,
        commission
      })
    });

    if (response.ok) {
      const data = await response.json();
      dealId = data.deal_id;
      submitState = 'success';
      return;
    } else {
      submitState = 'error'; // Add this!
      console.error('Failed to create deal:', response.statusText);
    }
  }
</script>

<div class="flex min-h-screen flex-col items-center p-4 pt-16">
  <div class="max-w-lg">
    <h1 class="mb-2 text-2xl font-bold">Start a New Deal</h1>
    <p class="mb-4 text-sm text-secondary-600-400">
      Enter your details accurately. You will not be able to edit these later. After completing the
      form, you’ll get an form ID to share with your buyer.
    </p>

    <form class="space-y-4" onsubmit={handleSubmit} aria-live="polite">
      <label class="label">
        <span class="label-text"> Your Discord Username </span>
        <input
          type="text"
          class="input"
          placeholder="Enter your Discord username"
          required
          bind:value={sellerDiscordUsername}
        />
      </label>

      <label class="label">
        <span class="label-text">Product</span>
        <input
          type="text"
          class="input"
          placeholder="Enter product name"
          required
          bind:value={product}
        />
      </label>

      <label class="label">
        <span class="label-text">Price (PKR)</span>
        <input
          type="number"
          class="input"
          placeholder="1000"
          min="1"
          step="1"
          required
          bind:value={price}
        />
      </label>

      <small class="mt-1 block text-xs text-secondary-600-400">
        <span>Total (You will receive): Rs. {price.toLocaleString() || 0}</span>
        <br />
        <span>Commission (1%): Rs. {commission.toLocaleString() || 0}</span>
        <br />
        <span>Total (Buyer pays): Rs. {totalBuyerPays.toLocaleString() || 0}</span>
      </small>

      {#if submitState === 'error'}
        <p class="text-sm text-error-700-300">Something went wrong. Please try again.</p>
      {/if}

      {#if submitState === 'submitting'}
        <p class="text-sm text-secondary-600-400">Creating deal...</p>
      {/if}

      {#if submitState === 'success'}
        <p class="text-sm text-success-700-300">Deal created successfully!</p>
      {/if}

      {#if submitState === 'idle' || submitState === 'error'}
        <button type="submit" class="btn w-full preset-filled-primary-500">Create Deal</button>
      {/if}
    </form>

    {#if submitState === 'success'}
      <div class="mt-8 w-full max-w-lg card preset-filled-surface-100-900 p-6">
        <h2 class="mb-4 text-lg font-bold">Deal ID</h2>

        <div class="flex items-center justify-between rounded-md bg-surface-200-800 p-4 font-mono">
          <a
            href={`/forms/${dealId}`}
            class="truncate text-sm underline"
            target="_blank"
            rel="noopener noreferrer"
          >
            {`${page.url.origin}/forms/${dealId}`}
          </a>
          {#if isCopied}
            <span class="text-sm text-success-700-300">Copied!</span>
          {:else}
            <button class="btn-ghost btn btn-sm" onclick={handleCopy} aria-label="Copy Deal ID">
              <LucideCopy class="h-4 w-4" />
            </button>
          {/if}
        </div>

        <p class="mt-4 text-sm">
          Share this code with your buyer so that they can also fill their info
        </p>
      </div>
    {/if}
  </div>
</div>
