/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        background: '#0A0A0A',
        surface: '#141414',
        border: '#2A2A2A',
        primary: '#C0392B',
        'muted-red': '#7B241C',
        'text-primary': '#F0F0F0',
        'text-secondary': '#9B9B9B',
        'verdict-green': '#1E8449',
        'warning-yellow': '#D4AC0D',
        'danger-red': '#C0392B',
      },
      fontFamily: {
        display: ['Playfair Display', 'serif'],
        body: ['Inter', 'sans-serif'],
        mono: ['JetBrains Mono', 'monospace'],
      },
    },
  },
  plugins: [],
}
