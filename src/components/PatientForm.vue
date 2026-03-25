<template>
  <div class="card">
    <h2 class="section-title">Patient Information</h2>

    <form @submit.prevent="submitForm" class="form-grid">
      <div class="form-group">
        <label>Patient Name</label>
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
        <label>X-ray Image</label>
        <input type="file" accept="image/*" @change="handleFileChange" required />
      </div>

      <div class="form-actions">
        <button type="submit" :disabled="loading">
          {{ loading ? 'Analyzing...' : isEditing ? 'Update Patient' : 'Analyze Image' }}
        </button>
      </div>
    </form>
  </div>
</template>

<script setup>
import { reactive, watch } from 'vue'

const props = defineProps({
  formData: {
    type: Object,
    required: true,
  },
  loading: {
    type: Boolean,
    default: false,
  },
  isEditing: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['submit', 'file-selected'])

const localForm = reactive({
  name: '',
  age: '',
  email: '',
})

watch(
  () => props.formData,
  (newValue) => {
    localForm.name = newValue.name || ''
    localForm.age = newValue.age || ''
    localForm.email = newValue.email || ''
  },
  { immediate: true, deep: true }
)

function handleFileChange(event) {
  const file = event.target.files[0]
  emit('file-selected', file)
}

function submitForm() {
  emit('submit', {
    name: localForm.name,
    age: localForm.age,
    email: localForm.email,
  })
}
</script>