<template>
  <header :class="['site-header', { 'is-scrolled': scrolled }]">
    <div class="header-inner">
      <div class="header-left">
        <NuxtLink to="/" class="logo" @click="closeMenu">
          <div class="logo-icon">
            <!-- <div class="预留"></div> -->
          </div>
          <span class="logo-text">FastUMI<span class="highlight">Pro</span></span>
        </NuxtLink>
      </div>

      <nav v-if="!isMobile" class="desktop-nav">
        <NuxtLink to="/admin" class="nav-link">{{ t('common.admin') }}</NuxtLink>
      </nav>

      <div class="header-right">
        <!-- <LanguageSwitcher /> -->

        <button v-if="!isMobile" class="btn-contact">Contact Us</button>

        <button
          v-if="isMobile"
          class="mobile-toggle"
          :aria-label="menuOpen ? 'Close menu' : 'Open menu'"
          @click="toggleMenu"
        >
          <span :class="['hamburger-icon', { 'is-open': menuOpen }]">
            <span></span>
            <span></span>
            <span></span>
          </span>
        </button>
      </div>
    </div>

    <Transition name="slide-down">
      <div v-if="isMobile && menuOpen" class="mobile-menu">
        <div class="mobile-menu-inner">
          <NuxtLink to="/admin" class="mobile-link" @click="closeMenu">{{
            t('common.admin')
          }}</NuxtLink>
          <button class="btn-contact full-width" @click="closeMenu">Contact Us</button>
        </div>
      </div>
    </Transition>
  </header>
</template>

<script setup lang="ts">
  const { t } = useI18n()
  const { isMobile } = useDevice()
  const menuOpen = ref(false)
  const scrolled = ref(false)

  const toggleMenu = () => {
    menuOpen.value = !menuOpen.value
  }

  const closeMenu = () => {
    menuOpen.value = false
  }

  const handleScroll = () => {
    scrolled.value = window.scrollY > 50
  }

  onMounted(() => {
    window.addEventListener('scroll', handleScroll)
  })

  onUnmounted(() => {
    window.removeEventListener('scroll', handleScroll)
  })
</script>

<style scoped>
  .site-header {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    z-index: 50;
    transition: all 0.3s ease;
    padding: 1.5rem 0;
  }

  .site-header.is-scrolled {
    background-color: rgba(27, 27, 27, 0.9);
    backdrop-filter: blur(12px);
    border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    padding: 1rem 0;
  }

  .header-inner {
    max-width: 1280px;
    margin: 0 auto;
    padding: 0 1.5rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .logo {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    text-decoration: none;
  }

  .logo-text {
    font-size: 1.7rem;
    font-weight: 700;
    color: white;
    letter-spacing: -0.05em;
  }

  .logo-text .highlight {
    color: #86c022;
  }

  .desktop-nav {
    display: flex;
    gap: 2rem;
  }

  .nav-link {
    color: #d1d5db;
    text-decoration: none;
    font-size: 1rem;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    transition: color 0.2s;
  }

  .nav-link:hover,
  .nav-link.router-link-active {
    color: #86c022;
  }

  .header-right {
    display: flex;
    align-items: center;
    gap: 1rem;
  }

  .btn-contact {
    background-color: #86c022;
    color: black;
    padding: 0.8rem 1.3rem;
    border-radius: 0.25rem;
    font-size: 1rem;
    font-weight: 500;
    border: none;
    cursor: pointer;
    transition: background-color 0.2s;
  }

  .btn-contact:hover {
    background-color: #e5e7eb;
  }

  .mobile-toggle {
    background: none;
    border: none;
    cursor: pointer;
    padding: 0.5rem;
    color: white;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .hamburger-icon {
    width: 24px;
    height: 20px;
    position: relative;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }

  .hamburger-icon span {
    display: block;
    width: 100%;
    height: 2px;
    background-color: white;
    transition: all 0.3s ease;
  }

  .hamburger-icon.is-open span:nth-child(1) {
    transform: translateY(9px) rotate(45deg);
  }
  .hamburger-icon.is-open span:nth-child(2) {
    opacity: 0;
  }
  .hamburger-icon.is-open span:nth-child(3) {
    transform: translateY(-9px) rotate(-45deg);
  }

  .mobile-menu {
    background-color: #1b1b1b;
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
    overflow: hidden;
  }

  .mobile-menu-inner {
    padding: 2rem 1.5rem;
    display: flex;
    flex-direction: column;
    gap: 1rem;
  }

  .mobile-link {
    color: white;
    text-decoration: none;
    font-size: 1.125rem;
    font-weight: 500;
    padding: 0.5rem 0;
  }

  .mobile-link:hover {
    color: #86c022;
  }

  .full-width {
    width: 100%;
    margin-top: 1rem;
  }
</style>
