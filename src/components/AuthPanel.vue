<template>
  <div class="auth-panel">
    <div class="auth-tabs">
      <button
        type="button"
        :class="['auth-tab', { active: mode === 'login' }]"
        @click="$emit('change-mode', 'login')"
      >
        Login
      </button>
      <button
        type="button"
        :class="['auth-tab', { active: mode === 'signup' }]"
        :disabled="role === 'doctor'"
        @click="$emit('change-mode', 'signup')"
      >
        Sign Up
      </button>
    </div>

    <div class="auth-role-switch">
      <button
        v-for="item in roles"
        :key="item"
        type="button"
        :class="['auth-role-chip', { active: role === item }]"
        @click="$emit('change-role', item)"
      >
        {{ item }}
      </button>
    </div>

    <form class="auth-form" @submit.prevent="$emit(role === 'doctor' ? 'login' : mode)">
      <label class="auth-field" v-if="mode === 'signup' && role === 'patient'">
        <span>Full name</span>
        <input
          :value="form.name"
          type="text"
          placeholder="Enter your full name"
          @input="$emit('update-field', { field: 'name', value: $event.target.value })"
        />
      </label>

      <label class="auth-field">
        <span>Email</span>
        <input
          :value="form.email"
          type="email"
          placeholder="Enter email"
          @input="$emit('update-field', { field: 'email', value: $event.target.value })"
        />
      </label>

      <label class="auth-field">
        <span>Password</span>
        <input
          :value="form.password"
          type="password"
          placeholder="Enter password"
          @input="$emit('update-field', { field: 'password', value: $event.target.value })"
        />
      </label>

      <div class="auth-helper" v-if="role === 'doctor'">
        Doctor accounts are created by admin only and stored in the database.
      </div>

      <div class="auth-helper" v-if="role === 'doctor' && mode === 'login'">
        Demo doctor password: `doctor123`
      </div>

      <button type="submit" class="primary-btn auth-submit" :disabled="loading">
        {{ loading ? 'Please wait...' : mode === 'login' || role === 'doctor' ? 'Login' : 'Create account' }}
      </button>
    </form>

    <p v-if="message" class="auth-message">{{ message }}</p>
  </div>
</template>

<script setup>
defineProps({
  mode: {
    type: String,
    required: true,
  },
  role: {
    type: String,
    required: true,
  },
  form: {
    type: Object,
    required: true,
  },
  loading: {
    type: Boolean,
    default: false,
  },
  message: {
    type: String,
    default: '',
  },
})

defineEmits(['change-mode', 'change-role', 'update-field', 'login', 'signup'])

const roles = ['patient', 'doctor']
</script>
