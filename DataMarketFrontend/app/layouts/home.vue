<template>
  <div class="app-layout">
    <LayoutHeader />
    <main class="home-main">
      <slot />
    </main>
    <LayoutFooter />
  </div>
</template>

<style scoped>
  .app-layout {
    min-height: 100vh;
    background-color: #1b1b1b;
    color: white;
    position: relative;
    display: flex;
    flex-direction: column;
  }

  .home-main {
    flex: 1;
    width: 100%;
    max-width: 100%;
    margin: 0;
    padding: 0;
    position: relative;
    z-index: 1;
  }
</style>
