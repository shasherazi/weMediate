<script lang="ts">
  let sellerDiscordUsername = 'shasherazi'; // This should be fetched from user profile or previous step
  let product = 'Logitech MX Master 4'; // This should be fetched from previous step
  let price = 1000; // This should be fetched from previous step
  let commission = 10; // This should be calculated as per previous logic
  let totalWithCommission = 1010; // This should be fetched from previous step

  let buyerDiscordUsername = $state<string>('');
</script>

<div class="flex min-h-screen flex-col items-center pt-16 p-4">
  <div class="max-w-lg">
    <h1 class="mb-2 text-2xl font-bold">Deal Confirmation</h1>
    <p class="mb-4 text-sm text-secondary-600-400">
      Please confirm all details before proceeding. You will not be able to edit these later.
    </p>

    <form class="space-y-4">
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
        <input type="number" class="input" value={price} disabled required />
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
        <input
          type="text"
          class="input"
          placeholder="shasherazi"
          required
          bind:value={buyerDiscordUsername}
        />
      </label>

      <small class="mt-1 block text-xs text-error-600-400">
        By clicking "Confirm &amp Submit" you acknowledge you want to buy the above product at this
        price and accept the commission fee. <strong>You CANNOT alter this after submission.</strong
        >
      </small>

      <button type="submit" class="btn w-full preset-filled-primary-500"> Confirm &amp Submit </button>
    </form>
  </div>
</div>
