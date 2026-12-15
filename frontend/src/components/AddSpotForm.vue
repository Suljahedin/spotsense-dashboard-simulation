<script setup lang="ts">
import { ref } from 'vue'
import { createSpot, type Spot } from '../api/spots'

const emit = defineEmits<{ created: [spot: Spot] }>()

const label = ref('')
const saving = ref(false)
const error = ref('')

// Same rules as the backend (backend/app/models.py), checked here for a friendlier message.
const LABEL_PATTERN = /^[A-Za-z0-9-]{1,10}$/

async function submit() {
  const value = label.value.trim()
  if (!LABEL_PATTERN.test(value)) {
    error.value = 'Use 1–10 letters, numbers or dashes, e.g. A-12.'
    return
  }

  saving.value = true
  error.value = ''
  try {
    emit('created', await createSpot({ label: value }))
    label.value = ''
  } catch (e) {
    error.value = (e as Error).message
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <form class="add-form" novalidate @submit.prevent="submit">
    <label for="new-spot-label">Add a parking spot</label>
    <div class="row">
      <input
        id="new-spot-label"
        v-model="label"
        maxlength="10"
        placeholder="e.g. C-01"
        autocomplete="off"
        :aria-invalid="error ? 'true' : undefined"
        aria-describedby="new-spot-error"
      />
      <button class="btn" type="submit" :disabled="saving">
        {{ saving ? 'Adding…' : 'Add spot' }}
      </button>
    </div>
    <p id="new-spot-error" class="error" role="alert">{{ error }}</p>
  </form>
</template>

<style scoped>
.add-form {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  max-width: 28rem;
  margin-top: var(--space-4);
}

label {
  font-weight: 600;
}

.row {
  display: flex;
  gap: var(--space-1);
}

input {
  flex: 1;
  min-width: 0;
  padding: 0.6rem 0.8rem;
  border: 1px solid var(--color-muted);
  border-radius: 8px;
  background: var(--color-surface);
  transition: border-color var(--transition);
}

input::placeholder {
  color: var(--color-text-muted);
}

input:hover,
input:focus {
  border-color: var(--color-accent);
}

input[aria-invalid='true'] {
  border-color: var(--color-danger);
}

.error {
  min-height: 1.5em; /* reserve space so the layout doesn't jump when an error appears */
  font-size: 0.875rem;
}
</style>
