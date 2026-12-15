<template>
  <div class="layout">
    <header class="header">
      <RouterLink to="/" class="brand">SpotSense Dashboard</RouterLink>
      <span class="badge">Simulation</span>
    </header>
    <main>
      <RouterView />
    </main>
  </div>
</template>

<style scoped>
.layout {
  max-width: 1100px;
  margin: 0 auto;
  padding: var(--space-3) var(--space-2) var(--space-4);
}

.header {
  display: flex;
  align-items: center;
  gap: var(--space-1);
  flex-wrap: wrap;
  margin-bottom: var(--space-4);
}

.brand {
  font-size: 1.35rem;
  font-weight: 700;
  color: var(--color-text);
  text-decoration: none;
}

.badge {
  padding: 0.1rem 0.6rem;
  border: 1px solid var(--color-muted);
  border-radius: 999px;
  font-size: 0.75rem;
  color: var(--color-text-muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}
</style>
