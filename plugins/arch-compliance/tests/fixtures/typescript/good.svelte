<script lang="ts">
  let count = $state(0);
  const doubled = $derived(count * 2);

  function increment(): void {
    try {
      count += 1;
    } catch (err) {
      throw new Error(`increment failed: ${String(err)}`);
    }
  }
</script>

<button onclick={increment}>{doubled}</button>
