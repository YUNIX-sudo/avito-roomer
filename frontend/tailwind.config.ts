import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        "primary": "#00AA55",
        "primary-container": "#90F3B9",
        "on-primary": "#ffffff",
        "on-primary-container": "#00210E",
        "secondary": "#0099F7",
        "secondary-container": "#CBE6FF",
        "on-secondary": "#ffffff",
        "on-secondary-container": "#001D33",
        "surface": "#f5f5f5",
        "on-surface": "#000000",
        "on-surface-variant": "#4A4A4A",
        "surface-container": "#e0e0e0",
        "surface-container-low": "#eeeeee",
        "surface-container-lowest": "#ffffff"
      },
      fontFamily: {
        "headline": ["Inter", "sans-serif"],
        "body": ["Inter", "sans-serif"],
        "label": ["Inter", "sans-serif"]
      }
    }
  },
  plugins: [],
};

export default config;
