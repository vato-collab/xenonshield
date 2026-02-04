import type { Config } from 'tailwindcss'

const config: Config = {
  content: ['./app/**/*.{ts,tsx}', './components/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        surface: '#0a0f1f',
        panel: 'rgba(16, 26, 48, 0.65)',
        neon: '#67f3ff',
        plasma: '#9d7bff',
        danger: '#ff5470',
        ember: '#ffb347'
      },
      boxShadow: {
        glow: '0 0 20px rgba(103, 243, 255, 0.35)'
      },
      backgroundImage: {
        'alien-grid': 'radial-gradient(circle at top left, rgba(103,243,255,0.12), transparent 40%), radial-gradient(circle at 20% 80%, rgba(157,123,255,0.14), transparent 45%), linear-gradient(120deg, rgba(15,23,42,0.95), rgba(3,7,18,0.95))'
      },
      keyframes: {
        pulseGlow: {
          '0%, 100%': { boxShadow: '0 0 10px rgba(103,243,255,0.4)' },
          '50%': { boxShadow: '0 0 30px rgba(103,243,255,0.8)' }
        },
        float: {
          '0%, 100%': { transform: 'translateY(0px)' },
          '50%': { transform: 'translateY(-8px)' }
        }
      },
      animation: {
        pulseGlow: 'pulseGlow 3s ease-in-out infinite',
        float: 'float 6s ease-in-out infinite'
      }
    }
  },
  plugins: []
}

export default config
