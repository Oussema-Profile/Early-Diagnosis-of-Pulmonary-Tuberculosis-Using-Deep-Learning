<template>
  <div class="app-container">
    <DoctorHeader
      :activeView="activeView"
      @change-view="changeView"
      @open-visit-modal="openVisitModal"
    />

    <main class="main-content">
      <section v-if="activeView === 'analysis'" class="page-stack">
        <PatientForm
          :resetKey="formResetKey"
          :formData="formData"
          :loading="loading"
          :isEditing="isEditing"
          @submit="handleSubmit"
          @file-selected="handleFileSelected"
          @cancel="handleCancel"
        />

        <ResultCard :result="latestResult" />
      </section>

      <WelcomeDashboard
        v-else-if="activeView === 'welcome'"
        :patients="patients"
        :dashboard="dashboardSummary"
        @change-view="changeView"
        @appointment-selected="handleAppointmentSelected"
        @appointment-delete="handleAppointmentDelete"
        @appointment-reschedule="handleAppointmentReschedule"
      />

      <PatientTable
        v-else-if="activeView === 'results'"
        :patients="patients"
        @edit="handleEdit"
        @delete="handleDelete"
      />

      <StatisticsCharts
        v-else-if="activeView === 'statistics'"
        :patients="patients"
      />

      <PatientContacts
        v-else-if="activeView === 'contacts'"
        :patients="patients"
        :scheduleError="visitError"
        @visit-updated="handleVisitUpdated"
      />
    </main>

    <div
      v-if="deleteDialogOpen"
      class="confirm-overlay"
      role="dialog"
      aria-modal="true"
      aria-labelledby="delete-dialog-title"
      @click.self="closeDeleteDialog"
    >
      <div class="confirm-dialog">
        <div class="confirm-icon">!</div>
        <div class="confirm-copy">
          <h2 id="delete-dialog-title">Delete patient record?</h2>
          <p>
            This will remove
            <strong>{{ pendingDeletePatient?.name || 'this patient' }}</strong>
            and the linked X-ray image from the saved analyses.
          </p>
          <p v-if="deleteError" class="dialog-error">{{ deleteError }}</p>
        </div>

        <div class="confirm-actions">
          <button
            type="button"
            class="dialog-secondary-btn"
            :disabled="deleting"
            @click="closeDeleteDialog"
          >
            Cancel
          </button>
          <button
            type="button"
            class="dialog-danger-btn"
            :disabled="deleting"
            @click="confirmDelete"
          >
            {{ deleting ? 'Deleting...' : 'Delete' }}
          </button>
        </div>
      </div>
    </div>

    <NextVisitModal
      v-if="visitDialogOpen"
      :patients="patients"
      :saving="savingVisit"
      :error="visitError"
      @close="closeVisitModal"
      @save="handleVisitUpdated"
      @save-new-patient="handleFirstTimePatientCreated"
    />
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import DoctorHeader from './components/DoctorHeader.vue'
import WelcomeDashboard from './components/WelcomeDashboard.vue'
import NextVisitModal from './components/NextVisitModal.vue'
import PatientForm from './components/PatientForm.vue'
import ResultCard from './components/ResultCard.vue'
import PatientTable from './components/PatientTable.vue'
import StatisticsCharts from './components/StatisticsCharts.vue'
import PatientContacts from './components/PatientContacts.vue'
import api from './services/api'

const activeView = ref('welcome')
const loading = ref(false)
const selectedFile = ref(null)
const latestResult = ref(null)
const patients = ref([])
const dashboardSummary = ref(null)
const isEditing = ref(false)
const editingId = ref(null)
const formResetKey = ref(0)
const deleteDialogOpen = ref(false)
const pendingDeletePatient = ref(null)
const deleting = ref(false)
const deleteError = ref('')
const visitDialogOpen = ref(false)
const savingVisit = ref(false)
const visitError = ref('')
const pendingFirstTimePatientId = ref(null)
const pendingReturningVisitPatientId = ref(null)

const formData = reactive({
  name: '',
  age: '',
  email: '',
  gender: '',
  cough: 'No',
  fever: 'No',
  night_sweats: 'No',
  weight_loss: 'No',
  smoking: 'No',
  previous_tb: 'No',
  contact_with_tb_patient: 'No',
  scan_date: '',
})

function changeView(view) {
  activeView.value = view

  if (view !== 'analysis') {
    latestResult.value = null
  }

  if (view === 'welcome') {
    refreshDashboard()
  }
}

function handleFileSelected(file) {
  selectedFile.value = file
}

async function fetchPatients() {
  try {
    const response = await api.get('/patients')
    patients.value = response.data
  } catch (error) {
    console.error('Error fetching patients:', error)
  }
}

async function fetchDashboardSummary() {
  try {
    const response = await api.get('/dashboard-summary')
    dashboardSummary.value = response.data
  } catch (error) {
    console.error('Error fetching dashboard summary:', error)
  }
}

async function refreshDashboard() {
  await Promise.all([fetchPatients(), fetchDashboardSummary()])
}

async function handleSubmit(data) {
  loading.value = true

  const fd = new FormData()
  fd.append('name', data.name)
  fd.append('age', data.age)
  fd.append('email', data.email)
  fd.append('gender', data.gender || '')
  fd.append('cough', data.cough)
  fd.append('fever', data.fever)
  fd.append('night_sweats', data.night_sweats)
  fd.append('weight_loss', data.weight_loss)
  fd.append('smoking', data.smoking)
  fd.append('previous_tb', data.previous_tb)
  fd.append('contact_with_tb_patient', data.contact_with_tb_patient)
  fd.append('scan_date', data.scan_date || '')

  if (selectedFile.value) {
    fd.append('file', selectedFile.value)
  }

  if (!isEditing.value && pendingFirstTimePatientId.value) {
    fd.append('first_time_patient_id', pendingFirstTimePatientId.value)
  }

  if (!isEditing.value && pendingReturningVisitPatientId.value) {
    fd.append('source_patient_id', pendingReturningVisitPatientId.value)
  }

  try {
    let response

    if (isEditing.value) {
      response = await api.put(`/update/${editingId.value}`, fd)
    } else {
      response = await api.post('/predict', fd)
    }

    await refreshDashboard()
    resetForm()
    isEditing.value = false
    editingId.value = null
    pendingFirstTimePatientId.value = null
    pendingReturningVisitPatientId.value = null
    latestResult.value = null
    activeView.value = 'results'
  } catch (error) {
    console.error('Error saving patient:', error)
  } finally {
    loading.value = false
  }
}

function handleEdit(patient) {
  formData.name = patient.name
  formData.age = patient.age
  formData.email = patient.email
  formData.gender = patient.gender || ''
  formData.cough = patient.cough || 'No'
  formData.fever = patient.fever || 'No'
  formData.night_sweats = patient.night_sweats || 'No'
  formData.weight_loss = patient.weight_loss || 'No'
  formData.smoking = patient.smoking || 'No'
  formData.previous_tb = patient.previous_tb || 'No'
  formData.contact_with_tb_patient = patient.contact_with_tb_patient || 'No'
  formData.scan_date = patient.scan_date || ''
  latestResult.value = { ...patient }
  isEditing.value = true
  editingId.value = patient.id
  selectedFile.value = null
  activeView.value = 'analysis'
}

function handleDelete(id) {
  pendingDeletePatient.value = patients.value.find((patient) => patient.id === id) || { id }
  deleteError.value = ''
  deleteDialogOpen.value = true
}

function closeDeleteDialog() {
  if (deleting.value) {
    return
  }

  deleteDialogOpen.value = false
  pendingDeletePatient.value = null
  deleteError.value = ''
}

async function confirmDelete() {
  if (!pendingDeletePatient.value) {
    return
  }

  const id = pendingDeletePatient.value.id
  deleting.value = true
  deleteError.value = ''

  try {
    await api.delete(`/patients/${id}`)
    await refreshDashboard()

    if (editingId.value === id) {
      handleCancel()
    }

    deleteDialogOpen.value = false
    pendingDeletePatient.value = null
  } catch (error) {
    console.error('Error deleting patient:', error)
    deleteError.value = 'Failed to delete patient. Please try again.'
  } finally {
    deleting.value = false
  }
}

function updatePatientInList(updatedPatient) {
  patients.value = patients.value.map((patient) => {
    return patient.id === updatedPatient.id ? updatedPatient : patient
  })
}

function apiErrorMessage(error, fallback) {
  return error?.response?.data?.detail || fallback
}

async function handleVisitUpdated({ patientId, scheduledVisit, scheduledVisitTime }) {
  savingVisit.value = true
  visitError.value = ''

  try {
    const response = await api.patch(`/patients/${patientId}/scheduled-visit`, {
      scheduled_visit: scheduledVisit || null,
      scheduled_visit_time: scheduledVisitTime || null,
    })
    updatePatientInList(response.data)
    await refreshDashboard()

    if (visitDialogOpen.value) {
      closeVisitModal()
    }
  } catch (error) {
    console.error('Error saving scheduled visit:', error)
    visitError.value = apiErrorMessage(error, 'Failed to save the next visit. Please try again.')
  } finally {
    savingVisit.value = false
  }
}

async function handleFirstTimePatientCreated(patient) {
  savingVisit.value = true
  visitError.value = ''

  try {
    const response = await api.post('/first-time-patients', patient)
    prefillAnalysisFromFirstTimePatient(response.data)
    await fetchDashboardSummary()
    savingVisit.value = false
    closeVisitModal()
    activeView.value = 'analysis'
  } catch (error) {
    console.error('Error saving first-time patient:', error)
    visitError.value = apiErrorMessage(error, 'Failed to save the new patient intake. Please try again.')
  } finally {
    savingVisit.value = false
  }
}

function openVisitModal() {
  visitError.value = ''
  visitDialogOpen.value = true
}

function closeVisitModal() {
  if (savingVisit.value) {
    return
  }

  visitDialogOpen.value = false
  visitError.value = ''
}

function resetForm() {
  formData.name = ''
  formData.age = ''
  formData.email = ''
  formData.gender = ''
  formData.cough = 'No'
  formData.fever = 'No'
  formData.night_sweats = 'No'
  formData.weight_loss = 'No'
  formData.smoking = 'No'
  formData.previous_tb = 'No'
  formData.contact_with_tb_patient = 'No'
  formData.scan_date = ''
  pendingFirstTimePatientId.value = null
  pendingReturningVisitPatientId.value = null
  selectedFile.value = null
  formResetKey.value += 1
}

function handleCancel() {
  isEditing.value = false
  editingId.value = null
  pendingFirstTimePatientId.value = null
  pendingReturningVisitPatientId.value = null
  resetForm()
  latestResult.value = null
}

function prefillAnalysisFromFirstTimePatient(patient) {
  formResetKey.value += 1
  formData.name = patient.name || ''
  formData.age = patient.age || ''
  formData.email = patient.email || ''
  formData.gender = patient.gender || ''
  formData.cough = 'No'
  formData.fever = 'No'
  formData.night_sweats = 'No'
  formData.weight_loss = 'No'
  formData.smoking = 'No'
  formData.previous_tb = 'No'
  formData.contact_with_tb_patient = 'No'
  formData.scan_date = todayKey()
  pendingFirstTimePatientId.value = patient.id
  pendingReturningVisitPatientId.value = null
  selectedFile.value = null
  latestResult.value = null
  isEditing.value = false
  editingId.value = null
}

function prefillAnalysisFromReturningPatient(patient) {
  formResetKey.value += 1
  formData.name = patient.name || ''
  formData.age = patient.age || ''
  formData.email = patient.email || ''
  formData.gender = patient.gender || ''
  formData.cough = patient.cough || 'No'
  formData.fever = patient.fever || 'No'
  formData.night_sweats = patient.night_sweats || 'No'
  formData.weight_loss = patient.weight_loss || 'No'
  formData.smoking = patient.smoking || 'No'
  formData.previous_tb = patient.previous_tb || 'No'
  formData.contact_with_tb_patient = patient.contact_with_tb_patient || 'No'
  formData.scan_date = todayKey()
  pendingFirstTimePatientId.value = null
  pendingReturningVisitPatientId.value = patient.id
  selectedFile.value = null
  latestResult.value = null
  isEditing.value = false
  editingId.value = null
}

async function handleAppointmentSelected(appointment) {
  if (appointment.type === 'first_time') {
    try {
      const response = await api.get(`/first-time-patients/${appointment.patient_id}`)
      prefillAnalysisFromFirstTimePatient(response.data)
    } catch (error) {
      console.error('Error loading first-time appointment:', error)
      prefillAnalysisFromFirstTimePatient(appointment)
    }
  } else {
    const patient = patients.value.find((item) => item.id === appointment.patient_id)
    if (!patient) {
      return
    }

    prefillAnalysisFromReturningPatient(patient)
  }

  activeView.value = 'analysis'
}

async function handleAppointmentDelete(appointment) {
  try {
    if (appointment.type === 'first_time') {
      await api.delete(`/first-time-patients/${appointment.patient_id}`)
    } else {
      await api.delete(`/patients/${appointment.patient_id}`)
    }

    await refreshDashboard()
  } catch (error) {
    console.error('Error deleting missed appointment:', error)
  }
}

async function handleAppointmentReschedule({ appointment, date, time }) {
  try {
    if (appointment.type === 'first_time') {
      await api.patch(`/first-time-patients/${appointment.patient_id}/planned-visit`, {
        planned_visit: date,
        planned_visit_time: time || null,
      })
    } else {
      await api.patch(`/patients/${appointment.patient_id}/scheduled-visit`, {
        scheduled_visit: date,
        scheduled_visit_time: time || null,
      })
    }

    await refreshDashboard()
  } catch (error) {
    console.error('Error rescheduling missed appointment:', error)
    visitError.value = apiErrorMessage(error, 'Failed to reschedule the appointment. Please try again.')
  }
}

function todayKey() {
  const today = new Date()
  return `${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, '0')}-${String(today.getDate()).padStart(2, '0')}`
}

onMounted(() => {
  refreshDashboard()
})
</script>
