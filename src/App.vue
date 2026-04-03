<template>
  <WelcomePage
    v-if="currentView === 'welcome'"
    @start-analysis="currentView = 'analysis'"
  />

  <div v-else class="app-container">
    <DoctorHeader />

    <main class="main-content">
      <div class="dashboard-topbar">
        <button type="button" class="secondary-outline-btn" @click="currentView = 'welcome'">
          Back To Welcome Page
        </button>
      </div>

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

      <PatientTable
        :patients="patients"
        @edit="handleEdit"
        @delete="handleDelete"
      />
    </main>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import DoctorHeader from './components/DoctorHeader.vue'
import PatientForm from './components/PatientForm.vue'
import ResultCard from './components/ResultCard.vue'
import PatientTable from './components/PatientTable.vue'
import WelcomePage from './components/WelcomePage.vue'
import api from './services/api'

const currentView = ref('welcome')
const loading = ref(false)
const selectedFile = ref(null)
const latestResult = ref(null)
const patients = ref([])
const isEditing = ref(false)
const editingId = ref(null)
const formResetKey = ref(0)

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

    latestResult.value = response.data
    currentView.value = 'analysis'

    await fetchPatients()
    resetForm()
    isEditing.value = false
    editingId.value = null
  } catch (error) {
    console.error('Error saving patient:', error)
  } finally {
    loading.value = false
  }
}

function handleEdit(patient) {
  currentView.value = 'analysis'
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
}

async function handleDelete(id) {
  const confirmed = window.confirm('Are you sure you want to delete this patient and the image?')
  if (!confirmed) {
    return
  }

  try {
    await api.delete(`/patients/${id}`)
    await fetchPatients()

    if (editingId.value === id) {
      handleCancel()
    }
  } catch (error) {
    console.error('Error deleting patient:', error)
    alert('Failed to delete patient.')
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
