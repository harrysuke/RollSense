// The API origin must be known at build time (Nitro proxy rules are baked
// into the server bundle) and at runtime (SSR $fetch). NUXT_PUBLIC_API_ORIGIN
// doubles as Nuxt's runtime override, so one env var covers both.
const apiOrigin =
  process.env.NUXT_PUBLIC_API_ORIGIN || process.env.API_ORIGIN || 'http://127.0.0.1:8000'

export default defineNuxtConfig({
  ssr: true,
  devtools: { enabled: false },
  modules: ['@nuxtjs/tailwindcss'],
  css: ['~/assets/css/main.css'],
  app: {
    head: {
      titleTemplate: '%s · RollSense',
      meta: [
        { charset: 'utf-8' },
        { name: 'viewport', content: 'width=device-width, initial-scale=1' },
        {
          name: 'description',
          content: 'An interactive submission-grappling encyclopedia: typed transition flows, multilingual alias search, and reviewed technique data.',
        },
        { name: 'theme-color', content: '#f8fafc' },
      ],
      link: [
        { rel: 'icon', type: 'image/svg+xml', href: '/favicon.svg' },
        { rel: 'icon', type: 'image/x-icon', href: '/favicon.ico', sizes: '16x16 32x32 48x48' },
        { rel: 'apple-touch-icon', href: '/apple-touch-icon.png' },
        { rel: 'manifest', href: '/site.webmanifest' },
      ],
      // Applied before first paint so a stored dark preference never flashes light.
      script: [
        {
          tagPosition: 'head',
          innerHTML: `(function(){try{var t=localStorage.getItem('rollsense-theme')||'system';var d=t==='dark'||(t==='system'&&matchMedia('(prefers-color-scheme: dark)').matches);document.documentElement.classList.toggle('dark',d);document.documentElement.style.colorScheme=d?'dark':'light';var m=document.querySelector('meta[name="theme-color"]');if(m)m.content=d?'#0c1220':'#f8fafc';}catch(e){}})();`,
        },
      ],
    },
  },
  runtimeConfig: {
    public: {
      apiBase: '/v1',
      apiOrigin,
    },
  },
  routeRules: {
    // Nitro proxy rules apply to SSR $fetch as well as browser requests.
    // devProxy alone only handles external HTTP traffic, leaving SSR calls
    // to hit the Nuxt router instead of the API.
    '/v1/**': { proxy: `${apiOrigin}/v1/**` },
    '/health': { proxy: `${apiOrigin}/health` },
    '/metrics': { proxy: `${apiOrigin}/metrics` },
    '/techniques/**': { swr: 60 },
    '/belts/**': { swr: 60 },
    '/positions/**': { swr: 60 },
    '/dashboard': { swr: 60 },
    '/search': { swr: 10 },
    '/about': { swr: 60 },
  },
  tailwindcss: {
    cssPath: '~/assets/css/main.css',
    configPath: '~/tailwind.config.ts',
  },
  compatibilityDate: '2026-12-04',
})
