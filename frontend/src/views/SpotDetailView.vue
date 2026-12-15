<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ApiError, deleteSpot, getSpot, LABEL_HINT, LABEL_PATTERN, updateSpot, type Spot } from '../api/spots'
import StatusBadge from '../components/StatusBadge.vue'

const props = defineProps<{ id: number }>()
const router = useRouter()

const spot = ref<Spot | null>(null)
const loading = ref(true)
const loadError = ref('')
const notFound = ref(false)
const busy = ref(false) // true while any save/delete request is running
const actionError = ref('')
const newLabel = ref('')
const confirmingDelete = ref(false)

async function loadSpot() {
  loading.value = true
  loadError.value = ''
  try {
    spot.value = await getSpot(props.id)
    newLabel.value = spot.value.label
  } catch (e) {
    loadError.value = (e as Error).message
    notFound.value = e instanceof ApiError && e.status === 404
  } finally {
    loading.value = false
  }
}

// Runs one request, keeping the busy flag and error message in sync.
async function run(action: () => Promise<void>) {
  busy.value = true
  actionError.value = ''
  try {
    await action()
  } catch (e) {
    actionError.value = (e as Error).message
  } finally {
    busy.value = false
  }
}

function toggleStatus() {
  return run(async () => {
    const status = spot.value!.status === 'free' ? 'occupied' : 'free'
    spot.value = await updateSpot(props.id, { status })
  })
}

function saveLabel() {
  const label = newLabel.value.trim()
  if (!LABEL_PATTERN.test(label)) {
    actionError.value = LABEL_HINT
    return
  }
  return run(async () => {
    spot.value = await updateSpot(props.id, { label })
    newLabel.value = spot.value.label
  })
}

function confirmDelete() {
  return run(async () => {
    await deleteSpot(props.id)
    await router.push('/')
  })
}

onMounted(loadSpot)
</script>

<template>
  <RouterLink to="/" class="back">← Back to dashboard</RouterLink>

  <p v-if="loading" class="muted">Loading spot…</p>

  <div v-else-if="loadError" class="panel" role="alert">
    <p class="error">{{ loadError }}</p>
    <button v-if="!notFound" class="btn btn-secondary" @click="loadSpot">Try again</button>
  </div>

  <article v-else-if="spot" class="panel" :class="spot.status">
    <header class="title">
      <h1>{{ spot.label }}</h1>
      <StatusBadge :status="spot.status" />
    </header>

    <button class="btn" :disabled="busy" @click="toggleStatus">
      Mark as {{ spot.status === 'free' ? 'occupied' : 'free' }}
    </button>

    <form class="edit" novalidate @submit.prevent="saveLabel">
      <label for="edit-label">Label</label>
      <div class="row">
        <input id="edit-label" v-model="newLabel" maxlength="10" autocomplete="off" />
        <button class="btn btn-secondary" type="submit" :disabled="busy || newLabel.trim() === spot.label">
          Save label
        </button>
      </div>
    </form>

    <p v-if="actionError" class="error" role="alert">{{ actionError }}</p>

    <div class="danger-zone">
      <button v-if="!confirmingDelete" class="btn btn-danger" :disabled="busy" @click="confirmingDelete = true">
        Delete spot
      </button>
      <div v-else class="confirm" role="group" aria-labelledby="confirm-text">
        <p id="confirm-text">Delete {{ spot.label }}? This can't be undone.</p>
        <div class="row">
          <button class="btn btn-danger" :disabled="busy" @click="confirmDelete">Yes, delete</button>
          <button class="btn btn-secondary" :disabled="busy" @click="confirmingDelete = false">Cancel</button>
        </div>
      </div>
    </div>
  </article>
</template>

<style scoped>
.back {
  display: inline-block;
  margin-bottom: var(--space-3);
  text-decoration: none;
}

.back:hover {
  text-decoration: underline;
  text-underline-offset: 3px;
}

.muted {
  color: var(--color-text-muted);
}

.panel {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--space-3);
  max-width: 32rem;
  padding: var(--space-3);
  border: 1px solid var(--color-muted);
  border-radius: var(--radius);
  background: var(--color-surface);
}

.panel.free {
  border-color: var(--color-accent);
}

.title {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

h1 {
  font-size: 3rem;
  line-height: 1;
  letter-spacing: -0.02em;
}

.occupied h1 {
  color: var(--color-text-muted);
}

.edit {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  width: 100%;
}

label {
  font-weight: 600;
}

.row {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-1);
}

input {
  flex: 1;
  min-width: 8rem;
  padding: 0.6rem 0.8rem;
  border: 1px solid var(--color-muted);
  border-radius: 8px;
  background: var(--color-bg);
  transition: border-color var(--transition);
}

input:hover,
input:focus {
  border-color: var(--color-accent);
}

.danger-zone {
  width: 100%;
  padding-top: var(--space-3);
  border-top: 1px solid var(--color-muted);
}

.confirm {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
}

.btn-danger {
  background: transparent;
  border-color: var(--color-danger);
  color: var(--color-danger);
}

.btn-danger:hover:not(:disabled) {
  background: var(--color-danger);
  color: var(--color-bg);
}
</style>
