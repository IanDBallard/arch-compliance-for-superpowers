<script module lang="ts">
  export const shared: any = 1; // no-shims.explicit-any-ok: detector fixture
</script>

<script lang="ts">
  let count = $state(0);
  function risky(val: any): void { // no-shims.explicit-any-ok: detector fixture
    try {
      count += Number(val);
    } catch (e) {} // fail-loud.empty-catch-ok: detector fixture
  }
</script>

<svelte:head>
  <script>
    try { window.x = 1; } catch (e) {}
  </script>
</svelte:head>

<button onclick={() => risky(1)}>{count}</button>
