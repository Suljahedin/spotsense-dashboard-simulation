<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { getSpots, simulateSensors, type Spot } from '../api/spots'
import AddSpotForm from '../components/AddSpotForm.vue'
import SpotGrid from '../components/SpotGrid.vue'

const spots = ref<Spot[]>([])
const loading = ref(true)
const simulating = ref(false)
const loadError = ref('')
const error = ref('') // simulation errors

const freeCount = computed(() => spots.value.filter((spot) => spot.status === 'free').length)

async function loadSpots() {
  loading.value = true
  loadError.value = ''
  try {
    spots.value = await getSpots()
  } catch (e) {
    loadError.value = (e as Error).message
  } finally {
    loading.value = false
  }
}

async function simulate() {
  simulating.value = true
  error.value = ''
  try {
    spots.value = await simulateSensors()
  } catch (e) {
    error.value = (e as Error).message
  } finally {
    simulating.value = false
  }
}

function addSpot(spot: Spot) {
  spots.value = [...spots.value, spot].sort((a, b) => (a.label < b.label ? -1 : 1))
}

onMounted(loadSpots)
</script>

<template>
  <p v-if="loading" class="muted">Loading parking spots…</p>

  <div v-else-if="loadError" class="status-message" role="alert">
    <p class="error">{{ loadError }}</p>
    <button class="btn btn-secondary" @click="loadSpots">Try again</button>
  </div>

  <template v-else>
    <section class="toolbar">
      <p class="summary" aria-live="polite">
        <strong>{{ freeCount }}</strong> of {{ spots.length }} {{ spots.length === 1 ? 'spot' : 'spots' }} free
      </p>
      <button class="btn" :disabled="simulating" @click="simulate">
        {{ simulating ? 'Simulating…' : 'Simulate sensors' }}
      </button>
    </section>
    <p v-if="error" class="error" role="alert">{{ error }}</p>
    <SpotGrid :spots="spots" />
    <AddSpotForm @created="addSpot" />
  </template>
</template>

<style scoped>
.toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-2);
  margin-bottom: var(--space-3);
}

.summary {
  font-size: 1.25rem;
  color: var(--color-text-muted);
}

.summary strong {
  color: var(--color-accent);
  font-size: 1.75rem;
  font-variant-numeric: tabular-nums;
}

.error[role='alert'] {
  margin-bottom: var(--space-2);
}

.status-message {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--space-2);
}
</style>
