<template>
  <div
    class="confirm-overlay"
    role="dialog"
    aria-modal="true"
    aria-labelledby="next-visit-title"
    @click.self="$emit('close')"
  >
    <div class="visit-dialog">
      <div class="visit-dialog-header">
        <div>
          <h2 id="next-visit-title">Next Visit</h2>
          <p>Choose an existing contact or register a first-time patient before the X-ray analysis.</p>
        </div>
        <button type="button" class="modal-close-btn" @click="$emit('close')">Close</button>
      </div>

      <div class="visit-choice-grid">
        <button
          type="button"
          :class="['visit-choice-btn', { active: mode === 'returning' }]"
          @click="mode = 'returning'"
        >
          <strong>Existing contact</strong>
          <span>Schedule the next visit for a patient saved before.</span>
        </button>

        <button
          type="button"
          :class="['visit-choice-btn', { active: mode === 'new' }]"
          @click="mode = 'new'"
        >
          <strong>New patient</strong>
          <span>Save a first-time patient intake with more information.</span>
        </button>
      </div>

      <div v-if="mode === 'returning'">
        <div v-if="patients.length === 0" class="empty-state">
          No patients are saved yet. Add an analysis before scheduling a returning patient.
        </div>

        <form v-else class="visit-form" @submit.prevent="submitVisit">
          <div class="visit-picker">
            <label class="form-group">
              <span>Search patient</span>
              <input
                v-model="patientSearch"
                type="search"
                placeholder="Type name or email..."
                autocomplete="off"
              />
            </label>

            <label class="form-group">
              <span>Next visit date</span>
              <input v-model="visitDate" type="date" :min="today" required />
            </label>

            <label class="form-group">
              <span>Next visit time</span>
              <input v-model="visitTime" type="time" min="09:00" max="18:00" step="1800" required />
              <small class="field-hint">Appointments are available from 09:00 AM to 06:00 PM with a 30-minute gap.</small>
            </label>
          </div>

          <div class="visit-search-results">
            <button
              v-for="patient in filteredPatients"
              :key="patient.id"
              type="button"
              :class="['visit-patient-option', { active: selectedPatientId === patient.id }]"
              @click="selectPatient(patient)"
            >
              <span class="activity-avatar">{{ initials(patient.name) }}</span>
              <span>
                <strong>{{ patient.name }}</strong>
                <small>{{ patient.email }}</small>
              </span>
            </button>

            <div v-if="filteredPatients.length === 0" class="empty-state compact">
              No patient found with this search.
            </div>
          </div>

          <section v-if="selectedPatient" class="visit-patient-card">
            <div class="visit-card-title">
              <div class="activity-avatar">{{ initials(selectedPatient.name) }}</div>
              <div>
                <h3>{{ selectedPatient.name }}</h3>
                <p>{{ selectedPatient.email }}</p>
              </div>
            </div>

            <div class="visit-info-grid">
              <div>
                <span>Age</span>
                <strong>{{ selectedPatient.age || '-' }}</strong>
              </div>
              <div>
                <span>Gender</span>
                <strong>{{ selectedPatient.gender || '-' }}</strong>
              </div>
              <div>
                <span>Last scan</span>
                <strong>{{ formatDate(selectedPatient.scan_date) }}</strong>
              </div>
              <div>
                <span>Current next visit</span>
                <strong>{{ formatAppointment(selectedPatient.scheduled_visit, selectedPatient.scheduled_visit_time) }}</strong>
              </div>
              <div>
                <span>Diagnosis</span>
                <strong>{{ selectedPatient.result || 'Pending' }}</strong>
              </div>
              <div>
                <span>Symptoms</span>
                <strong>{{ symptomSummary(selectedPatient) }}</strong>
              </div>
              <div>
                <span>Smoking</span>
                <strong>{{ selectedPatient.smoking || 'No' }}</strong>
              </div>
              <div>
                <span>Previous TB</span>
                <strong>{{ selectedPatient.previous_tb || 'No' }}</strong>
              </div>
            </div>
          </section>

          <p v-if="error" class="dialog-error">{{ error }}</p>

          <div class="confirm-actions">
            <button
              type="button"
              class="dialog-secondary-btn"
              :disabled="saving"
              @click="$emit('close')"
            >
              Cancel
            </button>
            <button type="submit" class="dialog-primary-btn" :disabled="saving || !selectedPatient">
              {{ saving ? 'Saving...' : 'Save Next Visit' }}
            </button>
          </div>
        </form>
      </div>

      <form v-else class="visit-form" @submit.prevent="submitFirstTimePatient">
        <div class="visit-section-title">First-time patient information</div>

        <div class="new-patient-grid">
          <label class="form-group">
            <span>Name</span>
            <input v-model="newPatient.name" type="text" placeholder="Enter patient name" required />
          </label>

          <label class="form-group">
            <span>Age</span>
            <input v-model="newPatient.age" type="number" min="0" placeholder="Enter age" required />
          </label>

          <label class="form-group">
            <span>Email</span>
            <input v-model="newPatient.email" type="email" placeholder="Enter email" required />
          </label>

          <label class="form-group">
            <span>Phone</span>
            <input v-model="newPatient.phone" type="tel" placeholder="Enter phone number" />
          </label>

          <label class="form-group">
            <span>Gender</span>
            <select v-model="newPatient.gender">
              <option value="">Select gender</option>
              <option value="Male">Male</option>
              <option value="Female">Female</option>
            </select>
          </label>

          <label class="form-group">
            <span>First visit date</span>
            <input v-model="newPatient.planned_visit" type="date" :min="today" required />
          </label>

          <label class="form-group">
            <span>First visit time</span>
            <input v-model="newPatient.planned_visit_time" type="time" min="09:00" max="18:00" step="1800" required />
            <small class="field-hint">Appointments are available from 09:00 AM to 06:00 PM with a 30-minute gap.</small>
          </label>

          <label class="form-group new-patient-wide">
            <span>Address</span>
            <input v-model="newPatient.address" type="text" placeholder="Enter address" />
          </label>

          <label class="form-group new-patient-wide">
            <span>Reason for visit</span>
            <input v-model="newPatient.visit_reason" type="text" placeholder="Consultation, screening, control..." />
          </label>

          <label class="form-group new-patient-wide">
            <span>Notes</span>
            <textarea v-model="newPatient.notes" rows="3" placeholder="Extra information before analysis"></textarea>
          </label>
        </div>

        <p v-if="error" class="dialog-error">{{ error }}</p>

        <div class="confirm-actions">
          <button
            type="button"
            class="dialog-secondary-btn"
            :disabled="saving"
            @click="$emit('close')"
          >
            Cancel
          </button>
          <button type="submit" class="dialog-primary-btn" :disabled="saving">
            {{ saving ? 'Saving...' : 'Save and Continue to Analysis' }}
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { computed, reactive, ref, watch } from 'vue'

const props = defineProps({
  patients: {
    type: Array,
    required: true,
  },
  saving: {
    type: Boolean,
    default: false,
  },
  error: {
    type: String,
    default: '',
  },
})

const emit = defineEmits(['close', 'save', 'save-new-patient'])

const defaultNewPatient = {
  name: '',
  age: '',
  email: '',
  phone: '',
  address: '',
  gender: '',
  visit_reason: '',
  planned_visit: '',
  planned_visit_time: '09:00',
  notes: '',
}

const mode = ref('returning')
const selectedPatientId = ref('')
const patientSearch = ref('')
const visitDate = ref('')
const visitTime = ref('09:00')
const today = formatDate(new Date())
const newPatient = reactive({ ...defaultNewPatient, planned_visit: today })

const filteredPatients = computed(() => {
  const term = patientSearch.value.trim().toLowerCase()

  if (!term) {
    return props.patients.slice(0, 6)
  }

  return props.patients.filter((patient) => {
    const searchable = `${patient.name || ''} ${patient.email || ''}`.toLowerCase()
    return searchable.includes(term)
  })
})

const selectedPatient = computed(() => {
  return props.patients.find((patient) => patient.id === Number(selectedPatientId.value)) || null
})

watch(
  () => props.patients,
  (patients) => {
    if (patients.length === 0) {
      mode.value = 'new'
    }
  },
  { immediate: true }
)

watch(selectedPatient, (patient) => {
  visitDate.value = patient?.scheduled_visit || today
  visitTime.value = patient?.scheduled_visit_time || '09:00'
})

watch(mode, (value) => {
  if (value === 'returning') {
    selectedPatientId.value = ''
    patientSearch.value = ''
    visitDate.value = today
    visitTime.value = '09:00'
    return
  }

  Object.assign(newPatient, { ...defaultNewPatient, planned_visit: today })
})

function selectPatient(patient) {
  selectedPatientId.value = patient.id
  patientSearch.value = `${patient.name || ''} ${patient.email || ''}`.trim()
  visitDate.value = patient.scheduled_visit || today
  visitTime.value = patient.scheduled_visit_time || '09:00'
}

function submitVisit() {
  if (!selectedPatient.value || !visitDate.value || !visitTime.value) {
    return
  }

  if (!isClinicTime(visitTime.value)) {
    return
  }

  emit('save', {
    patientId: selectedPatient.value.id,
    scheduledVisit: visitDate.value,
    scheduledVisitTime: visitTime.value,
  })
}

function submitFirstTimePatient() {
  if (!isClinicTime(newPatient.planned_visit_time)) {
    return
  }

  emit('save-new-patient', {
    ...newPatient,
    age: Number(newPatient.age),
  })
}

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

  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`
}

function formatAppointment(date, time) {
  const formattedDate = formatDate(date)
  return time ? `${formattedDate} at ${formatTime(time)}` : formattedDate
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

function symptomSummary(patient) {
  const symptoms = [
    ['Cough', patient.cough],
    ['Fever', patient.fever],
    ['Night sweats', patient.night_sweats],
    ['Weight loss', patient.weight_loss],
  ]
    .filter(([, value]) => value === 'Yes')
    .map(([label]) => label)

  return symptoms.length ? symptoms.join(', ') : 'No major symptoms'
}
</script>
