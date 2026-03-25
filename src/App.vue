<template>
  <div class="app-container">
    <DoctorHeader />

    <main class="main-content">
      <PatientForm
        :formData="formData"
        :loading="loading"
        :isEditing="isEditing"
        @submit="handleSubmit"
        @file-selected="handleFileSelected"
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
import api from './services/api'

const loading = ref(false)
const selectedFile = ref(null)
const latestResult = ref(null)
const patients = ref([])
const isEditing = ref(false)
const editingId = ref(null)

const formData = reactive({
  name: '',
  age: '',
  email: '',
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
  if (!selectedFile.value && !isEditing.value) {
    alert('Please select an X-ray image.')
    return
  }

  loading.value = true

  try {
    const multipartData = new FormData()
    multipartData.append('name', data.name)
    multipartData.append('age', data.age)
    multipartData.append('email', data.email)
    multipartData.append("file", imageFile);
    if (selectedFile.value) {
      multipartData.append('file', selectedFile.value)
    }
    await fetch("http://127.0.0.1:8000/predict", {
  method: "POST",
  body: formData
  });

    let response

    if (isEditing.value) {
      response = await api.put(`/patients/${editingId.value}`, multipartData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      isEditing.value = false
      editingId.value = null
    } else {
      response = await api.post('/predict', multipartData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
    }

    latestResult.value = response.data
    resetForm()
    await fetchPatients()
  } catch (error) {
    console.error('Error submitting form:', error)
    alert('An error occurred while processing the request.')
  } finally {
    loading.value = false
  }
}

function handleEdit(patient) {
  formData.name = patient.name
  formData.age = patient.age
  formData.email = patient.email
  latestResult.value = patient
  isEditing.value = true
  editingId.value = patient.id
}

async function handleDelete(id) {
  try {
    await api.delete(`/patients/${id}`)
    await fetchPatients()
  } catch (error) {
    console.error('Error deleting patient:', error)
    alert('Failed to delete patient.')
  }
}

function resetForm() {
  formData.name = ''
  formData.age = ''
  formData.email = ''
  selectedFile.value = null
}

onMounted(() => {
  fetchPatients()
})
</script>