<script lang="ts">
  import { PUBLIC_API_BASE_URL } from '$env/static/public';

  let sellerDiscordUsername = $state<string>('');
  let product = $state<string>('');
  let price = $state<number>(0);
  // Minimum commission of 1 PKR or 1% of the price
  let commission = $derived(price <= 0 ? 0 : Math.max(1, Math.ceil(price * 0.01)));
  let totalBuyerPays = $derived(price + commission);
  console.log(PUBLIC_API_BASE_URL);
</script>

<div class="flex min-h-screen flex-col items-center p-4 pt-16">
  <div class="max-w-lg">
    <h1 class="mb-2 text-2xl font-bold">Start a New Deal</h1>
    <p class="mb-4 text-sm text-secondary-600-400">
      Enter your details accurately. You will not be able to edit these later. After completing the
      form, you’ll get an form ID to share with your buyer.
    </p>

    <form class="space-y-4">
      <label class="label">
        <span class="label-text"> Your Discord Username </span>
        <input
          type="text"
          class="input"
          placeholder="shasherazi"
          required
          bind:value={sellerDiscordUsername}
        />
      </label>

      <label class="label">
        <span class="label-text">Product</span>
        <input
          type="text"
          class="input"
          placeholder="Logitech MX Master 4"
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
        <span>Total (You will receive): Rs. {price || 0}</span>
        <br />
        <span>Commission (1%): Rs. {commission || 0}</span>
        <br />
        <span>Total (Buyer pays): Rs. {totalBuyerPays || 0}</span>
      </small>

      <button type="submit" class="btn w-full preset-filled-primary-500">Create Deal</button>
    </form>
  </div>
</div>
