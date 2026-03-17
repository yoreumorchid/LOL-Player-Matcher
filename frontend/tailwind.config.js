/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'lck-black': '#0a0a0a',
        'lck-gold': '#d4af37',
        'lck-blue': '#0056b3',
        'lpl-red': '#ee1c25',
      },
      backgroundImage: {
        'esports-gradient': 'radial-gradient(circle, rgba(24,24,27,1) 0%, rgba(9,9,11,1) 100%)',
      }
    },
  },
  plugins: [],
}