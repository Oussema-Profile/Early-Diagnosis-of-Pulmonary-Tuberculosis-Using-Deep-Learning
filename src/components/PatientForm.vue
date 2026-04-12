<template>
  <div class="card">
    <h2 class="section-title">Patient Information</h2>

    <form @submit.prevent="submitForm" class="patient-form">
      <section class="form-section">
        <div class="section-header section-blue">Section 1 - Patient Info</div>
        <div class="form-grid">
          <div class="form-group">
            <label>Name</label>
            <input v-model="localForm.name" type="text" placeholder="Enter patient name" required />
          </div>

          <div class="form-group">
            <label>Age</label>
            <input v-model="localForm.age" type="number" min="0" placeholder="Enter age" required />
          </div>

          <div class="form-group">
            <label>Email</label>
            <input v-model="localForm.email" type="email" placeholder="Enter email" required />
          </div>

          <div class="form-group">
            <label>Gender</label>
            <select v-model="localForm.gender">
              <option value="">Select gender</option>
              <option value="Male">Male</option>
              <option value="Female">Female</option>
            </select>
          </div>
        </div>
      </section>

      <section class="form-section">
        <div class="section-header section-green">Section 2 - Symptoms</div>
        <div class="form-grid">
          <div class="form-group">
            <label>Cough</label>
            <select v-model="localForm.cough">
              <option value="No">No</option>
              <option value="Yes">Yes</option>
            </select>
          </div>

          <div class="form-group">
            <label>Fever</label>
            <select v-model="localForm.fever">
              <option value="No">No</option>
              <option value="Yes">Yes</option>
            </select>
          </div>

          <div class="form-group">
            <label>Night sweats</label>
            <select v-model="localForm.night_sweats">
              <option value="No">No</option>
              <option value="Yes">Yes</option>
            </select>
          </div>

          <div class="form-group">
            <label>Weight loss</label>
            <select v-model="localForm.weight_loss">
              <option value="No">No</option>
              <option value="Yes">Yes</option>
            </select>
          </div>
        </div>
      </section>

      <section class="form-section">
        <div class="section-header section-yellow">Section 3 - Risk Factors</div>
        <div class="form-grid">
          <div class="form-group">
            <label>Smoking</label>
            <select v-model="localForm.smoking">
              <option value="No">No</option>
              <option value="Yes">Yes</option>
            </select>
          </div>

          <div class="form-group">
            <label>Previous TB</label>
            <select v-model="localForm.previous_tb">
              <option value="No">No</option>
              <option value="Yes">Yes</option>
            </select>
          </div>

          <div class="form-group">
            <label>Contact with TB patient</label>
            <select v-model="localForm.contact_with_tb_patient">
              <option value="No">No</option>
              <option value="Yes">Yes</option>
            </select>
          </div>
        </div>
      </section>

      <section class="form-section">
        <div class="section-header section-red">Section 4 - X-ray</div>
        <div class="form-grid">
          <div class="form-group">
            <label>Upload image</label>
            <input
              ref="fileInput"
              type="file"
              accept="image/*"
              @change="handleFileChange"
              :required="!isEditing"
            />
          </div>

          <div class="form-group">
            <label>Scan date</label>
            <input v-model="localForm.scan_date" type="date" required />
          </div>
        </div>
      </section>

      <div class="form-actions">
        <button type="submit" :disabled="loading">
          {{ loading ? 'Analyzing...' : isEditing ? 'Update Patient' : 'Analyze Image' }}
        </button>
        <button
          v-if="isEditing"
          type="button"
          class="secondary-btn"
          @click="$emit('cancel')"
        >
          Cancel
        </button>
      </div>
    </form>
  </div>
</template>

<script setup>
import { reactive, ref, watch } from 'vue'

const props = defineProps({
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
})

const emit = defineEmits(['submit', 'file-selected', 'cancel'])

const defaultValues = {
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
}

const localForm = reactive({ ...defaultValues })
const fileInput = ref(null)

watch(
  () => props.formData,
  (newValue) => {
    Object.assign(localForm, defaultValues, newValue || {})
  },
  { immediate: true, deep: true }
)

watch(
  () => props.resetKey,
  () => {
    Object.assign(localForm, defaultValues)
    if (fileInput.value) {
      fileInput.value.value = ''
    }
  }
)

function handleFileChange(event) {
  const file = event.target.files[0]
  emit('file-selected', file)
}

function submitForm() {
  emit('submit', { ...localForm })
}
</script>
