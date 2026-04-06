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

      <div class="nav-auth">
        <template v-if="currentUser">
          <div class="session-pill">
            <strong>{{ currentUser.name }}</strong>
            <span>{{ currentUser.role }}</span>
          </div>
          <button type="button" class="secondary-outline-btn" @click="$emit('logout')">
            Logout
          </button>
        </template>

        <template v-else>
          <button type="button" class="secondary-outline-btn" @click="$emit('set-auth-mode', 'login')">
            Login
          </button>
          <button type="button" class="primary-btn" @click="$emit('set-auth-mode', 'signup')">
            Sign Up
          </button>
        </template>
      </div>
    </header>

    <main class="welcome-main">
      <section ref="homeSection" class="hero-section">
        <div class="hero-copy">
          <p class="eyebrow">AI-Assisted Radiology Support</p>
          <h1>Early Detection of Tuberculosis Saves Lives</h1>
          <p class="hero-description">
            Patients can explore TB information, choose a doctor, and book a visit. Doctors log in
            to access only their assigned patients and new bookings.
          </p>
          <div class="hero-actions">
            <button
              type="button"
              class="primary-btn"
              @click="$emit('open-patient', doctors[0]?.id)"
            >
              Start Analysis
            </button>
            <button type="button" class="secondary-outline-btn" @click="scrollToSection('doctors')">
              View Doctors
            </button>
          </div>
        </div>

        <div class="hero-visual">
          <div class="hero-image-card welcome-side-card">
            <img :src="heroImageUrl" alt="Chest X-ray example for tuberculosis screening" />

            <div class="xray-caption-card">
              <p class="section-kicker">TB X-ray Example</p>
              <p>
                This image shows the type of chest X-ray used in tuberculosis screening to support
                AI analysis and doctor review on the platform.
              </p>
            </div>

            <div v-if="currentUser" class="account-summary-card">
              <p class="section-kicker">Session Active</p>
              <h3>{{ currentUser.name }}</h3>
              <p><strong>Role:</strong> {{ currentUser.role }}</p>
              <p v-if="currentUser.role === 'doctor'">
                Doctor dashboard is ready with your current patient queue and bookings.
              </p>
              <p v-else>
                You can now choose a doctor and book an exact visit date and time.
              </p>
              <div class="hero-actions">
                <button
                  v-if="currentUser.role === 'doctor'"
                  type="button"
                  class="primary-btn"
                  @click="$emit('open-doctor')"
                >
                  Open Dashboard
                </button>
                <button
                  v-else
                  type="button"
                  class="primary-btn"
                  @click="$emit('open-patient', doctors[0]?.id)"
                >
                  Continue Booking
                </button>
              </div>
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
            v-for="item in content.whatIsTb"
            :key="item.title"
            class="medical-card"
          >
            <h3>{{ item.title }}</h3>
            <p>{{ item.body }}</p>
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
            v-for="item in content.symptoms"
            :key="item.title"
            class="medical-card icon-card"
          >
            <div class="icon-badge">{{ item.icon }}</div>
            <h3>{{ item.title }}</h3>
            <p>{{ item.body }}</p>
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
            v-for="item in content.riskFactors"
            :key="item.title"
            class="medical-card icon-card"
          >
            <div class="icon-badge">{{ item.icon }}</div>
            <h3>{{ item.title }}</h3>
            <p>{{ item.body }}</p>
          </article>
        </div>
      </section>

      <section ref="detectionSection" class="info-section soft-blue">
        <div class="section-heading">
          <span class="section-kicker">Doctors</span>
          <h2>Available Doctors and Booking Availability</h2>
        </div>

        <div class="doctor-admin-note">
          Doctor accounts cannot be created from the public website. They are added by admin in the
          database, then doctors use login only.
        </div>

        <div class="doctor-directory-grid">
          <article
            v-for="doctor in doctors"
            :key="doctor.id"
            class="medical-card doctor-directory-card"
          >
            <div class="doctor-directory-head">
              <div>
                <h3>{{ doctor.name }}</h3>
                <p>{{ doctor.specialty }}</p>
              </div>
              <span class="doctor-location-pill">{{ doctor.location }}</span>
            </div>

            <p>{{ doctor.description }}</p>
            <div class="doctor-directory-meta">
              <span>{{ doctor.languages }}</span>
              <span>{{ doctor.availability }}</span>
            </div>

            <button
              type="button"
              class="primary-btn"
              @click="$emit('open-patient', doctor.id)"
            >
              Book A Visit
            </button>
          </article>
        </div>
      </section>

      <section ref="doctorsSection" class="info-section">
        <div class="section-heading">
          <span class="section-kicker">Workflow</span>
          <h2>Login, Book, Validate, and Report</h2>
        </div>

        <div class="steps-grid">
          <article
            v-for="(item, index) in detectionSteps"
            :key="item.title"
            class="medical-card step-card"
          >
            <div class="step-number">0{{ index + 1 }}</div>
            <h3>{{ item.title }}</h3>
            <p>{{ item.body }}</p>
          </article>
        </div>
      </section>
    </main>

    <footer class="welcome-footer">
      <p>
        This page provides educational information and AI-assisted screening support. It does not
        replace professional medical diagnosis or treatment.
      </p>
    </footer>

    <div v-if="!currentUser && showAuthOverlay" class="auth-overlay">
      <div class="auth-overlay-backdrop" @click="$emit('close-auth')"></div>
      <div class="auth-overlay-card">
        <button type="button" class="auth-close" @click="$emit('close-auth')">x</button>
        <AuthPanel
          :mode="authMode"
          :role="authRole"
          :form="authForm"
          :loading="authLoading"
          :message="authMessage"
          @change-mode="$emit('set-auth-mode', $event)"
          @change-role="$emit('set-auth-role', $event)"
          @update-field="$emit('update-auth-field', $event)"
          @login="$emit('login')"
          @signup="$emit('signup')"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import AuthPanel from './AuthPanel.vue'
import heroImageUrl from '../assets/tb-xray-placeholder.webp'

defineProps({
  doctors: {
    type: Array,
    default: () => [],
  },
  currentUser: {
    type: Object,
    default: null,
  },
  authMode: {
    type: String,
    default: 'login',
  },
  authRole: {
    type: String,
    default: 'patient',
  },
  authForm: {
    type: Object,
    required: true,
  },
  authLoading: {
    type: Boolean,
    default: false,
  },
  authMessage: {
    type: String,
    default: '',
  },
  showAuthOverlay: {
    type: Boolean,
    default: false,
  },
})

defineEmits([
  'open-patient',
  'open-doctor',
  'open-report',
  'set-auth-mode',
  'set-auth-role',
  'update-auth-field',
  'login',
  'signup',
  'logout',
  'close-auth',
])

const navItems = [
  { key: 'home', label: 'Home' },
  { key: 'about', label: 'About TB' },
  { key: 'symptoms', label: 'Symptoms' },
  { key: 'risk', label: 'Risk Factors' },
  { key: 'detection', label: 'Doctors' },
]

const content = {
  whatIsTb: [
    {
      title: 'Definition',
      body: 'Tuberculosis is an infectious disease caused by Mycobacterium tuberculosis and it commonly affects the lungs.',
    },
    {
      title: 'How it spreads',
      body: 'TB spreads through the air when a person with active lung TB coughs, sneezes, or speaks near others.',
    },
    {
      title: 'Why early detection matters',
      body: 'Finding TB early supports faster treatment, fewer complications, and lower transmission risk.',
    },
  ],
  symptoms: [
    { title: 'Persistent Cough', body: 'A cough lasting more than two to three weeks is a common warning sign.', icon: 'S' },
    { title: 'Fever', body: 'Low-grade or recurring fever can be associated with active TB infection.', icon: 'F' },
    { title: 'Night Sweats', body: 'Excessive sweating during sleep is a frequent symptom reported in TB cases.', icon: 'N' },
    { title: 'Weight Loss', body: 'Unexplained weight loss and loss of appetite should not be ignored.', icon: 'W' },
    { title: 'Chest Discomfort', body: 'Breathing discomfort or chest pain may accompany pulmonary disease.', icon: 'C' },
    { title: 'Fatigue', body: 'Persistent tiredness may appear with other respiratory symptoms.', icon: 'T' },
  ],
  riskFactors: [
    { title: 'TB Contact', body: 'Close contact with a person who has TB raises exposure risk.', icon: 'T' },
    { title: 'Previous TB', body: 'History of prior TB can require closer surveillance and follow-up.', icon: 'P' },
    { title: 'Smoking', body: 'Smoking damages the lungs and increases respiratory vulnerability.', icon: 'S' },
    { title: 'Weak Immunity', body: 'Reduced immunity can increase the chance of active disease.', icon: 'I' },
    { title: 'Malnutrition', body: 'Poor nutrition may reduce the body ability to resist infection.', icon: 'M' },
    { title: 'Crowded Areas', body: 'Crowded, poorly ventilated settings increase airborne transmission risk.', icon: 'A' },
  ],
}

const detectionSteps = [
  { title: 'Login or Sign Up', body: 'Patients sign up before booking. Doctors log in with accounts stored in the database.' },
  { title: 'Choose doctor and booking slot', body: 'Logged-in patients pick a doctor and an exact date and time for the visit.' },
  { title: 'Doctor receives bookings', body: 'New patient bookings appear only in the assigned doctor dashboard.' },
  { title: 'Validation and report', body: 'Doctors validate or override AI results, then the patient receives a report and follow-up plan.' },
]

const homeSection = ref(null)
const aboutSection = ref(null)
const symptomsSection = ref(null)
const riskSection = ref(null)
const detectionSection = ref(null)
const doctorsSection = ref(null)

function scrollToSection(section) {
  const sectionMap = {
    home: homeSection,
    about: aboutSection,
    symptoms: symptomsSection,
    risk: riskSection,
    detection: detectionSection,
    doctors: doctorsSection,
  }

  sectionMap[section]?.value?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}
</script>
