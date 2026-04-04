<template>
  <div class="welcome-page">
    <header class="welcome-nav">
      <div class="nav-brand">Tuberculosis Detection System</div>

      <nav class="nav-menu">
        <button
          v-for="item in navItems"
          :key="item.key"
          type="button"
          @click="scrollToSection(item.key)"
        >
          {{ item.label }}
        </button>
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
            <img :src="heroImageUrl" alt="Chest X-ray preview for tuberculosis screening" />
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
            <div class="icon-badge">{{ iconSymbol(item.icon) }}</div>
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
            <div class="icon-badge">{{ iconSymbol(item.icon) }}</div>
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
      <p>{{ content.footerDisclaimer }}</p>
    </footer>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import heroImageUrl from '../assets/tb-xray-placeholder.webp'

defineEmits(['start-analysis'])

const navItems = [
  { key: 'home', label: 'Home' },
  { key: 'about', label: 'About TB' },
  { key: 'symptoms', label: 'Symptoms' },
  { key: 'risk', label: 'Risk Factors' },
  { key: 'detection', label: 'Detection' },
]

const iconMap = {
  stethoscope: '\u{1FA7A}',
  lungs: '\u{1FAC1}',
  thermometer: '\u{1F321}\uFE0F',
  moon: '\u{1F319}',
  scale: '\u2696\uFE0F',
  'battery-low': '\u{1F50B}',
  users: '\u{1F465}',
  'shield-alert': '\u{1F6E1}\uFE0F',
  cigarette: '\u{1F6AC}',
  apple: '\u{1F34E}',
  'heart-pulse': '\u{1F493}',
  building: '\u{1F3E5}',
  upload: '\u{1F4E4}',
  brain: '\u{1F9E0}',
  chart: '\u{1F4CA}',
  shield: '\u2705',
}

const content = {
  hero: {
    title: 'Early Detection of Tuberculosis Saves Lives',
    description:
      'Tuberculosis is a serious infectious disease that mainly affects the lungs. Early screening, symptom awareness, and timely medical review can help improve outcomes and reduce transmission.',
  },
  whatIsTb: [
    {
      title: 'Definition',
      body: 'Tuberculosis, or TB, is an infection caused by Mycobacterium tuberculosis. It most often affects the lungs, but it can also spread to other parts of the body.',
    },
    {
      title: 'How it spreads',
      body: 'TB spreads through the air when a person with active lung TB coughs, sneezes, speaks, or sings. People nearby may inhale the bacteria.',
    },
    {
      title: 'Why early detection matters',
      body: 'Finding TB early helps start treatment sooner, reduces complications, and lowers the risk of passing the infection to others.',
    },
  ],
  symptoms: [
    {
      title: 'Persistent Cough',
      body: 'A cough lasting more than two to three weeks is one of the most common warning signs of pulmonary TB.',
      icon: 'stethoscope',
    },
    {
      title: 'Chest Pain or Breathing Discomfort',
      body: 'Some people experience chest pain or discomfort while breathing or coughing.',
      icon: 'lungs',
    },
    {
      title: 'Fever',
      body: 'Low-grade or recurring fever is frequently reported, especially later in the day.',
      icon: 'thermometer',
    },
    {
      title: 'Night Sweats',
      body: 'Excessive sweating during sleep can be an important symptom associated with active TB infection.',
      icon: 'moon',
    },
    {
      title: 'Weight Loss',
      body: 'Unexplained weight loss and loss of appetite may happen as the illness progresses.',
      icon: 'scale',
    },
    {
      title: 'Fatigue',
      body: 'Ongoing tiredness or weakness may appear along with other symptoms.',
      icon: 'battery-low',
    },
  ],
  riskFactors: [
    {
      title: 'Close Contact with TB Patients',
      body: 'Living or spending a lot of time with someone who has active TB increases the chance of infection.',
      icon: 'users',
    },
    {
      title: 'Weak Immune System',
      body: 'Conditions that weaken immunity can make it easier for latent TB to become active disease.',
      icon: 'shield-alert',
    },
    {
      title: 'Smoking',
      body: 'Smoking damages the lungs and can increase vulnerability to respiratory infections, including TB.',
      icon: 'cigarette',
    },
    {
      title: 'Malnutrition',
      body: "Poor nutrition may reduce the body's ability to fight infection effectively.",
      icon: 'apple',
    },
    {
      title: 'Previous TB History',
      body: 'People with a previous TB infection or incomplete treatment history may need closer follow-up.',
      icon: 'heart-pulse',
    },
    {
      title: 'Crowded Settings',
      body: 'Poorly ventilated or crowded environments can raise the risk of airborne transmission.',
      icon: 'building',
    },
  ],
  detectionSteps: [
    {
      title: 'Upload Chest X-ray',
      body: 'The clinician or user provides a chest X-ray image for review in the detection workflow.',
      icon: 'upload',
    },
    {
      title: 'AI Image Analysis',
      body: 'The system analyzes visual patterns that may be associated with tuberculosis findings.',
      icon: 'brain',
    },
    {
      title: 'Prediction Result',
      body: 'The model returns a prediction that can support screening and clinical decision-making.',
      icon: 'chart',
    },
    {
      title: 'Medical Follow-up',
      body: 'Results should be interpreted by healthcare professionals together with symptoms and medical history.',
      icon: 'shield',
    },
  ],
  footerDisclaimer:
    'This page provides educational information and AI-assisted screening support. It does not replace professional medical diagnosis or treatment.',
}

const searchQuery = ref('')
const homeSection = ref(null)
const aboutSection = ref(null)
const symptomsSection = ref(null)
const riskSection = ref(null)
const detectionSection = ref(null)

const normalizedQuery = computed(() => searchQuery.value.trim().toLowerCase())

function matchesQuery(item) {
  if (!normalizedQuery.value) {
    return true
  }

  return Object.values(item).some((value) =>
    typeof value === 'string' && value.toLowerCase().includes(normalizedQuery.value)
  )
}

const filteredWhatIsTb = computed(() => content.whatIsTb.filter(matchesQuery))
const filteredSymptoms = computed(() => content.symptoms.filter(matchesQuery))
const filteredRiskFactors = computed(() => content.riskFactors.filter(matchesQuery))
const filteredDetectionSteps = computed(() => content.detectionSteps.filter(matchesQuery))

function escapeRegExp(value) {
  return value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
}

function highlightText(value) {
  if (!value || !normalizedQuery.value) {
    return value || ''
  }

  const pattern = new RegExp(`(${escapeRegExp(normalizedQuery.value)})`, 'gi')
  return value.replace(pattern, '<mark>$1</mark>')
}

function iconSymbol(icon) {
  return iconMap[icon] || '\u2022'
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
</script>
