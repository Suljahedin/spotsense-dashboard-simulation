<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { getSpots, type Spot } from '../api/spots'
import SpotGrid from '../components/SpotGrid.vue'

const spots = ref<Spot[]>([])

onMounted(async () => {
  spots.value = await getSpots()
})
</script>

<template>
  <SpotGrid :spots="spots" />
</template>
