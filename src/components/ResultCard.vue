<template>
  <div v-if="result" class="card result-card">
    <h2 class="section-title">Analysis Result</h2>

    <div class="result-content">
      <p><strong>Patient:</strong> {{ result.name }}</p>
      <p><strong>Age:</strong> {{ result.age }}</p>
      <p><strong>Email:</strong> {{ result.email }}</p>
      <p>
        <strong>Diagnosis:</strong>
        <span :class="result.prediction === 'Tuberculosis Detected' ? 'positive' : 'negative'">
          {{ result.prediction }}
        </span>
      </p>
      <p><strong>Confidence:</strong> {{ result.confidence }}%</p>
    </div>
  </div>
</template>

<script setup>
defineProps({
  result: {
    type: Object,
    default: null,
  },
})
</script>