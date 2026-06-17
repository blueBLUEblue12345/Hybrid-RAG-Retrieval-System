<template>
  <span class="svg-icon" v-html="iconContent"></span>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  name: { type: String, required: true },
})

const iconModules = import.meta.glob('@/assets/icons/*.svg', { eager: true, query: '?raw', import: 'default' })

const iconContent = computed(() => {
  const path = `/src/assets/icons/${props.name}.svg`
  return iconModules[path] || ''
})
</script>

<style scoped>
.svg-icon { display: inline-flex; align-items: center; justify-content: center; }
.svg-icon :deep(svg) { width: 1em; height: 1em; fill: none; stroke: currentColor; }
</style>
