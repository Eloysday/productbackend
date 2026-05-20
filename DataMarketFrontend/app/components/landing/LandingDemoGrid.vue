<template>
  <section class="demo-grid-section">
    <div class="content-wrapper">
      <div class="section-header">
        <h2 class="title">Demo <span class="highlight">Modules</span></h2>
        <p class="subtitle">
          Explore our suite of high-performance data visualization and management tools.
        </p>
      </div>

      <div ref="gridRef" class="grid-container">
        <div v-for="i in 12" :key="i" class="demo-card group">
          <div class="card-overlay"></div>
          <span class="card-label">MODULE_{{ String(i).padStart(2, '0') }}</span>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts"></script>

<style scoped>
  .demo-grid-section {
    padding: 6rem 0;
    background-color: #1b1b1b;
    position: relative;
  }

  .content-wrapper {
    width: 100%;
    max-width: 1280px;
    margin: 0 auto;
    padding: 0 1.5rem;
  }

  .section-header {
    text-align: center;
    margin-bottom: 3rem;
  }

  .title {
    font-size: 2.25rem;
    font-weight: 700;
    color: white;
    margin-bottom: 1rem;
  }

  @media (min-width: 768px) {
    .title {
      font-size: 2.5rem;
    }
  }

  .highlight {
    color: #86c022;
  }

  .subtitle {
    color: #9ca3af;
    max-width: 42rem;
    margin: 0 auto;
    font-size: 1rem;
    line-height: 1.5;
  }

  .grid-container {
    display: grid;
    grid-template-columns: 1fr;
    gap: 1rem;
  }

  @media (min-width: 640px) {
    .grid-container {
      grid-template-columns: repeat(2, 1fr);
    }
  }
  @media (min-width: 768px) {
    .grid-container {
      grid-template-columns: repeat(3, 1fr);
    }
  }
  @media (min-width: 1024px) {
    .grid-container {
      grid-template-columns: repeat(4, 1fr);
    }
  }

  .demo-card {
    position: relative;
    height: 12rem; /* h-48 */
    background-color: #252525;
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 0.5rem;
    overflow: hidden;
    cursor: pointer;
    transition: all 0.3s ease;
    opacity: 1;
    transform: scale(0.98);
  }

  .demo-card:hover {
    transform: scale(1.02);
    border-color: rgba(134, 192, 34, 0.6);
    box-shadow: 0 0 25px rgba(134, 192, 34, 0.2);
  }

  .ui-loader {
    width: 100%;
    height: 1rem;
    background-color: rgba(255, 255, 255, 0.1);
    border-radius: 0.25rem;
  }

  .ui-body {
    display: flex;
    gap: 0.5rem;
    height: 100%;
  }

  .card-overlay {
    position: absolute;
    inset: 0;
    background: linear-gradient(to top, #1b1b1b, transparent);
    opacity: 0.6;
    pointer-events: none;
  }

  .card-label {
    position: relative;
    z-index: 10;
    position: absolute;
    bottom: 1rem;
    left: 50%;
    transform: translateX(-50%);
    font-family: monospace;
    font-size: 0.75rem;
    color: rgba(255, 255, 255, 0.5);
    transition: color 0.3s;
  }

  .demo-card:hover .card-label {
    color: #86c022;
  }
</style>
