<script setup lang="ts">
import type { Spot } from '../api/spots'
import StatusBadge from './StatusBadge.vue'

defineProps<{ spot: Spot }>()
</script>

<template>
  <RouterLink :to="{ name: 'spot-detail', params: { id: spot.id } }" class="card" :class="spot.status">
    <span class="label">{{ spot.label }}</span>
    <StatusBadge :status="spot.status" />
  </RouterLink>
</template>

<style scoped>
.card {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  padding: var(--space-3) var(--space-2);
  border: 1px solid var(--color-muted);
  border-radius: var(--radius);
  background: var(--color-surface);
  color: var(--color-text);
  text-decoration: none;
  transition:
    transform var(--transition),
    border-color var(--transition),
    background-color var(--transition);
}

.card:hover {
  transform: translateY(-2px);
  border-color: var(--color-text-muted);
}

.label {
  font-size: 1.75rem;
  font-weight: 700;
  line-height: 1.1;
  letter-spacing: -0.01em;
}

.free {
  border-color: var(--color-accent);
  background: color-mix(in srgb, var(--color-accent) 10%, var(--color-surface));
}

.free:hover {
  border-color: var(--color-accent);
  background: color-mix(in srgb, var(--color-accent) 16%, var(--color-surface));
}

.occupied .label {
  color: var(--color-text-muted);
}
</style>
