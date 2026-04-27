<template>
  <header class="header">
    <div>
      <h1>Tuberculosis Detection Dashboard</h1>
      <p>Private medical interface for doctors</p>
    </div>

    <nav class="top-nav" aria-label="Main navigation">
      <button
        v-for="item in navItems"
        :key="item.id"
        type="button"
        :class="{ active: activeView === item.id }"
        @click="$emit('change-view', item.id)"
      >
        {{ item.label }}
      </button>
      <button type="button" class="nav-action-btn" @click="$emit('open-visit-modal')">
        Next Visit
      </button>
    </nav>
  </header>
</template>

<script setup>
defineProps({
  activeView: {
    type: String,
    required: true,
  },
})

defineEmits(['change-view', 'open-visit-modal'])

const navItems = [
  { id: 'welcome', label: 'Home' },
  { id: 'analysis', label: 'New Analysis' },
  { id: 'results', label: 'Results' },
  { id: 'statistics', label: 'Statistics' },
  { id: 'contacts', label: 'Contacts' },
]
</script>
