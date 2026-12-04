/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'ui-sans-serif', 'system-ui', 'sans-serif'],
      },
      colors: {
        graphite: '#202126',
        mist: '#f4f6f8',
        ink: '#34363d',
        teal: '#0f8b8d',
        coral: '#d85b4a',
        amber: '#d79b2d',
        grape: '#6b5ca5',
      },
      boxShadow: {
        panel: '0 12px 32px rgba(32, 33, 38, 0.08)',
      },
    },
  },
  plugins: [],
};

