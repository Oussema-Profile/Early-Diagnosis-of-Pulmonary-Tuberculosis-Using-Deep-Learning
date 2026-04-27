<template>
  <section class="statistics-page">
    <div class="stat-summary-grid">
      <article v-for="card in summaryCards" :key="card.label" class="stat-summary-card">
        <div>
          <span>{{ card.label }}</span>
          <strong>{{ card.value }}</strong>
          <small>{{ card.note }}</small>
        </div>
        <div :class="['stat-card-icon', card.tone]" :aria-label="card.label">
          <svg v-if="card.icon === 'tb'" viewBox="0 0 24 24" aria-hidden="true">
            <path d="M12 2.75 20.25 6v5.9c0 5.1-3.46 8.37-8.25 9.35-4.79-.98-8.25-4.25-8.25-9.35V6L12 2.75Z" />
            <path d="M12 7v8M8 11h8" />
          </svg>
          <svg v-else-if="card.icon === 'sick'" viewBox="0 0 24 24" aria-hidden="true">
            <path d="M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18Z" />
            <path d="M8.25 9.25h.01M15.75 9.25h.01M8.5 15c1.8-1.2 5.2-1.2 7 0" />
          </svg>
          <svg v-else viewBox="0 0 24 24" aria-hidden="true">
            <path d="M20 6 9 17l-5-5" />
            <path d="M12 3a9 9 0 1 0 8.45 5.92" />
          </svg>
        </div>
      </article>
    </div>

    <div class="stats-filter-bar">
      <div class="range-tabs compact">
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

      <label class="filter-control">
        <span>From date</span>
        <input v-model="filters.from" type="date" />
      </label>

      <label class="filter-control">
        <span>To date</span>
        <input v-model="filters.to" type="date" />
      </label>

      <select v-model="filters.gender" class="filter-select">
        <option value="">All Genders</option>
        <option value="Male">Male</option>
        <option value="Female">Female</option>
      </select>

      <select v-model="filters.age" class="filter-select">
        <option value="">All Ages</option>
        <option value="child">0-17</option>
        <option value="adult">18-59</option>
        <option value="senior">60+</option>
      </select>
    </div>

    <div v-if="filteredPatients.length === 0" class="dashboard-panel">
      <div class="empty-state">No statistics match the selected filters.</div>
    </div>

    <template v-else>
      <div class="statistics-grid">
        <section class="dashboard-panel cases-panel">
          <h3>Cases Breakdown</h3>
          <p class="muted-text">{{ caseSubtitle }}</p>

          <div class="bar-chart" :style="{ '--chart-max': maxCaseValue }">
            <div v-for="row in caseRows" :key="row.label" class="bar-group">
              <div class="bar-columns">
                <span class="case-bar tb" :style="{ height: barHeight(row.tb) }"></span>
                <span class="case-bar sick" :style="{ height: barHeight(row.sick) }"></span>
                <span class="case-bar healthy" :style="{ height: barHeight(row.healthy) }"></span>
              </div>
              <span>{{ row.label }}</span>
            </div>
          </div>

          <div class="inline-legend centered">
            <span><i class="legend-dot tb"></i>Tuberculosis</span>
            <span><i class="legend-dot sick"></i>Sick, not TB</span>
            <span><i class="legend-dot healthy"></i>Healthy</span>
          </div>
        </section>

        <section class="dashboard-panel distribution-panel">
          <h3>Result Distribution</h3>
          <p class="muted-text">Overall breakdown of all analyses</p>

          <div class="donut-wrap">
            <div class="donut-chart" :style="donutStyle"></div>
          </div>

          <div class="distribution-list">
            <div v-for="item in distributionItems" :key="item.key" class="legend-row">
              <span :class="['legend-dot', item.key]"></span>
              <span>{{ item.label }}</span>
              <strong>{{ item.value }}</strong>
            </div>
          </div>
        </section>
      </div>

      <section class="dashboard-panel trend-panel">
        <h3>TB Cases Trend</h3>
        <p class="muted-text">Monthly tuberculosis detection trend</p>

        <div class="trend-chart">
          <svg viewBox="0 0 600 180" role="img" aria-label="Monthly tuberculosis trend">
            <polyline class="trend-line" :points="trendPoints"></polyline>
            <circle
              v-for="point in trendCircles"
              :key="point.label"
              class="trend-dot"
              :cx="point.x"
              :cy="point.y"
              r="4"
            ></circle>
            <text
              v-for="point in trendCircles"
              :key="`${point.label}-value`"
              class="trend-value"
              :x="point.x"
              :y="point.y - 10"
            >
              {{ point.value }}
            </text>
          </svg>
          <div class="trend-labels">
            <span v-for="point in trendRows" :key="point.label">{{ point.label }}</span>
          </div>
          <div class="trend-total">Total TB cases in this trend: {{ trendTotal }}</div>
        </div>
      </section>
    </template>
  </section>
</template>

<script setup>
import { computed, reactive, ref } from 'vue'

const props = defineProps({
  patients: {
    type: Array,
    required: true,
  },
})

const selectedRange = ref('daily')
const filters = reactive({
  from: '',
  to: '',
  gender: '',
  age: '',
})

const rangeOptions = [
  { id: 'daily', label: 'Daily' },
  { id: 'weekly', label: 'Weekly' },
  { id: 'monthly', label: 'Monthly' },
]

const filteredPatients = computed(() => {
  return props.patients.filter((patient) => {
    const date = parseDate(patient.scan_date)
    const from = parseDate(filters.from)
    const to = parseDate(filters.to)

    if (from && (!date || date < from)) {
      return false
    }

    if (to && (!date || date > endOfDay(to))) {
      return false
    }

    if (filters.gender && patient.gender !== filters.gender) {
      return false
    }

    if (filters.age && !matchesAge(patient.age, filters.age)) {
      return false
    }

    return true
  })
})

const totals = computed(() => {
  return filteredPatients.value.reduce(
    (sum, patient) => {
      const category = getCategory(patient)
      if (category) {
        sum[category] += 1
      }
      return sum
    },
    { tb: 0, sick: 0, healthy: 0 }
  )
})

const summaryCards = computed(() => [
  {
    label: 'Tuberculosis Cases',
    value: totals.value.tb,
    note: `${percentage(totals.value.tb)}% of filtered analyses`,
    icon: 'tb',
    tone: 'red',
  },
  {
    label: 'Sick, not TB',
    value: totals.value.sick,
    note: `${percentage(totals.value.sick)}% of filtered analyses`,
    icon: 'sick',
    tone: 'orange',
  },
  {
    label: 'Healthy',
    value: totals.value.healthy,
    note: `${percentage(totals.value.healthy)}% of filtered analyses`,
    icon: 'healthy',
    tone: 'green',
  },
])

const caseRows = computed(() => {
  const rows = getRangeBuckets(selectedRange.value)

  filteredPatients.value.forEach((patient) => {
    const category = getCategory(patient)
    const date = parseDate(patient.scan_date)

    if (!category || !date) {
      return
    }

    const key = getBucketKey(date, selectedRange.value)
    if (rows.map.has(key)) {
      rows.map.get(key)[category] += 1
    }
  })

  return rows.items
})

const maxCaseValue = computed(() => {
  const values = caseRows.value.flatMap((row) => [row.tb, row.sick, row.healthy])
  return Math.max(...values, 1)
})

const caseSubtitle = computed(() => {
  const labels = {
    daily: 'Tuberculosis, sick but not TB, and healthy cases by day',
    weekly: 'Tuberculosis, sick but not TB, and healthy cases by week',
    monthly: 'Tuberculosis, sick but not TB, and healthy cases by month',
  }
  return labels[selectedRange.value]
})

const distributionItems = computed(() => [
  { key: 'tb', label: 'Tuberculosis', value: totals.value.tb },
  { key: 'sick', label: 'Sick, not TB', value: totals.value.sick },
  { key: 'healthy', label: 'Healthy', value: totals.value.healthy },
])

const donutStyle = computed(() => {
  const total = totals.value.tb + totals.value.sick + totals.value.healthy
  if (!total) {
    return { background: '#e5e7eb' }
  }

  const tb = (totals.value.tb / total) * 100
  const sick = tb + (totals.value.sick / total) * 100

  return {
    background: `conic-gradient(#ef2b32 0 ${tb}%, #ff7a1a ${tb}% ${sick}%, #1fbf5b ${sick}% 100%)`,
  }
})

const trendRows = computed(() => {
  const rows = []
  const now = new Date()

  for (let index = 5; index >= 0; index -= 1) {
    const date = new Date(now.getFullYear(), now.getMonth() - index, 1)
    rows.push({
      key: `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`,
      label: date.toLocaleDateString(undefined, { month: 'short' }),
      value: 0,
    })
  }

  filteredPatients.value.forEach((patient) => {
    if (getCategory(patient) !== 'tb') {
      return
    }

    const date = parseDate(patient.scan_date)
    if (!date) {
      return
    }

    const key = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`
    const row = rows.find((item) => item.key === key)
    if (row) {
      row.value += 1
    }
  })

  return rows
})

const trendCircles = computed(() => {
  const max = Math.max(...trendRows.value.map((row) => row.value), 1)
  const width = 560
  const height = 130
  const step = width / Math.max(trendRows.value.length - 1, 1)

  return trendRows.value.map((row, index) => ({
    label: row.label,
    value: row.value,
    x: 20 + step * index,
    y: 20 + height - (row.value / max) * height,
  }))
})

const trendTotal = computed(() => {
  return trendRows.value.reduce((sum, row) => sum + row.value, 0)
})

const trendPoints = computed(() => {
  return trendCircles.value.map((point) => `${point.x},${point.y}`).join(' ')
})

function barHeight(value) {
  return `${Math.max((value / maxCaseValue.value) * 100, value ? 10 : 0)}%`
}

function percentage(value) {
  const total = totals.value.tb + totals.value.sick + totals.value.healthy
  if (!total) {
    return 0
  }
  return Math.round((value / total) * 100)
}

function getRangeBuckets(range) {
  if (range === 'monthly') {
    return createMonthBuckets()
  }

  if (range === 'weekly') {
    return createWeekBuckets()
  }

  return createDayBuckets()
}

function createDayBuckets() {
  const map = new Map()
  const items = []
  const now = new Date()

  for (let index = 6; index >= 0; index -= 1) {
    const date = addDays(now, -index)
    const key = toDateKey(date)
    const row = { key, label: date.toLocaleDateString(undefined, { weekday: 'short' }), tb: 0, sick: 0, healthy: 0 }
    map.set(key, row)
    items.push(row)
  }

  return { map, items }
}

function createWeekBuckets() {
  const map = new Map()
  const items = []
  const now = startOfWeek(new Date())

  for (let index = 5; index >= 0; index -= 1) {
    const date = addDays(now, -index * 7)
    const key = getBucketKey(date, 'weekly')
    const row = { key, label: `W${getWeekNumber(date)}`, tb: 0, sick: 0, healthy: 0 }
    map.set(key, row)
    items.push(row)
  }

  return { map, items }
}

function createMonthBuckets() {
  const map = new Map()
  const items = []
  const now = new Date()

  for (let index = 5; index >= 0; index -= 1) {
    const date = new Date(now.getFullYear(), now.getMonth() - index, 1)
    const key = getBucketKey(date, 'monthly')
    const row = { key, label: date.toLocaleDateString(undefined, { month: 'short' }), tb: 0, sick: 0, healthy: 0 }
    map.set(key, row)
    items.push(row)
  }

  return { map, items }
}

function getBucketKey(date, range) {
  if (range === 'monthly') {
    return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`
  }

  if (range === 'weekly') {
    return `${date.getFullYear()}-W${String(getWeekNumber(date)).padStart(2, '0')}`
  }

  return toDateKey(date)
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

  if (normalized.includes('healthy') || normalized.includes('normal') || normalized.includes('negative')) {
    return 'healthy'
  }

  if (normalized === 'tb' || normalized.includes('tuberculose') || normalized.includes('tuberculosis')) {
    return 'tb'
  }

  return 'sick'
}

function matchesAge(age, bucket) {
  const value = Number(age)
  if (Number.isNaN(value)) {
    return false
  }

  if (bucket === 'child') {
    return value <= 17
  }

  if (bucket === 'adult') {
    return value >= 18 && value <= 59
  }

  return value >= 60
}

function parseDate(value) {
  if (!value) {
    return null
  }

  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? null : date
}

function endOfDay(date) {
  const copy = new Date(date)
  copy.setHours(23, 59, 59, 999)
  return copy
}

function toDateKey(date) {
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

function startOfWeek(date) {
  const copy = new Date(date)
  const day = copy.getDay()
  const diff = copy.getDate() - day + (day === 0 ? -6 : 1)
  copy.setHours(0, 0, 0, 0)
  copy.setDate(diff)
  return copy
}

function addDays(date, days) {
  const copy = new Date(date)
  copy.setDate(copy.getDate() + days)
  return copy
}
</script>
