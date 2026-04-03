<template>
  <div class="welcome-page">
    <header class="welcome-nav">
      <div class="nav-brand">Tuberculosis Detection System</div>

      <nav class="nav-menu">
        <button type="button" @click="scrollToSection('home')">Home</button>
        <button type="button" @click="scrollToSection('about')">About TB</button>
        <button type="button" @click="scrollToSection('symptoms')">Symptoms</button>
        <button type="button" @click="scrollToSection('risk')">Risk Factors</button>
        <button type="button" @click="scrollToSection('detection')">Detection</button>
      </nav>

      <div class="nav-search">
        <input
          v-model="searchQuery"
          type="search"
          placeholder="Search symptoms or risk factors"
        />
      </div>
    </header>

    <main class="welcome-main">
      <section ref="homeSection" class="hero-section">
        <div class="hero-copy">
          <p class="eyebrow">AI-Assisted Radiology Support</p>
          <h1>{{ content.hero.title }}</h1>
          <p class="hero-description">{{ content.hero.description }}</p>
          <div class="hero-actions">
            <button type="button" class="primary-btn" @click="$emit('start-analysis')">
              Start Analysis
            </button>
            <button type="button" class="secondary-outline-btn" @click="scrollToSection('about')">
              Learn More
            </button>
          </div>
        </div>

        <div class="hero-visual">
          <div class="hero-image-card">
            <img
              v-if="content.hero.image_url"
              :src="content.hero.image_url"
              alt="Chest X-ray example"
            />
            <div v-else class="medical-placeholder">
              <span>Medical X-ray Preview</span>
            </div>
          </div>
        </div>
      </section>

      <section ref="aboutSection" class="info-section">
        <div class="section-heading">
          <span class="section-kicker">About TB</span>
          <h2>What is Tuberculosis</h2>
        </div>

        <div class="tb-grid">
          <article
            v-for="item in filteredWhatIsTb"
            :key="item.title"
            class="medical-card"
          >
            <h3 v-html="highlightText(item.title)"></h3>
            <p v-html="highlightText(item.body)"></p>
          </article>
        </div>
      </section>

      <section ref="symptomsSection" class="info-section soft-blue">
        <div class="section-heading">
          <span class="section-kicker">Clinical Signs</span>
          <h2>Symptoms</h2>
        </div>

        <div class="card-grid">
          <article
            v-for="item in filteredSymptoms"
            :key="item.title"
            class="medical-card icon-card"
          >
            <div class="icon-badge">{{ iconEmoji(item.icon) }}</div>
            <h3 v-html="highlightText(item.title)"></h3>
            <p v-html="highlightText(item.body)"></p>
          </article>
        </div>
      </section>

      <section ref="riskSection" class="info-section">
        <div class="section-heading">
          <span class="section-kicker">Prevention Focus</span>
          <h2>Risk Factors</h2>
        </div>

        <div class="card-grid">
          <article
            v-for="item in filteredRiskFactors"
            :key="item.title"
            class="medical-card icon-card"
          >
            <div class="icon-badge">{{ iconEmoji(item.icon) }}</div>
            <h3 v-html="highlightText(item.title)"></h3>
            <p v-html="highlightText(item.body)"></p>
          </article>
        </div>
      </section>

      <section ref="detectionSection" class="info-section soft-blue">
        <div class="section-heading">
          <span class="section-kicker">Workflow</span>
          <h2>How AI Detection Works</h2>
        </div>

        <div class="steps-grid">
          <article
            v-for="(item, index) in filteredDetectionSteps"
            :key="item.title"
            class="medical-card step-card"
          >
            <div class="step-number">0{{ index + 1 }}</div>
            <h3 v-html="highlightText(item.title)"></h3>
            <p v-html="highlightText(item.body)"></p>
          </article>
        </div>
      </section>

      
    </main>

    <footer class="welcome-footer">
      <p>{{ content.footer_disclaimer }}</p>
    </footer>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import api from '../services/api'

defineEmits(['start-analysis'])

const searchQuery = ref('')
const homeSection = ref(null)
const aboutSection = ref(null)
const symptomsSection = ref(null)
const riskSection = ref(null)
const detectionSection = ref(null)

const content = ref({
  hero: {
    title: 'Early Detection of Tuberculosis Saves Lives',
    description: '',
    image_url: '',
  },
  what_is_tb: [],
  symptoms: [],
  risk_factors: [],
  detection_steps: [],
  xray_examples: [],
  footer_disclaimer: '',
})

function includesQuery(item) {
  const query = searchQuery.value.trim().toLowerCase()
  if (!query) {
    return true
  }

  return Object.values(item).some((value) =>
    typeof value === 'string' && value.toLowerCase().includes(query)
  )
}

const filteredWhatIsTb = computed(() => content.value.what_is_tb.filter(includesQuery))
const filteredSymptoms = computed(() => content.value.symptoms.filter(includesQuery))
const filteredRiskFactors = computed(() => content.value.risk_factors.filter(includesQuery))
const filteredDetectionSteps = computed(() => content.value.detection_steps.filter(includesQuery))
const filteredExamples = computed(() => content.value.xray_examples.filter(includesQuery))

function escapeRegExp(value) {
  return value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
}

function highlightText(value) {
  if (!value) {
    return ''
  }

  const query = searchQuery.value.trim()
  if (!query) {
    return value
  }

  const pattern = new RegExp(`(${escapeRegExp(query)})`, 'gi')
  return value.replace(pattern, '<mark>$1</mark>')
}

function iconEmoji(icon) {
  const map = {
    stethoscope: '🩺',
    wind: '🌬️',
    lungs: '🫁',
    thermometer: '🌡️',
    moon: '🌙',
    scale: '⚖️',
    'heart-pulse': '💓',
    'battery-low': '🔋',
    'shield-alert': '🛡️',
    cigarette: '🚭',
    users: '👥',
    apple: '🍎',
    shield: '🛡️',
    building: '🏥',
    upload: '📤',
    brain: '🧠',
    chart: '📊',
  }

  return map[icon] || '•'
}

function scrollToSection(section) {
  const sectionMap = {
    home: homeSection,
    about: aboutSection,
    symptoms: symptomsSection,
    risk: riskSection,
    detection: detectionSection,
  }

  sectionMap[section]?.value?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

async function fetchWelcomeContent() {
  try {
    const response = await api.get('/welcome-content')
    content.value = response.data
  } catch (error) {
    console.error('Error loading welcome content:', error)
  }
}

onMounted(() => {
  fetchWelcomeContent()
})
</script>
