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

    <p v-if="scheduleError" class="dialog-error">{{ scheduleError }}</p>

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
          <strong v-if="patient.scheduled_visit">
            {{ formatAppointment(patient.scheduled_visit, patient.scheduled_visit_time) }}
          </strong>
          <button
            v-if="editingVisitId !== patient.id"
            type="button"
            class="schedule-btn"
            @click="startScheduling(patient.id)"
          >
            {{ patient.scheduled_visit ? 'Change date' : 'Fix date' }}
          </button>
          <input
            v-else
            :value="patient.scheduled_visit || today"
            type="date"
            class="visit-date-input"
            :min="today"
            @change="draftVisitDate = $event.target.value"
          />
          <input
            v-if="editingVisitId === patient.id"
            v-model="draftVisitTime"
            type="time"
            min="09:00"
            max="18:00"
            step="1800"
            class="visit-time-input"
          />
          <button
            v-if="editingVisitId === patient.id"
            type="button"
            class="schedule-btn"
            @click="saveVisitDate(patient.id)"
          >
            Save
          </button>
        </div>

        <span class="contact-result">{{ patient.result || 'Pending' }}</span>
      </article>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'

const props = defineProps({
  patients: {
    type: Array,
    required: true,
  },
  scheduleError: {
    type: String,
    default: '',
  },
})

const searchTerm = ref('')
const editingVisitId = ref(null)
const draftVisitDate = ref('')
const draftVisitTime = ref('09:00')
const today = new Date().toISOString().slice(0, 10)
const emit = defineEmits(['visit-updated'])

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

function formatAppointment(date, time) {
  return time ? `${formatDate(date)} at ${formatTime(time)}` : formatDate(date)
}

function startScheduling(patientId) {
  const patient = props.patients.find((item) => item.id === patientId)
  editingVisitId.value = patientId
  draftVisitDate.value = patient?.scheduled_visit || today
  draftVisitTime.value = patient?.scheduled_visit_time || '09:00'
}

function saveVisitDate(patientId) {
  if (!draftVisitDate.value) {
    editingVisitId.value = null
    return
  }

  if (!isClinicTime(draftVisitTime.value)) {
    return
  }

  emit('visit-updated', {
    patientId,
    scheduledVisit: draftVisitDate.value,
    scheduledVisitTime: draftVisitTime.value,
  })
  editingVisitId.value = null
}

function isClinicTime(value) {
  return value >= '09:00' && value <= '18:00'
}

function formatTime(value) {
  const [hourPart, minutePart = '00'] = String(value).split(':')
  const hours = Number(hourPart)
  const minutes = Number(minutePart)

  if (Number.isNaN(hours) || Number.isNaN(minutes)) {
    return value
  }

  const period = hours >= 12 ? 'PM' : 'AM'
  const displayHour = hours % 12 || 12
  return `${String(displayHour).padStart(2, '0')}:${String(minutes).padStart(2, '0')} ${period}`
}
</script>
