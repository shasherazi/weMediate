<script lang="ts">
  import type { PageProps } from './$types';
  import { PUBLIC_API_BASE_URL } from '$env/static/public';

  let { data }: PageProps = $props();
  const deal = data.deal;

  let dealStatus = $state<string>(deal.status); // Track deal status locally
  let submitState = $state<'idle' | 'submitting' | 'success' | 'error'>('idle');

  let sellerDiscordUsername = deal.seller_discord_id;
  let product = deal.product;
  let price = `Rs. ${deal.price.toLocaleString()}`;
  let commission = deal.commission;
  let totalWithCommission = `Rs. ${(deal.price + commission).toLocaleString()}`;
  let localBuyerUsername = $state<string>(deal.buyer_discord_id || '');
  let buyerDiscordUsername = $state<string>(deal.buyer_discord_id || '');

  async function handleSubmit(event: Event) {
    event.preventDefault();

    if (submitState === 'submitting') return;
    submitState = 'submitting';

    const response = await fetch(`${PUBLIC_API_BASE_URL}/deals/${deal.deal_id}/confirm`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        buyer_discord_id: localBuyerUsername.trim()
      })
    });

    if (response.ok) {
      dealStatus = 'confirmed'; // Update local state
      buyerDiscordUsername = localBuyerUsername; // Update the display value
      submitState = 'success';
    } else {
      submitState = 'error';
      console.error('Failed to confirm deal');
    }
  }
</script>

<div class="flex min-h-screen flex-col items-center p-4 pt-16">
  <div class="max-w-lg">
    <h1 class="mb-2 text-2xl font-bold">Deal Confirmation</h1>

    {#if dealStatus === 'confirmed'}
      <p class="mb-4">This deal has already been confirmed with the following details.</p>
    {:else}
      <p class="mb-4 text-sm text-secondary-600-400">
        Please confirm all details before proceeding. You will not be able to edit these later.
      </p>
    {/if}

    <form class="space-y-4" onsubmit={handleSubmit}>
      <label class="label">
        <span class="label-text">Seller Discord Username</span>
        <input type="text" class="input" value={sellerDiscordUsername} disabled required />
      </label>

      <label class="label">
        <span class="label-text">Product</span>
        <input type="text" class="input" value={product} disabled required />
      </label>

      <label class="label">
        <span class="label-text">Price (PKR)</span>
        <input type="text" class="input" value={price} disabled required />
      </label>

      <label class="label">
        <span class="label-text">Total with commission (1%) (PKR)</span>
        <input
          type="text"
          class="input"
          value={`${totalWithCommission} (Commission Rs. ${commission})`}
          disabled
          required
        />
      </label>

      <label class="label">
        <span class="label-text"> Your Discord Username </span>
        {#if dealStatus === 'confirmed'}
          <input type="text" class="input" value={buyerDiscordUsername} disabled required />
        {:else}
          <input
            type="text"
            class="input"
            placeholder="Enter your Discord username"
            required
            bind:value={localBuyerUsername}
            disabled={submitState === 'submitting'}
          />
        {/if}
      </label>

      <!-- Add loading/success states -->
      {#if submitState === 'submitting'}
        <p class="text-sm text-secondary-600-400">Confirming deal...</p>
      {/if}

      {#if submitState === 'success'}
        <p class="text-sm text-success-700-300">Deal confirmed successfully!</p>
      {/if}

      {#if submitState === 'error'}
        <p class="text-sm text-error-700-300">Failed to confirm deal. Please try again.</p>
      {/if}

      {#if dealStatus === 'pending'}
        <small class="mt-1 block text-xs text-error-600-400">
          By clicking "Confirm &amp Submit" you acknowledge you want to buy the above product at
          this price and accept the commission fee. <strong
            >You CANNOT alter this after submission.</strong
          >
        </small>

        <button
          type="submit"
          class="btn w-full preset-filled-primary-500"
          disabled={submitState === 'submitting'}
        >
          {submitState === 'submitting' ? 'Confirming...' : 'Confirm & Submit'}
        </button>
      {/if}
    </form>
  </div>
</div>
