<script setup lang="ts">
import type { Spot } from '../api/spots'
import SpotCard from './SpotCard.vue'

defineProps<{ spots: Spot[] }>()
</script>

<template>
  <ul v-if="spots.length" class="grid">
    <li v-for="spot in spots" :key="spot.id">
      <SpotCard :spot="spot" />
    </li>
  </ul>
  <p v-else class="empty">No parking spots yet. Add your first one below.</p>
</template>

<style scoped>
.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(9rem, 1fr));
  gap: var(--space-2);
  margin: 0;
  padding: 0;
  list-style: none;
}

.empty {
  padding: var(--space-4) var(--space-2);
  border: 1px dashed var(--color-muted);
  border-radius: var(--radius);
  color: var(--color-text-muted);
  text-align: center;
}
</style>
