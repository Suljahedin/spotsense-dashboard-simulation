<script setup lang="ts">
defineProps<{ id: number }>()
</script>

<template>
  <h1>Spot {{ id }}</h1>
  <RouterLink to="/">← Back to dashboard</RouterLink>
</template>
