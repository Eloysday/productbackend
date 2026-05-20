<template>
  <section class="insights-section">
    <div class="content-wrapper">
      <div class="grid-layout">
        <div class="text-column">
          <div class="content-group">
            <h2 class="title">Open Source <span class="highlight">Dataset</span></h2>
            <p class="description">
              Access one of the world's largest high-fidelity tech datasets. Our open-source
              initiative empowers developers to train models with precision, reducing bias and
              improving generalization across diverse edge cases.
            </p>
          </div>
          <div class="action-group">
            <button class="btn-outline">Access Repository</button>
          </div>
        </div>

        <div class="chart-card">
          <div class="card-header">
            <h3 class="card-title">Data Quality Assessment</h3>
            <p class="card-subtitle">Real-time validation metrics</p>
          </div>

          <div class="chart-container"></div>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
  .insights-section {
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

  .grid-layout {
    display: grid;
    grid-template-columns: 1fr;
    gap: 3rem;
  }

  @media (min-width: 1024px) {
    .grid-layout {
      grid-template-columns: 1fr 1fr;
      gap: 4rem;
      align-items: center;
    }
  }

  .text-column {
    display: flex;
    flex-direction: column;
    gap: 2rem;
    justify-content: center;
  }

  .title {
    font-size: 2.25rem;
    font-weight: 700;
    color: white;
    margin-bottom: 1rem;
    line-height: 1.2;
  }

  @media (min-width: 768px) {
    .title {
      font-size: 2.5rem;
    }
  }

  .highlight {
    color: #86c022;
  }

  .description {
    color: #9ca3af;
    font-size: 1.125rem;
    line-height: 1.75;
  }

  .btn-outline {
    display: inline-block;
    padding: 0.75rem 2rem;
    background-color: transparent;
    color: #86c022;
    border: 1px solid #86c022;
    border-radius: 0.375rem;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.3s;
  }

  .btn-outline:hover {
    border-color: #86c022;
    color: #86c022;
    background-color: rgba(134, 192, 34, 0.05);
  }

  .chart-card {
    background-color: #252525;
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 0.75rem;
    padding: 2rem;
    box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
  }

  .card-header {
    margin-bottom: 2rem;
  }

  .card-title {
    font-size: 1.5rem;
    font-weight: 700;
    color: white;
    margin-bottom: 0.5rem;
  }

  .card-subtitle {
    font-size: 0.875rem;
    color: #9ca3af;
  }

  .chart-container {
    height: 16rem;
    width: 100%;
    position: relative;
    margin-bottom: 1.5rem;
  }
</style>
