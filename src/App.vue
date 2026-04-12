<template>
  <div class="app-container">
    <DoctorHeader
      :activeView="activeView"
      @change-view="changeView"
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
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import DoctorHeader from './components/DoctorHeader.vue'
import PatientForm from './components/PatientForm.vue'
import ResultCard from './components/ResultCard.vue'
import PatientTable from './components/PatientTable.vue'
import StatisticsCharts from './components/StatisticsCharts.vue'
import PatientContacts from './components/PatientContacts.vue'
import api from './services/api'

const activeView = ref('analysis')
const loading = ref(false)
const selectedFile = ref(null)
const latestResult = ref(null)
const patients = ref([])
const isEditing = ref(false)
const editingId = ref(null)
const formResetKey = ref(0)
const deleteDialogOpen = ref(false)
const pendingDeletePatient = ref(null)
const deleting = ref(false)
const deleteError = ref('')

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

  try {
    let response

    if (isEditing.value) {
      response = await api.put(`/update/${editingId.value}`, fd)
    } else {
      response = await api.post('/predict', fd)
    }

    await fetchPatients()
    resetForm()
    isEditing.value = false
    editingId.value = null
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
    await fetchPatients()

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
  selectedFile.value = null
  formResetKey.value += 1
}

function handleCancel() {
  isEditing.value = false
  editingId.value = null
  resetForm()
  latestResult.value = null
}

onMounted(() => {
  fetchPatients()
})
</script>
