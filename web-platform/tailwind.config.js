/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './app/**/*.{js,ts,jsx,tsx,mdx}',
    './pages/**/*.{js,ts,jsx,tsx,mdx}',
    './components/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      fontSize: {
        '2xs': ['0.6875rem', { lineHeight: '0.875rem' }], // 11px
        '3xs': ['0.625rem', { lineHeight: '0.75rem' }],   // 10px
      },
      colors: {
        forest: {
          50: '#f0fdf4',
          100: '#dcfce7',
          500: '#22c55e',
          700: '#15803d',
          800: '#166534',
          900: '#14532d',
          950: '#052e16',
        },
        kisan: {
          green: '#2D6A4F',
          dark: '#1B4332',
          light: '#52B788',
          bg: '#D8F3DC',
          gold: '#E9C46A',
          coral: '#E76F51',
          teal: '#2A9D8F',
        }
      },
    },
  },
  plugins: [],
}
