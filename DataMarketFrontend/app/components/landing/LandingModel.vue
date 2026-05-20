<template>
  <section class="interactive-section">
    <div class="content-wrapper">
      <div class="section-header">
        <h2 class="title">Model <span class="highlight">Visualization</span></h2>
        <p class="subtitle">Explore our hardware and software Model.</p>
      </div>

      <div class="cards-grid">
        <div class="card hardware-card">
          <div class="grid-pattern"></div>

          <div class="visual-center">
            <div class="core-unit">
              <div class="core-inner-border"></div>
              <div class="core-bg"></div>
              <span class="core-text">CORE_UNIT</span>
            </div>
          </div>

          <div class="card-footer">
            <h3>Hardware Model</h3>
            <p>High-performance Computation</p>
          </div>
        </div>

        <div class="card software-card">
          <div class="grid-pattern"></div>

          <div class="visual-center">
            <div class="terminal-window">
              <div class="terminal-header">
                <div class="dot red"></div>
                <div class="dot yellow"></div>
                <div class="dot green"></div>
              </div>
              <div class="terminal-body">
                <div class="shimmer-effect"></div>
              </div>
            </div>
          </div>

          <div class="card-footer">
            <h3>Software Model</h3>
            <p>Intelligent OS Integration</p>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
  .interactive-section {
    padding: 6rem 0;
    background-color: #151515;
    overflow: hidden;
  }

  .content-wrapper {
    width: 100%;
    max-width: 1280px;
    margin: 0 auto;
    padding: 0 1.5rem;
  }

  .section-header {
    text-align: center;
    margin-bottom: 4rem;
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
    font-size: 1rem;
    margin: 0 auto;
  }

  /* 网格布局 */
  .cards-grid {
    display: grid;
    grid-template-columns: 1fr;
    gap: 3rem;
  }

  @media (min-width: 768px) {
    .cards-grid {
      grid-template-columns: 1fr 1fr;
    }
  }

  .card {
    position: relative;
    height: 24rem;
    background-color: #252525;
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 0.75rem;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    transition: border-color 0.3s;
  }

  .card:hover {
    border-color: rgba(134, 192, 34, 0.5);
  }

  .grid-pattern {
    position: absolute;
    inset: 0;
    background-image:
      linear-gradient(rgba(255, 255, 255, 0.03) 1px, transparent 1px),
      linear-gradient(90deg, rgba(255, 255, 255, 0.03) 1px, transparent 1px);
    background-size: 20px 20px;
    pointer-events: none;
  }

  .visual-center {
    position: relative;
    z-index: 10;
    display: flex;
    justify-content: center;
    align-items: center;
    transform: translateY(-1rem);
  }

  .core-unit {
    width: 12rem;
    height: 12rem;
    border: 2px solid #86c022;
    position: relative;
    animation: spin 10s linear infinite;
  }

  .core-inner-border {
    position: absolute;
    inset: 0.5rem;
    border: 1px solid rgba(255, 255, 255, 0.2);
  }

  .core-bg {
    position: absolute;
    inset: 0;
    background-color: rgba(134, 192, 34, 0.05);
  }

  .core-text {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    color: #86c022;
    font-size: 0.875rem;
  }

  .terminal-window {
    width: 16rem;
    height: 10rem;
    background-color: rgba(0, 0, 0, 0.5);
    border: 1px solid rgba(255, 255, 255, 0.2);
    border-radius: 0.25rem;
    backdrop-filter: blur(4px);
    padding: 1rem;
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
  }

  .terminal-header {
    display: flex;
    gap: 0.5rem;
  }

  .dot {
    width: 0.75rem;
    height: 0.75rem;
    border-radius: 50%;
  }
  .red {
    background-color: #ef4444;
  }
  .yellow {
    background-color: #eab308;
  }
  .green {
    background-color: #22c55e;
  }

  .terminal-body {
    flex: 1;
    background-color: rgba(134, 192, 34, 0.1);
    border-radius: 0.25rem;
    position: relative;
    overflow: hidden;
  }

  .shimmer-effect {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: linear-gradient(to right, transparent, rgba(134, 192, 34, 0.2), transparent);
    animation: shimmer 2s infinite;
  }

  .card-footer {
    position: absolute;
    bottom: 2rem;
    width: 100%;
    text-align: center;
    z-index: 10;
  }

  .card-footer h3 {
    font-size: 1.5rem;
    font-weight: 700;
    color: white;
    margin-bottom: 0.25rem;
  }

  .card-footer p {
    color: #86c022;
    font-size: 0.875rem;
  }

  @keyframes spin {
    from {
      transform: rotate(0deg);
    }
    to {
      transform: rotate(360deg);
    }
  }

  @keyframes shimmer {
    0% {
      transform: translateX(-100%);
    }
    100% {
      transform: translateX(100%);
    }
  }
</style>
