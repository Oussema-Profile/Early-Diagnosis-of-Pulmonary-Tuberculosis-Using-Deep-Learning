<template>
  <div class="card">
    <div class="stats-header">
      <div>
        <h2 class="section-title">Statistics</h2>
        <p class="muted-text">
          Tuberculosis, sick but not tuberculosis, and healthy cases for {{ currentPeriodLabel }}.
        </p>
      </div>

      <div class="range-tabs">
        <button
          v-for="option in rangeOptions"
          :key="option.id"
          type="button"
          :class="{ active: selectedRange === option.id }"
          @click="selectedRange = option.id"
        >
          {{ option.label }}
        </button>
      </div>
    </div>

    <div v-if="patients.length === 0" class="empty-state">
      No statistics yet. Add analysis results first.
    </div>

    <div v-else class="stats-layout">
      <div class="chart-area">
        <div v-for="period in chartRows" :key="period.label" class="chart-row">
          <span class="chart-label">{{ period.label }}</span>
          <div class="stacked-bar" :title="`${period.total} analyses`">
            <span
              class="bar-segment tb"
              :style="{ width: `${segmentWidth(period.tb, period.total)}%` }"
            ></span>
            <span
              class="bar-segment sick"
              :style="{ width: `${segmentWidth(period.sick, period.total)}%` }"
            ></span>
            <span
              class="bar-segment healthy"
              :style="{ width: `${segmentWidth(period.healthy, period.total)}%` }"
            ></span>
          </div>
          <strong>{{ period.total }}</strong>
        </div>
      </div>

      <div class="chart-legend">
        <div class="legend-row">
          <span class="legend-dot tb"></span>
          <span>Tuberculosis</span>
          <strong>{{ totals.tb }}</strong>
        </div>
        <div class="legend-row">
          <span class="legend-dot sick"></span>
          <span>Sick, not TB</span>
          <strong>{{ totals.sick }}</strong>
        </div>
        <div class="legend-row">
          <span class="legend-dot healthy"></span>
          <span>Healthy</span>
          <strong>{{ totals.healthy }}</strong>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'

const props = defineProps({
  patients: {
    type: Array,
    required: true,
  },
})

const selectedRange = ref('daily')

const rangeOptions = [
  { id: 'daily', label: 'Daily' },
  { id: 'weekly', label: 'Weekly' },
  { id: 'monthly', label: 'Monthly' },
]

const chartRows = computed(() => {
  const today = new Date()
  const currentKey = getPeriodKey(today, selectedRange.value)
  const currentRow = {
    key: currentKey,
    label: getPeriodLabel(today, selectedRange.value),
    tb: 0,
    sick: 0,
    healthy: 0,
    total: 0,
  }

  props.patients.forEach((patient) => {
    const category = getCategory(patient)

    if (!category) {
      return
    }

    const date = getPatientDate(patient)
    const key = getPeriodKey(date, selectedRange.value)
    if (key !== currentKey) {
      return
    }

    currentRow[category] += 1
    currentRow.total += 1
  })

  return [currentRow]
})

const currentPeriodLabel = computed(() => chartRows.value[0]?.label || '')

const totals = computed(() => {
  return chartRows.value.reduce(
    (sum, row) => ({
      tb: sum.tb + row.tb,
      sick: sum.sick + row.sick,
      healthy: sum.healthy + row.healthy,
    }),
    { tb: 0, sick: 0, healthy: 0 }
  )
})

function segmentWidth(value, total) {
  if (!total || !value) {
    return 0
  }

  return Math.max((value / total) * 100, 6)
}

function getPatientDate(patient) {
  const date = new Date(patient.scan_date)
  return Number.isNaN(date.getTime()) ? new Date() : date
}

function getPeriodKey(date, range) {
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')

  if (range === 'monthly') {
    return `${year}-${month}`
  }

  if (range === 'weekly') {
    return `${year}-W${String(getWeekNumber(date)).padStart(2, '0')}`
  }

  return `${year}-${month}-${day}`
}

function getPeriodLabel(date, range) {
  if (range === 'monthly') {
    return date.toLocaleDateString(undefined, { month: 'short', year: 'numeric' })
  }

  if (range === 'weekly') {
    return `Week ${getWeekNumber(date)}`
  }

  return date.toLocaleDateString(undefined, { month: 'short', day: 'numeric' })
}

function getWeekNumber(date) {
  const firstDay = new Date(date.getFullYear(), 0, 1)
  const pastDays = Math.floor((date - firstDay) / 86400000)
  return Math.ceil((pastDays + firstDay.getDay() + 1) / 7)
}

function getCategory(patient) {
  const result = String(patient.result || '').trim().toLowerCase()
  const normalized = result.replace(/[\s-]+/g, '_')

  if (!normalized || normalized === 'pending') {
    return null
  }

  if (
    normalized.includes('sick_but_no_tb') ||
    normalized.includes('no_tb') ||
    normalized.includes('non_tb') ||
    normalized.includes('not_tb') ||
    normalized.includes('abnormal')
  ) {
    return 'sick'
  }

  if (
    normalized.includes('healthy') ||
    normalized.includes('normal') ||
    normalized.includes('negative')
  ) {
    return 'healthy'
  }

  if (
    normalized === 'tb' ||
    normalized.includes('tuberculose') ||
    normalized.includes('tuberculosis')
  ) {
    return 'tb'
  }

  return 'sick'
}
</script>
