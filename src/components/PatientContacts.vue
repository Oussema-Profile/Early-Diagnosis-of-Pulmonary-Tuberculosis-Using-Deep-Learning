<template>
  <div class="card">
    <div class="contacts-header">
      <div>
        <h2 class="section-title">Patient Contacts</h2>
        <p class="muted-text">Search patients, contact details, last visit, and schedule a new visit.</p>
      </div>

      <input
        v-model="searchTerm"
        class="search-input"
        type="search"
        placeholder="Search by patient name..."
      />
    </div>

    <div v-if="filteredPatients.length === 0" class="empty-state">
      No matching patient contacts.
    </div>

    <div v-else class="contact-list">
      <article v-for="patient in filteredPatients" :key="patient.id" class="contact-item">
        <div class="contact-avatar">{{ initials(patient.name) }}</div>

        <div class="contact-main">
          <strong>{{ patient.name }}</strong>
          <span>{{ patient.email }}</span>
        </div>

        <div class="contact-meta">
          <span>Last visit</span>
          <strong>{{ formatDate(patient.scan_date) }}</strong>
        </div>

        <div class="contact-schedule">
          <span>New visit</span>
          <strong v-if="scheduledVisits[patient.id]">{{ formatDate(scheduledVisits[patient.id]) }}</strong>
          <button
            v-if="editingVisitId !== patient.id"
            type="button"
            class="schedule-btn"
            @click="startScheduling(patient.id)"
          >
            {{ scheduledVisits[patient.id] ? 'Change date' : 'Fix date' }}
          </button>
          <input
            v-else
            :value="scheduledVisits[patient.id] || today"
            type="date"
            class="visit-date-input"
            :min="today"
            @change="saveVisitDate(patient.id, $event.target.value)"
            @blur="editingVisitId = null"
          />
        </div>

        <span class="contact-result">{{ patient.result || 'Pending' }}</span>
      </article>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'

const props = defineProps({
  patients: {
    type: Array,
    required: true,
  },
})

const searchTerm = ref('')
const editingVisitId = ref(null)
const scheduledVisits = ref({})
const today = new Date().toISOString().slice(0, 10)

const filteredPatients = computed(() => {
  const term = searchTerm.value.trim().toLowerCase()

  if (!term) {
    return props.patients
  }

  return props.patients.filter((patient) => {
    return String(patient.name || '').toLowerCase().includes(term)
  })
})

function initials(name) {
  return String(name || 'P')
    .split(' ')
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0])
    .join('')
    .toUpperCase()
}

function formatDate(value) {
  if (!value) {
    return 'Not set'
  }

  const date = new Date(value)
  if (Number.isNaN(date.getTime())) {
    return 'Not set'
  }

  return date.toLocaleDateString()
}

function startScheduling(patientId) {
  editingVisitId.value = patientId
}

function saveVisitDate(patientId, value) {
  if (!value) {
    editingVisitId.value = null
    return
  }

  scheduledVisits.value = {
    ...scheduledVisits.value,
    [patientId]: value,
  }
  editingVisitId.value = null
}

onMounted(() => {
  const savedVisits = window.localStorage.getItem('patientScheduledVisits')

  if (savedVisits) {
    try {
      scheduledVisits.value = JSON.parse(savedVisits)
    } catch (error) {
      scheduledVisits.value = {}
    }
  }
})

watch(
  scheduledVisits,
  (value) => {
    window.localStorage.setItem('patientScheduledVisits', JSON.stringify(value))
  },
  { deep: true }
)
</script>
