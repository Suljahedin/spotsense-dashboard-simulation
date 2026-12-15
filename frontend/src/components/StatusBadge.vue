<script setup lang="ts">
import type { SpotStatus } from '../api/spots'

defineProps<{ status: SpotStatus }>()
</script>

<template>
  <span class="status" :class="status">{{ status === 'free' ? 'Free' : 'Occupied' }}</span>
</template>

<style scoped>
.status {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  font-size: 0.875rem;
  font-weight: 500;
}

.status::before {
  content: '';
  width: 0.5rem;
  height: 0.5rem;
  border-radius: 50%;
  background: currentColor;
}

.free {
  color: var(--color-accent);
}

.occupied {
  color: var(--color-text-muted);
}
</style>
