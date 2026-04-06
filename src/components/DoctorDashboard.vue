<template>
  <div class="app-container">
    <DoctorHeader
      title="Tuberculosis Detection Dashboard"
      subtitle="Private medical interface for doctors"
    />

    <main class="main-content">
      <div class="dashboard-topbar">
        <button type="button" class="secondary-outline-btn" @click="$emit('back')">
          Back To Welcome Page
        </button>
      </div>

      <div class="doctor-workspace">
        <div class="card">
          <div class="doctor-workspace-header">
            <div>
              <h2 class="section-title">Doctor Accounts</h2>
              <p class="workspace-caption">Each doctor sees only patients assigned to that account.</p>
            </div>
            <button type="button" class="secondary-outline-btn" @click="$emit('open-report')">
              Open Report Page
            </button>
          </div>

          <div class="doctor-tabs">
            <button
              v-for="doctor in doctors"
              :key="doctor.id"
              type="button"
              :class="['doctor-account-chip', { active: currentDoctorId === doctor.id }]"
              @click="$emit('select-doctor', doctor.id)"
            >
              {{ doctor.name }}
            </button>
          </div>
        </div>

        <div class="doctor-dashboard-grid">
          <div class="card">
            <h2 class="section-title">Assigned Patients</h2>
            <div v-if="cases.length === 0" class="empty-state">
              No patients assigned to this doctor yet.
            </div>
            <div v-else class="doctor-case-list">
              <button
                v-for="patient in cases"
                :key="patient.id"
                type="button"
                :class="['doctor-case-card', { active: selectedCaseId === patient.id }]"
                @click="$emit('select-case', patient.id)"
              >
                <div class="doctor-case-head">
                  <strong>{{ patient.name }}</strong>
                  <span :class="['table-priority', patient.priority.toLowerCase()]">
                    {{ patient.priority }}
                  </span>
                </div>
                <p>{{ patient.result }} / {{ patient.confidence }}%</p>
                <p>{{ patient.appointment }}</p>
                <small>{{ patient.review.status }}</small>
              </button>
            </div>
          </div>

          <div class="card" v-if="selectedCase">
            <h2 class="section-title">Diagnosis Validation</h2>

            <div class="doctor-review-grid">
              <div class="doctor-review-card">
                <h3 class="result-subtitle">Patient Summary</h3>
                <p><strong>Name:</strong> {{ selectedCase.name }}</p>
                <p><strong>Email:</strong> {{ selectedCase.email }}</p>
                <p><strong>Doctor:</strong> {{ selectedCase.assignedDoctor.name }}</p>
                <p><strong>Appointment:</strong> {{ selectedCase.appointment }}</p>
                <p><strong>AI Result:</strong> {{ selectedCase.result }}</p>
                <p><strong>Confidence:</strong> {{ selectedCase.confidence }}%</p>
              </div>

              <div class="doctor-review-card">
                <h3 class="result-subtitle">Doctor Decision</h3>

                <label class="form-group">
                  <span>Validation status</span>
                  <select :value="reviewForm.status" @change="emitField('status', $event.target.value)">
                    <option value="Pending doctor validation">Pending doctor validation</option>
                    <option value="AI validated - TB suspected">AI validated - TB suspected</option>
                    <option value="AI overridden - alternative diagnosis">AI overridden - alternative diagnosis</option>
                    <option value="Needs further testing">Needs further testing</option>
                  </select>
                </label>

                <label class="form-group">
                  <span>Diagnosis summary</span>
                  <textarea
                    rows="3"
                    :value="reviewForm.diagnosis"
                    @input="emitField('diagnosis', $event.target.value)"
                  />
                </label>

                <label class="form-group">
                  <span>Medical notes</span>
                  <textarea
                    rows="4"
                    :value="reviewForm.notes"
                    @input="emitField('notes', $event.target.value)"
                  />
                </label>

                <label class="form-group">
                  <span>Follow-up plan</span>
                  <textarea
                    rows="4"
                    :value="reviewForm.followUp"
                    @input="emitField('followUp', $event.target.value)"
                  />
                </label>

                <div class="form-actions">
                  <button type="button" @click="$emit('save-review')">Save Validation</button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import DoctorHeader from './DoctorHeader.vue'

const props = defineProps({
  doctors: {
    type: Array,
    default: () => [],
  },
  currentDoctorId: {
    type: String,
    default: '',
  },
  cases: {
    type: Array,
    default: () => [],
  },
  selectedCaseId: {
    type: [String, Number],
    default: null,
  },
  selectedCase: {
    type: Object,
    default: null,
  },
  reviewForm: {
    type: Object,
    required: true,
  },
})

const emit = defineEmits(['back', 'select-doctor', 'select-case', 'update-review', 'save-review', 'open-report'])

function emitField(field, value) {
  emit('update-review', { field, value })
}
</script>
