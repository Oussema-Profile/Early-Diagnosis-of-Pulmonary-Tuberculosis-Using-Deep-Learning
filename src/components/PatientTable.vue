<template>
  <div class="card">
    <h2 class="section-title">Saved Analyses</h2>

    <div v-if="patients.length === 0" class="empty-state">
      No patient records yet.
    </div>

    <div v-else class="table-wrapper">
      <table class="patient-table">
        <thead>
          <tr>
            <th>Name</th>
            <th>Doctor</th>
            <th>Visit</th>
            <th>Result</th>
            <th>Confidence</th>
            <th>Priority</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="patient in patients" :key="patient.id">
            <td>{{ patient.name }}</td>
            <td>{{ patient.assignedDoctor?.name || '-' }}</td>
            <td>{{ patient.appointment || '-' }}</td>
            <td>{{ patient.result }}</td>
            <td>{{ patient.confidence }}%</td>
            <td>
              <span :class="['table-priority', patient.priority.toLowerCase()]">
                {{ patient.priority }}
              </span>
            </td>
            <td class="actions-cell">
              <button class="edit-btn" @click="$emit('edit', patient)">Modify</button>
              <button class="delete-btn" @click="$emit('delete', patient.id)">Delete</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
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
