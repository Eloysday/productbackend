// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  compatibilityDate: '2025-07-15',
  devtools: { enabled: true },
  runtimeConfig: {
    public: {
      appEnv: process.env.NUXT_PUBLIC_APP_ENV || 'development',
      tosBaseUrl:
        process.env.NUXT_PUBLIC_TOS_BASE_URL || 'https://data-market-qa.tos-cn-beijing.volces.com/',
      apiBaseUrl: process.env.NUXT_PUBLIC_API_BASE_URL ?? '',
      deliveryBaseUrl:
        process.env.NUXT_PUBLIC_DELIVERY_BASE_URL || 'https://delivery.lumosbot.tech/',
      // hCaptcha 公开 sitekey。默认值是历史使用的 key，生产改用 env 注入
      hcaptchaSiteKey:
        process.env.NUXT_PUBLIC_HCAPTCHA_SITE_KEY || 'f510fd54-c3ac-49d4-b380-484605f24a8e',
    },
  },
  app: {
    head: {
      title: 'Data Market',
      link: [{ rel: 'icon', type: 'image/png', href: '/favicon.png' }],
      meta: [
        { charset: 'utf-8' },
        { name: 'viewport', content: 'width=device-width, initial-scale=1' },
        { name: 'description', content: 'Data Market' },
      ],
      script: [
        {
          id: 'LA_COLLECT',
          src: '//sdk.51.la/js-sdk-pro.min.js',
        },
        {
          innerHTML: `LA.init({id:"3PBBrC4C4nUJZ06D",ck:"3PBBrC4C4nUJZ06D",autoTrack:true,hashMode:true})`,
        },
      ],
    },
  },

  css: ['~/assets/css/main.css', '~/assets/css/theme.css'],

  // 开发服务器配置
  devServer: {
    port: 3000,
    host: '0.0.0.0',
  },

  imports: {
    dirs: ['composables/api'],
  },

  // 模块配置
  modules: ['@nuxtjs/i18n', '@nuxt/eslint', '@nuxt/image'],

  i18n: {
    locales: [
      {
        code: 'zh',
        iso: 'zh-CN',
        name: '简体中文',
        file: 'zh-CN.ts',
      },
      {
        code: 'en',
        iso: 'en-US',
        name: 'English',
        file: 'en-US.ts',
      },
    ],
    langDir: 'locales',
    defaultLocale: 'zh',
    strategy: 'no_prefix',
    detectBrowserLanguage: {
      useCookie: true,
      cookieKey: 'i18n_locale',
      redirectOn: 'root',
      alwaysRedirect: false,
    },
  },
  vite: {
    server: {
      watch: {
        usePolling: true,
        interval: 300,
      },
    },
  },

  ssr: true,
  nitro: {
    prerender: {
      crawlLinks: true,
      routes: ['/', '/admin', '/admin/login'],
    },
  },
})
