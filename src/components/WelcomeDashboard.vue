<template>
  <section class="welcome-page">
    <div class="welcome-heading">
      <h2>Welcome back, Dr. Fahmi</h2>
      <p>{{ todayLabel }}</p>
    </div>

    <div class="welcome-metrics">
      <article v-for="metric in metrics" :key="metric.label" class="metric-card">
        <div>
          <span>{{ metric.label }}</span>
          <strong>{{ metric.value }}</strong>
          <small>{{ metric.note }}</small>
        </div>
        <div :class="['metric-icon', metric.tone]">{{ metric.icon }}</div>
      </article>
    </div>

    <div class="quick-actions">
      <button
        v-for="action in actions"
        :key="action.view"
        type="button"
        class="quick-action"
        @click="$emit('change-view', action.view)"
      >
        <span class="action-icon">{{ action.icon }}</span>
        <span>
          <strong>{{ action.title }}</strong>
          <small>{{ action.subtitle }}</small>
        </span>
      </button>
    </div>

    <div class="welcome-grid">
      <section class="dashboard-panel activity-panel">
        <h3>Recent Activity</h3>

        <div v-if="recentPatients.length === 0" class="empty-state">
          No activity yet.
        </div>

        <div v-else class="activity-list">
          <article v-for="patient in recentPatients" :key="patient.id" class="activity-item">
            <div class="activity-avatar">{{ initials(patient.name) }}</div>
            <div>
              <strong>{{ patient.name }}</strong>
              <span>{{ formatDate(patient.scan_date) }}</span>
            </div>
            <span :class="['result-pill', categoryFor(patient).key]">
              {{ categoryFor(patient).label }}
            </span>
          </article>
        </div>
      </section>

      <section class="dashboard-panel appointments-panel">
        <h3>Today's Appointments</h3>

        <div v-if="todaysAppointments.length === 0" class="empty-state">
          No appointments scheduled for today.
        </div>

        <div v-else class="appointment-list">
          <article
            v-for="patient in todaysAppointments"
            :key="patient.id"
            class="appointment-item"
            role="button"
            tabindex="0"
            @click="$emit('appointment-selected', patient)"
            @keydown.enter="$emit('appointment-selected', patient)"
          >
            <div class="appointment-icon">cal</div>
            <div>
              <strong>{{ patient.name }}</strong>
              <span>{{ patient.email }}</span>
            </div>
            <time>{{ appointmentTime(patient) }}</time>
          </article>
        </div>

        <div class="missed-appointments">
          <h4>Patient Did Not Come</h4>

          <div v-if="missedAppointments.length === 0" class="empty-state compact">
            No missed appointments.
          </div>

          <div v-else class="appointment-list">
            <article
              v-for="patient in missedAppointments"
              :key="patient.id"
              class="appointment-item missed"
            >
              <div class="appointment-icon missed">late</div>
              <div>
                <strong>{{ patient.name }}</strong>
                <span>{{ formatAppointment(patient) }}</span>

                <div v-if="reschedulingId === patient.id" class="reschedule-row">
                  <input v-model="rescheduleDate" type="date" :min="todayKey" />
                  <input v-model="rescheduleTime" type="time" min="09:00" max="18:00" step="1800" />
                </div>
              </div>

              <div class="missed-actions">
                <button
                  type="button"
                  class="mini-danger-btn"
                  @click="$emit('appointment-delete', patient)"
                >
                  Delete
                </button>
                <button
                  type="button"
                  class="mini-primary-btn"
                  @click="handleReschedule(patient)"
                >
                  {{ reschedulingId === patient.id ? 'Save Date' : 'Update Date' }}
                </button>
              </div>
            </article>
          </div>
        </div>
      </section>
    </div>
  </section>
</template>

<script setup>
import { computed, ref } from 'vue'

const props = defineProps({
  patients: {
    type: Array,
    required: true,
  },
  dashboard: {
    type: Object,
    default: null,
  },
})

const emit = defineEmits(['change-view', 'appointment-selected', 'appointment-delete', 'appointment-reschedule'])

const today = new Date()
const todayKey = toDateKey(today)
const weekStart = startOfWeek(today)
const monthStart = new Date(today.getFullYear(), today.getMonth(), 1)
const nextWeek = addDays(today, 7)

const todayLabel = computed(() => {
  return today.toLocaleDateString(undefined, {
    weekday: 'long',
    month: 'long',
    day: 'numeric',
    year: 'numeric',
  })
})

const totalPatients = computed(() => props.patients.length)
const tbDetected = computed(() => props.patients.filter((patient) => categoryFor(patient).key === 'tb').length)
const analysesThisWeek = computed(() => {
  return props.patients.filter((patient) => {
    const date = parseDate(patient.scan_date)
    return date && date >= weekStart && date <= today
  }).length
})
const upcomingVisits = computed(() => {
  return props.patients.filter((patient) => {
    const date = parseDate(patient.scheduled_visit)
    const dateKey = date ? toDateKey(date) : null
    return dateKey && dateKey >= todayKey && dateKey <= toDateKey(nextWeek)
  }).length
})

const lastMonthPatients = computed(() => {
  const previousMonthStart = new Date(today.getFullYear(), today.getMonth() - 1, 1)
  return props.patients.filter((patient) => {
    const date = parseDate(patient.scan_date)
    return date && date >= previousMonthStart && date < monthStart
  }).length
})

const lastWeekAnalyses = computed(() => {
  const previousWeekStart = addDays(weekStart, -7)
  return props.patients.filter((patient) => {
    const date = parseDate(patient.scan_date)
    return date && date >= previousWeekStart && date < weekStart
  }).length
})

const metrics = computed(() => [
  {
    label: 'Total Patients',
    value: dashboardMetrics.value.total_patients ?? totalPatients.value,
    note: `${signedDelta(dashboardMetrics.value.patients_today ?? patientsToday.value)} today`,
    icon: 'pt',
    tone: 'blue',
  },
  {
    label: 'TB Detected',
    value: dashboardMetrics.value.tb_detected ?? tbDetected.value,
    note: `${signedDelta(dashboardMetrics.value.tb_detected ?? tbDetected.value)} total cases`,
    icon: '!',
    tone: 'red',
  },
  {
    label: 'Upcoming Visits',
    value: dashboardMetrics.value.upcoming_visits ?? upcomingVisits.value,
    note: 'Next 7 days',
    icon: 'cal',
    tone: 'orange',
  },
  {
    label: 'Analyses This Week',
    value: dashboardMetrics.value.analyses_this_week ?? analysesThisWeek.value,
    note: `${signedDelta((dashboardMetrics.value.analyses_this_week ?? analysesThisWeek.value) - (dashboardMetrics.value.last_week_analyses ?? lastWeekAnalyses.value))} vs last week`,
    icon: 'run',
    tone: 'green',
  },
])

const dashboardMetrics = computed(() => props.dashboard?.metrics || {})

const patientsToday = computed(() => {
  return props.patients.filter((patient) => patient.scan_date === todayKey).length
})

const actions = [
  {
    view: 'analysis',
    icon: '+',
    title: 'New Analysis',
    subtitle: 'Start a new TB prediction',
  },
  {
    view: 'results',
    icon: 'list',
    title: 'View Results',
    subtitle: 'Browse saved analyses',
  },
  {
    view: 'contacts',
    icon: 'id',
    title: 'Contacts',
    subtitle: 'Manage patient contacts',
  },
]

const recentPatients = computed(() => {
  if (Array.isArray(props.dashboard?.recent_activity)) {
    return props.dashboard.recent_activity
  }

  return [...props.patients]
    .sort((a, b) => {
      const first = parseDate(b.scan_date)?.getTime() || 0
      const second = parseDate(a.scan_date)?.getTime() || 0
      return first - second
    })
    .slice(0, 5)
})

const todaysAppointments = computed(() => {
  if (Array.isArray(props.dashboard?.todays_appointments)) {
    return props.dashboard.todays_appointments
  }

  return props.patients.filter((patient) => patient.scheduled_visit === todayKey).slice(0, 5)
})

const missedAppointments = computed(() => {
  return Array.isArray(props.dashboard?.missed_appointments) ? props.dashboard.missed_appointments : []
})

const reschedulingId = ref('')
const rescheduleDate = ref(todayKey)
const rescheduleTime = ref('09:00')

function categoryFor(patient) {
  if (patient.category_key || patient.category_label) {
    return {
      key: patient.category_key || 'sick',
      label: patient.category_label || patient.result || 'Pending',
    }
  }

  const result = String(patient.result || '').trim().toLowerCase()
  const normalized = result.replace(/[\s-]+/g, '_')

  if (
    normalized.includes('sick_but_no_tb') ||
    normalized.includes('no_tb') ||
    normalized.includes('non_tb') ||
    normalized.includes('not_tb') ||
    normalized.includes('abnormal')
  ) {
    return { key: 'sick', label: 'Sick, not TB' }
  }

  if (normalized.includes('healthy') || normalized.includes('normal') || normalized.includes('negative')) {
    return { key: 'healthy', label: 'Healthy' }
  }

  if (normalized === 'tb' || normalized.includes('tuberculose') || normalized.includes('tuberculosis')) {
    return { key: 'tb', label: 'Tuberculose' }
  }

  return { key: 'sick', label: patient.result || 'Pending' }
}

function initials(name) {
  return String(name || 'P')
    .split(' ')
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0])
    .join('')
    .toUpperCase()
}

function formatDate(value) {
  const date = parseDate(value)
  return date ? toDateKey(date) : 'Not set'
}

function appointmentTime(patient) {
  return patient.time ? `${formatTime(patient.time)} - ${patient.label || 'Today'}` : patient.label || 'Today'
}

function formatAppointment(patient) {
  const date = formatDate(patient.date)
  return patient.time ? `${date} at ${formatTime(patient.time)}` : date
}

function handleReschedule(patient) {
  if (reschedulingId.value !== patient.id) {
    reschedulingId.value = patient.id
    rescheduleDate.value = todayKey
    rescheduleTime.value = patient.time || '09:00'
    return
  }

  if (!rescheduleDate.value) {
    return
  }

  if (!isClinicTime(rescheduleTime.value)) {
    return
  }

  emit('appointment-reschedule', {
    appointment: patient,
    date: rescheduleDate.value,
    time: rescheduleTime.value,
  })
  reschedulingId.value = ''
}

function parseDate(value) {
  if (!value) {
    return null
  }

  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? null : date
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

function signedDelta(value) {
  return `${value >= 0 ? '+' : ''}${value}`
}

function isClinicTime(value) {
  return value >= '09:00' && value <= '18:00'
}

function formatTime(value) {
  const [hourPart, minutePart = '00'] = String(value).split(':')
  const hours = Number(hourPart)
  const minutes = Number(minutePart)

  if (Number.isNaN(hours) || Number.isNaN(minutes)) {
    return value
  }

  const period = hours >= 12 ? 'PM' : 'AM'
  const displayHour = hours % 12 || 12
  return `${String(displayHour).padStart(2, '0')}:${String(minutes).padStart(2, '0')} ${period}`
}
</script>
