<template>
  <WelcomePage
    v-if="currentView === 'welcome'"
    :doctors="doctorDirectory"
    :currentUser="currentUser"
    :authMode="authMode"
    :authRole="authRole"
    :authForm="authForm"
    :authLoading="authLoading"
    :authMessage="authMessage"
    :showAuthOverlay="showAuthOverlay"
    @open-patient="handleOpenPatient"
    @open-doctor="openDoctorDashboard"
    @open-report="currentView = 'report'"
    @set-auth-mode="openAuthOverlay($event)"
    @set-auth-role="authRole = $event"
    @update-auth-field="updateAuthField"
    @login="handleLogin"
    @signup="handleSignup"
    @logout="handleLogout"
    @close-auth="showAuthOverlay = false"
  />

  <PatientPortal
    v-else-if="currentView === 'patient'"
    :doctors="doctorDirectory"
    :appointmentSlots="appointmentSlots"
    :formData="formData"
    :loading="loading"
    :resetKey="formResetKey"
    :isEditing="isEditing"
    :patients="assignedCases"
    :latestResult="latestResultWithWorkflow"
    :selectedDoctorId="selectedDoctorId"
    :selectedAppointment="selectedAppointment"
    @back="currentView = 'welcome'"
    @submit="handleSubmit"
    @file-selected="handleFileSelected"
    @cancel="handleCancel"
    @edit="handleEdit"
    @delete="handleDelete"
    @update:doctorId="selectedDoctorId = Number($event)"
    @update:appointment="selectedAppointment = $event"
    @open-report="currentView = 'report'"
  />

  <DoctorDashboard
    v-else-if="currentView === 'doctor'"
    :doctors="doctorDirectory"
    :currentDoctorId="currentDoctorId"
    :cases="doctorCases"
    :selectedCaseId="selectedCaseId"
    :selectedCase="selectedDoctorCase"
    :reviewForm="reviewForm"
    @back="currentView = 'welcome'"
    @select-doctor="currentDoctorId = Number($event)"
    @select-case="selectedCaseId = $event"
    @update-review="updateReviewField"
    @save-review="saveDoctorReview"
    @open-report="currentView = 'report'"
  />

  <MedicalReportPage
    v-else
    :reportCase="latestCase"
    @back="currentView = 'welcome'"
    @open-patient="currentView = 'patient'"
  />
</template>

<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue'
import WelcomePage from './components/WelcomePage.vue'
import PatientPortal from './components/PatientPortal.vue'
import DoctorDashboard from './components/DoctorDashboard.vue'
import MedicalReportPage from './components/MedicalReportPage.vue'
import api from './services/api'

const appointmentSlots = ['2026-04-05 15:00', '2026-04-06 09:30', '2026-04-06 13:30', '2026-04-07 10:00']
const symptomFields = ['cough', 'fever', 'night_sweats', 'weight_loss', 'smoking', 'previous_tb', 'contact_with_tb_patient']

const currentView = ref('welcome')
const currentDoctorId = ref(null)
const selectedDoctorId = ref(null)
const selectedAppointment = ref(appointmentSlots[1])
const selectedCaseId = ref(null)
const formResetKey = ref(0)
const loading = ref(false)
const authLoading = ref(false)
const isEditing = ref(false)
const editingId = ref(null)
const selectedFile = ref(null)
const latestResultId = ref(null)
const patients = ref([])
const doctorDirectory = ref([])
const currentUser = ref(null)
const authMode = ref('login')
const authRole = ref('patient')
const authMessage = ref('')
const showAuthOverlay = ref(false)

const authForm = reactive({
  name: '',
  email: '',
  password: '',
})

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

const reviews = reactive({})

const reviewForm = reactive({
  status: 'Pending doctor validation',
  diagnosis: 'Doctor review pending.',
  notes: 'Clinical review should correlate AI output with examination and confirmatory tests.',
  followUp: 'Attend the booked consultation and follow laboratory or radiology instructions from the doctor.',
})

const assignedCases = computed(() =>
  patients.value.map((patient) => ({
    ...patient,
    assignedDoctor: patient.doctor || doctorDirectory.value.find((doctor) => doctor.id === patient.doctor_id) || null,
    appointment: patient.appointment_datetime || '',
    review: reviews[patient.id] || defaultReview(patient),
    priority: getPriority(patient),
  }))
)

const doctorCases = computed(() =>
  assignedCases.value.filter((patient) => patient.assignedDoctor?.id === currentDoctorId.value)
)

const selectedDoctorCase = computed(() =>
  doctorCases.value.find((patient) => patient.id === selectedCaseId.value) || doctorCases.value[0] || null
)

const latestCase = computed(() =>
  assignedCases.value.find((patient) => patient.id === latestResultId.value) || assignedCases.value[0] || null
)

const latestResultWithWorkflow = computed(() => latestCase.value)

watch(selectedDoctorCase, (caseItem) => {
  if (!caseItem) return
  reviewForm.status = caseItem.review.status
  reviewForm.diagnosis = caseItem.review.diagnosis
  reviewForm.notes = caseItem.review.notes
  reviewForm.followUp = caseItem.review.followUp
})

watch(currentUser, async (user) => {
  if (!user) {
    patients.value = []
    resetForm()
    return
  }

  if (user.role === 'doctor') {
    currentDoctorId.value = user.id
  }

  resetForm()
  await fetchPatients()
})

async function fetchDoctors() {
  try {
    const response = await api.get('/doctors')
    doctorDirectory.value = response.data
    if (!selectedDoctorId.value && response.data.length > 0) {
      selectedDoctorId.value = response.data[0].id
    }
    if (!currentDoctorId.value && response.data.length > 0) {
      currentDoctorId.value = response.data[0].id
    }
  } catch (error) {
    console.error('Error fetching doctors:', error)
  }
}

async function fetchPatients() {
  if (!currentUser.value) {
    patients.value = []
    return
  }

  try {
    const params = currentUser.value.role === 'doctor'
      ? { doctor_id: currentUser.value.id }
      : { patient_user_id: currentUser.value.id }
    const response = await api.get('/patients', { params })
    patients.value = response.data
    hydrateReviews(response.data)
    if (!selectedCaseId.value && response.data.length > 0) {
      selectedCaseId.value = response.data[0].id
    }
  } catch (error) {
    console.error('Error fetching patients:', error)
  }
}

function hydrateReviews(list) {
  list.forEach((patient) => {
    if (!reviews[patient.id]) {
      reviews[patient.id] = defaultReview(patient)
    }
  })
}

function updateAuthField({ field, value }) {
  authForm[field] = value
}

async function handleLogin() {
  authLoading.value = true
  authMessage.value = ''

  try {
    const response = await api.post('/auth/login', {
      email: authForm.email,
      password: authForm.password,
      role: authRole.value,
    })
    currentUser.value = response.data
    authMessage.value = `${response.data.role} login successful.`
    showAuthOverlay.value = false
    resetAuthForm()

    if (response.data.role === 'doctor') {
      currentView.value = 'doctor'
    }
  } catch (error) {
    authMessage.value = error.response?.data?.detail || 'Login failed.'
  } finally {
    authLoading.value = false
  }
}

async function handleSignup() {
  if (authRole.value !== 'patient') {
    authMessage.value = 'Doctors must use an existing account from the database.'
    return
  }

  authLoading.value = true
  authMessage.value = ''

  try {
    const response = await api.post('/auth/signup', {
      name: authForm.name,
      email: authForm.email,
      password: authForm.password,
      role: 'patient',
    })
    currentUser.value = response.data
    authMessage.value = 'Patient account created successfully.'
    showAuthOverlay.value = false
    resetAuthForm()
  } catch (error) {
    authMessage.value = error.response?.data?.detail || 'Signup failed.'
  } finally {
    authLoading.value = false
  }
}

function handleLogout() {
  currentUser.value = null
  currentView.value = 'welcome'
  selectedCaseId.value = null
  latestResultId.value = null
  authMessage.value = ''
  showAuthOverlay.value = false
}

function openAuthOverlay(mode) {
  if (authRole.value === 'doctor' && mode === 'signup') {
    authMessage.value = 'Doctor accounts are created by admin only. Please use doctor login.'
    authMode.value = 'login'
    showAuthOverlay.value = true
    return
  }

  authMode.value = mode
  showAuthOverlay.value = true
}

function handleOpenPatient(doctorId) {
  if (!currentUser.value || currentUser.value.role !== 'patient') {
    authRole.value = 'patient'
    openAuthOverlay('login')
    authMessage.value = 'Please log in or sign up as a patient before booking a visit.'
    return
  }

  selectedDoctorId.value = Number(doctorId) || selectedDoctorId.value || doctorDirectory.value[0]?.id || null
  currentView.value = 'patient'
}

function openDoctorDashboard() {
  if (!currentUser.value || currentUser.value.role !== 'doctor') {
    authRole.value = 'doctor'
    openAuthOverlay('login')
    authMessage.value = 'Please log in as a doctor to access the dashboard.'
    return
  }

  currentDoctorId.value = currentUser.value.id
  currentView.value = 'doctor'
}

function handleFileSelected(file) {
  selectedFile.value = file
}

async function handleSubmit(payload) {
  if (!currentUser.value || currentUser.value.role !== 'patient') {
    authMessage.value = 'Only logged-in patients can submit a booking and screening.'
    currentView.value = 'welcome'
    return
  }

  loading.value = true
  const fd = new FormData()

  Object.entries(payload).forEach(([key, value]) => {
    fd.append(key, value || '')
  })

  fd.append('doctor_id', String(selectedDoctorId.value))
  fd.append('patient_user_id', String(currentUser.value.id))
  fd.append('appointment_datetime', selectedAppointment.value)

  if (selectedFile.value) {
    fd.append('file', selectedFile.value)
  }

  try {
    const response = isEditing.value
      ? await api.put(`/update/${editingId.value}`, fd)
      : await api.post('/predict', fd)

    const caseId = response.data.id || editingId.value
    latestResultId.value = caseId
    reviews[caseId] = defaultReview(response.data)

    await fetchPatients()
    selectedCaseId.value = caseId
    currentDoctorId.value = Number(selectedDoctorId.value)
    currentView.value = 'report'
    isEditing.value = false
    editingId.value = null
    resetForm()
  } catch (error) {
    console.error('Error saving patient:', error)
  } finally {
    loading.value = false
  }
}

function handleEdit(patient) {
  currentView.value = 'patient'
  selectedDoctorId.value = patient.assignedDoctor?.id || selectedDoctorId.value
  selectedAppointment.value = patient.appointment || appointmentSlots[0]
  editingId.value = patient.id
  isEditing.value = true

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
  latestResultId.value = patient.id
  selectedFile.value = null
}

async function handleDelete(id) {
  const confirmed = window.confirm('Are you sure you want to delete this patient record?')
  if (!confirmed) return

  try {
    await api.delete(`/patients/${id}`)
    delete reviews[id]

    if (latestResultId.value === id) latestResultId.value = null
    if (selectedCaseId.value === id) selectedCaseId.value = null

    await fetchPatients()
  } catch (error) {
    console.error('Error deleting patient:', error)
  }
}

function updateReviewField({ field, value }) {
  reviewForm[field] = value
}

function saveDoctorReview() {
  if (!selectedDoctorCase.value) return

  reviews[selectedDoctorCase.value.id] = {
    status: reviewForm.status,
    diagnosis: reviewForm.diagnosis,
    notes: reviewForm.notes,
    followUp: reviewForm.followUp,
  }

  latestResultId.value = selectedDoctorCase.value.id
  currentView.value = 'report'
}

function getPriority(patient) {
  const positiveResult = String(patient.result || '').toLowerCase().includes('positive')
  const highConfidence = Number(patient.confidence || 0) >= 80
  const symptomLoad = symptomFields.reduce((count, field) => count + (patient[field] === 'Yes' ? 1 : 0), 0)
  return positiveResult || highConfidence || symptomLoad >= 3 ? 'Urgent' : 'Routine'
}

function buildClinicalExplanation(patient) {
  const findings = []

  if (String(patient.result || '').toLowerCase().includes('positive')) findings.push('AI marked the X-ray as suspicious')
  if (Number(patient.confidence || 0) >= 80) findings.push(`confidence is ${patient.confidence}%`)
  if (patient.contact_with_tb_patient === 'Yes') findings.push('the patient reports TB exposure')
  if (patient.cough === 'Yes' || patient.fever === 'Yes' || patient.night_sweats === 'Yes') findings.push('symptoms support further review')

  return `${findings.join(', ') || 'No strong automatic red flags detected'}, so doctor validation is required.`
}

function defaultReview(patient) {
  return {
    status: 'Pending doctor validation',
    diagnosis: 'Doctor review pending.',
    notes: buildClinicalExplanation(patient),
    followUp:
      getPriority(patient) === 'Urgent'
        ? 'Urgent follow-up: expedite consultation, confirmatory testing, and infection-control advice.'
        : 'Attend the booked visit and complete any confirmatory tests requested by the doctor.',
  }
}

function handleCancel() {
  isEditing.value = false
  editingId.value = null
  resetForm()
}

function resetForm() {
  formData.name = currentUser.value?.name || ''
  formData.age = ''
  formData.email = currentUser.value?.email || ''
  formData.gender = ''
  formData.cough = 'No'
  formData.fever = 'No'
  formData.night_sweats = 'No'
  formData.weight_loss = 'No'
  formData.smoking = 'No'
  formData.previous_tb = 'No'
  formData.contact_with_tb_patient = 'No'
  formData.scan_date = ''
  selectedAppointment.value = appointmentSlots[1]
  selectedFile.value = null
  formResetKey.value += 1
}

function resetAuthForm() {
  authForm.name = ''
  authForm.email = ''
  authForm.password = ''
}

onMounted(async () => {
  await fetchDoctors()
  resetForm()
})
</script>
