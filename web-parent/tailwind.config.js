/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    // 自定义断点 - 与useResponsive保持一致
    screens: {
      'mobile': { 'max': '767px' },      // < 768px
      'tablet': { 'min': '768px', 'max': '1023px' },  // 768-1023px
      'desktop': { 'min': '1024px', 'max': '1919px' }, // 1024-1919px
      'wide': { 'min': '1920px' },       // >= 1920px
      // 标准断点(向上)
      'sm': '640px',
      'md': '768px',
      'lg': '1024px',
      'xl': '1280px',
      '2xl': '1920px',
    },
    extend: {
      colors: {
        primary: '#2563EB',
        secondary: '#3B82F6',
        cta: '#F97316',
        background: '#F8FAFC',
        text: '#1E293B',
        border: '#E2E8F0',
      },
      // 响应式间距
      spacing: {
        'mobile': '1rem',
        'tablet': '1.5rem',
        'desktop': '2rem',
        'wide': '2.5rem',
      },
      // 触摸目标最小尺寸
      minWidth: {
        'touch': '44px',
      },
      minHeight: {
        'touch': '44px',
      },
      // 响应式字体大小
      fontSize: {
        'responsive-xs': ['clamp(0.75rem, 2vw, 0.875rem)', { lineHeight: '1.5' }],
        'responsive-sm': ['clamp(0.875rem, 2.5vw, 1rem)', { lineHeight: '1.5' }],
        'responsive-base': ['clamp(1rem, 3vw, 1.125rem)', { lineHeight: '1.5' }],
        'responsive-lg': ['clamp(1.125rem, 3.5vw, 1.25rem)', { lineHeight: '1.5' }],
        'responsive-xl': ['clamp(1.25rem, 4vw, 1.5rem)', { lineHeight: '1.4' }],
        'responsive-2xl': ['clamp(1.5rem, 5vw, 2rem)', { lineHeight: '1.3' }],
      },
      // 容器最大宽度
      maxWidth: {
        'mobile': '100%',
        'tablet': '768px',
        'desktop': '1280px',
        'wide': '1920px',
      },
    },
  },
  plugins: [],
}
