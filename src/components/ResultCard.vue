<template>
  <div v-if="result" class="result-content">
    <div class="result-main">
      <h2 class="section-title">Analysis Result</h2>

      <div class="result-block">
        <h3 class="result-subtitle">Patient Info</h3>
        <div class="result-grid">
          <p><strong>Name:</strong> {{ result.name }}</p>
          <p><strong>Age:</strong> {{ result.age }}</p>
          <p><strong>Email:</strong> {{ result.email }}</p>
          <p><strong>Gender:</strong> {{ result.gender || 'Not specified' }}</p>
        </div>
      </div>

      <div class="result-block">
        <h3 class="result-subtitle">Symptoms</h3>
        <div class="result-grid">
          <p><strong>Cough:</strong> {{ result.cough }}</p>
          <p><strong>Fever:</strong> {{ result.fever }}</p>
          <p><strong>Night sweats:</strong> {{ result.night_sweats }}</p>
          <p><strong>Weight loss:</strong> {{ result.weight_loss }}</p>
        </div>
      </div>

      <div class="result-block">
        <h3 class="result-subtitle">Risk Factors</h3>
        <div class="result-grid">
          <p><strong>Smoking:</strong> {{ result.smoking }}</p>
          <p><strong>Previous TB:</strong> {{ result.previous_tb }}</p>
          <p><strong>Contact with TB patient:</strong> {{ result.contact_with_tb_patient }}</p>
        </div>
      </div>

      <div class="result-block">
        <h3 class="result-subtitle">X-ray Details</h3>
        <div class="result-grid">
          <p><strong>Scan date:</strong> {{ result.scan_date || 'Not specified' }}</p>
          <p><strong>Diagnosis:</strong> {{ result.result }}</p>
          <p><strong>Confidence:</strong> {{ result.confidence }}%</p>
        </div>
      </div>
    </div>

    <div v-if="result.image_url" class="xray-box">
      <h3 class="xray-title">X-ray</h3>
      <img
        :src="result.image_url"
        class="xray-image"
        @click="openImage"
      />
    </div>

    <div v-if="showModal && result.image_url" class="image-modal" @click="closeImage">
      <img
        :src="result.image_url"
        class="modal-image"
        :style="{ transform: `scale(${zoom})` }"
        @wheel.prevent="handleZoom"
      />
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

defineProps({
  result: {
    type: Object,
    default: null,
  },
})

const showModal = ref(false)
const zoom = ref(1)

function openImage() {
  showModal.value = true
}

function closeImage() {
  showModal.value = false
  zoom.value = 1
}

function handleZoom(event) {
  if (event.deltaY < 0) {
    zoom.value += 0.1
  } else {
    zoom.value -= 0.1
  }

  zoom.value = Math.max(1, Math.min(zoom.value, 3))
}
</script>
