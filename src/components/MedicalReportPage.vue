<template>
  <div class="app-container">
    <DoctorHeader
      title="Tuberculosis Medical Report"
      subtitle="Doctor-reviewed patient report and follow-up plan"
    />

    <main class="main-content">
      <div class="dashboard-topbar">
        <button type="button" class="secondary-outline-btn" @click="$emit('back')">
          Back To Welcome Page
        </button>
      </div>

      <div class="card report-card-shell">
        <div class="report-header">
          <div>
            <p class="section-kicker">Medical Report</p>
            <h2 class="section-title">Patient-facing diagnosis summary</h2>
          </div>
          <button type="button" class="secondary-outline-btn" @click="$emit('open-patient')">
            Return To Patient Portal
          </button>
        </div>

        <div v-if="!reportCase" class="empty-state">
          No report is available yet. Complete the screening and doctor validation workflow first.
        </div>

        <div v-else class="report-sections">
          <div class="report-panel">
            <h3 class="result-subtitle">Patient Information</h3>
            <p><strong>Name:</strong> {{ reportCase.name }}</p>
            <p><strong>Email:</strong> {{ reportCase.email }}</p>
            <p><strong>Doctor:</strong> {{ reportCase.assignedDoctor.name }}</p>
            <p><strong>Appointment:</strong> {{ reportCase.appointment }}</p>
          </div>

          <div class="report-panel">
            <h3 class="result-subtitle">Clinical Result</h3>
            <p><strong>AI Prediction:</strong> {{ reportCase.result }}</p>
            <p><strong>Confidence:</strong> {{ reportCase.confidence }}%</p>
            <p><strong>Doctor Validation:</strong> {{ reportCase.review.status }}</p>
            <p><strong>Diagnosis:</strong> {{ reportCase.review.diagnosis }}</p>
          </div>

          <div class="report-panel wide-report-panel">
            <h3 class="result-subtitle">Medical Notes and Follow-up</h3>
            <p><strong>Notes:</strong> {{ reportCase.review.notes }}</p>
            <p><strong>Follow-up plan:</strong> {{ reportCase.review.followUp }}</p>
            <div class="report-disclaimer">
              This report is part of a clinical decision workflow. Follow the assigned doctor
              instructions and complete additional tests when requested.
            </div>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import DoctorHeader from './DoctorHeader.vue'

defineProps({
  reportCase: {
    type: Object,
    default: null,
  },
})

defineEmits(['back', 'open-patient'])
</script>
