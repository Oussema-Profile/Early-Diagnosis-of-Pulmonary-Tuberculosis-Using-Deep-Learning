<template>
  <div class="app-container">
    <DoctorHeader
      title="Tuberculosis Detection Dashboard"
      subtitle="Private patient intake and AI-assisted screening workflow"
    />

    <main class="main-content">
      <div class="dashboard-topbar">
        <button type="button" class="secondary-outline-btn" @click="$emit('back')">
          Back To Welcome Page
        </button>
      </div>

      <div class="workflow-banner card">
        <div>
          <p class="section-kicker">Patient Journey</p>
          <h2 class="section-title">Create account, choose a doctor, book a visit, and start screening</h2>
        </div>
        <button
          type="button"
          class="secondary-outline-btn"
          :disabled="!latestResult"
          @click="$emit('open-report')"
        >
          Open Medical Report
        </button>
      </div>

      <PatientForm
        :resetKey="resetKey"
        :formData="formData"
        :loading="loading"
        :isEditing="isEditing"
        :doctors="doctors"
        :appointmentSlots="appointmentSlots"
        :selectedDoctorId="selectedDoctorId"
        :selectedAppointment="selectedAppointment"
        @submit="$emit('submit', $event)"
        @file-selected="$emit('file-selected', $event)"
        @cancel="$emit('cancel')"
        @update:doctorId="$emit('update:doctorId', $event)"
        @update:appointment="$emit('update:appointment', $event)"
      />

      <ResultCard :result="latestResult" />

      <PatientTable
        :patients="patients"
        @edit="$emit('edit', $event)"
        @delete="$emit('delete', $event)"
      />
    </main>
  </div>
</template>

<script setup>
import DoctorHeader from './DoctorHeader.vue'
import PatientForm from './PatientForm.vue'
import ResultCard from './ResultCard.vue'
import PatientTable from './PatientTable.vue'

defineProps({
  doctors: {
    type: Array,
    default: () => [],
  },
  appointmentSlots: {
    type: Array,
    default: () => [],
  },
  formData: {
    type: Object,
    required: true,
  },
  loading: {
    type: Boolean,
    default: false,
  },
  resetKey: {
    type: Number,
    default: 0,
  },
  isEditing: {
    type: Boolean,
    default: false,
  },
  patients: {
    type: Array,
    default: () => [],
  },
  latestResult: {
    type: Object,
    default: null,
  },
  selectedDoctorId: {
    type: String,
    default: '',
  },
  selectedAppointment: {
    type: String,
    default: '',
  },
})

defineEmits([
  'back',
  'submit',
  'file-selected',
  'cancel',
  'edit',
  'delete',
  'update:doctorId',
  'update:appointment',
  'open-report',
])
</script>
