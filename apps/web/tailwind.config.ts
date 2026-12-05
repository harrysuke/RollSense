import type { Config } from 'tailwindcss'

/** Palette entries backed by CSS variables are redefined for dark mode in main.css. */
const themed = (name: string) => `rgb(var(--${name}) / <alpha-value>)`

export default <Config>{
  darkMode: 'class',
  content: [
    './components/**/*.{vue,js,ts}',
    './composables/**/*.{vue,js,ts}',
    './layouts/**/*.vue',
    './pages/**/*.vue',
    './app.vue',
  ],
  theme: {
    extend: {
      colors: {
        ink: {
          50: themed('ink-50'),
          100: themed('ink-100'),
          200: themed('ink-200'),
          300: themed('ink-300'),
          400: themed('ink-400'),
          500: themed('ink-500'),
          600: themed('ink-600'),
          700: themed('ink-700'),
          800: themed('ink-800'),
          900: themed('ink-900'),
        },
        brand: {
          50: themed('brand-50'),
          100: themed('brand-100'),
          200: themed('brand-200'),
          300: themed('brand-300'),
          400: themed('brand-400'),
          500: themed('brand-500'),
          600: themed('brand-600'),
          700: themed('brand-700'),
          800: themed('brand-800'),
          900: themed('brand-900'),
        },
        // Only the shades used as tinted surfaces / readable text are themed;
        // solid accent colours (e.g. emerald-600 on white) keep their defaults.
        emerald: { 50: themed('emerald-50'), 100: themed('emerald-100'), 200: themed('emerald-200'), 500: themed('emerald-500'), 700: themed('emerald-700'), 800: themed('emerald-800') },
        rose: { 50: themed('rose-50'), 200: themed('rose-200'), 700: themed('rose-700') },
        amber: { 50: themed('amber-50'), 200: themed('amber-200'), 500: themed('amber-500'), 600: themed('amber-600'), 700: themed('amber-700') },
        violet: { 50: themed('violet-50'), 100: themed('violet-100'), 700: themed('violet-700') },
        sky: { 100: themed('sky-100'), 700: themed('sky-700') },
        indigo: { 50: themed('indigo-50'), 200: themed('indigo-200'), 700: themed('indigo-700') },
        teal: { 50: themed('teal-50'), 700: themed('teal-700') },
        orange: { 50: themed('orange-50'), 700: themed('orange-700') },
        blue: { 100: themed('blue-100'), 800: themed('blue-800') },
        purple: { 100: themed('purple-100'), 800: themed('purple-800') },
        red: { 100: themed('red-100'), 800: themed('red-800') },
        slate: { 100: themed('slate-100'), 200: themed('slate-200'), 700: themed('slate-700') },
      },
      fontFamily: {
        sans: ['Inter', 'ui-sans-serif', 'system-ui', 'sans-serif'],
        display: ['Manrope', 'Inter', 'ui-sans-serif', 'system-ui', 'sans-serif'],
      },
      boxShadow: {
        card: '0 1px 2px rgba(15,23,42,.04), 0 8px 24px rgba(15,23,42,.05)',
        float: '0 12px 40px rgba(15,23,42,.12)',
      },
    },
  },
  plugins: [],
}
