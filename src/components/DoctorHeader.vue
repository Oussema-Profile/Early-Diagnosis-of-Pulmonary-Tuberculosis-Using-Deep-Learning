<template>
  <header class="header">
    <div>
      <h1>{{ title }}</h1>
      <p>{{ subtitle }}</p>
    </div>
  </header>
</template>

<script setup>
defineProps({
  title: {
    type: String,
    default: 'Tuberculosis Detection Dashboard',
  },
  subtitle: {
    type: String,
    default: 'Private medical interface for doctors',
  },
})
</script>
