<script setup lang="ts">
  import { ref } from 'vue'

  definePageMeta({
    layout: false,
    middleware: 'admin-auth',
  })

  const { t } = useI18n()
  const { login } = useAuth()
  const router = useRouter()

  const username = ref('')
  const password = ref('')
  const error = ref('')
  const loading = ref(false)

  const handleLogin = async () => {
    if (!username.value || !password.value) {
      error.value = t('auth.usernameRequired')
      return
    }

    loading.value = true
    error.value = ''

    const result = await login(username.value, password.value)

    loading.value = false

    if (result.success) {
      router.push('/admin')
    } else {
      error.value = result.message || t('auth.loginFailed')
    }
  }
</script>

<template>
  <div class="login-page">
    <div class="login-container">
      <div class="login-header">
        <h1>{{ t('auth.loginTitle') }}</h1>
        <p>{{ t('auth.loginSubtitle') }}</p>
        <!-- <LanguageSwitcher class="lang-switcher" /> -->
      </div>

      <form class="login-form" @submit.prevent="handleLogin">
        <div class="form-group">
          <label for="username">{{ t('auth.username') }}</label>
          <input
            id="username"
            v-model="username"
            type="text"
            :placeholder="t('auth.username')"
            required
          />
        </div>

        <div class="form-group">
          <label for="password">{{ t('auth.password') }}</label>
          <input
            id="password"
            v-model="password"
            type="password"
            :placeholder="t('auth.password')"
            required
          />
        </div>

        <div v-if="error" class="error-message">
          {{ error }}
        </div>

        <button type="submit" class="btn-login" :disabled="loading">
          {{ loading ? t('auth.loggingIn') : t('auth.loginButton') }}
        </button>
      </form>

      <div class="login-footer">
        <p>{{ t('auth.defaultAccount') }}</p>
        <NuxtLink to="/">{{ t('common.home') }}</NuxtLink>
      </div>
    </div>
  </div>
</template>

<style scoped>
  .login-page {
    min-height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  }

  .login-container {
    width: 100%;
    max-width: 400px;
    padding: 2rem;
    background: white;
    border-radius: 12px;
    box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
  }

  .login-header {
    text-align: center;
    margin-bottom: 2rem;
    position: relative;
  }

  .lang-switcher {
    margin-top: 1rem;
    justify-content: center;
  }

  .login-header h1 {
    font-size: 1.8rem;
    color: #2c3e50;
    margin-bottom: 0.5rem;
  }

  .login-header p {
    color: #7f8c8d;
    font-size: 0.9rem;
  }

  .login-form {
    margin-bottom: 1.5rem;
  }

  .form-group {
    margin-bottom: 1.5rem;
  }

  label {
    display: block;
    margin-bottom: 0.5rem;
    color: #2c3e50;
    font-weight: 500;
  }

  input {
    width: 100%;
    padding: 0.75rem;
    border: 1px solid #ddd;
    border-radius: 8px;
    font-size: 1rem;
    transition: border-color 0.3s;
  }

  input:focus {
    outline: none;
    border-color: #667eea;
  }

  .error-message {
    padding: 0.75rem;
    background-color: #fee;
    color: #c33;
    border-radius: 8px;
    margin-bottom: 1rem;
    font-size: 0.9rem;
  }

  .btn-login {
    width: 100%;
    padding: 0.875rem;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border: none;
    border-radius: 8px;
    font-size: 1rem;
    font-weight: 500;
    cursor: pointer;
    transition: transform 0.3s;
  }

  .btn-login:hover:not(:disabled) {
    transform: translateY(-2px);
  }

  .btn-login:disabled {
    opacity: 0.6;
    cursor: not-allowed;
  }

  .login-footer {
    text-align: center;
    padding-top: 1.5rem;
    border-top: 1px solid #e0e0e0;
  }

  .login-footer p {
    color: #7f8c8d;
    font-size: 0.875rem;
    margin-bottom: 0.5rem;
  }

  .login-footer a {
    color: #667eea;
    text-decoration: none;
    font-size: 0.9rem;
  }

  .login-footer a:hover {
    text-decoration: underline;
  }

  @media (max-width: 480px) {
    .login-container {
      padding: 1.5rem;
    }

    .login-header h1 {
      font-size: 1.5rem;
    }
  }
</style>
