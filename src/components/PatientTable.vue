<template>
  <div class="card">
    <h2 class="section-title">Saved Analyses</h2>

    <div v-if="patients.length === 0" class="empty-state">
      No patient records yet.
    </div>

    <table v-else class="patient-table">
      <thead>
        <tr>
          <th>Name</th>
          <th>Age</th>
          <th>Email</th>
          <th>Result</th>
          <th>Confidence</th>
          <th>Actions</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="patient in patients" :key="patient.id">
          <td>{{ patient.name }}</td>
          <td>{{ patient.age }}</td>
          <td>{{ patient.email }}</td>
          <td>{{ patient.prediction }}</td>
          <td>{{ patient.confidence }}%</td>
          <td class="actions-cell">
            <button class="edit-btn" @click="$emit('edit', patient)">Modify</button>
            <button class="delete-btn" @click="$emit('delete', patient.id)">Delete</button>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup>
defineProps({
  patients: {
    type: Array,
    required: true,
  },
})

defineEmits(['edit', 'delete'])
</script>