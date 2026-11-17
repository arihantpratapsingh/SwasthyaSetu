import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
    "./lib/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        emerald: {
          deep: "#064E3B",
          DEFAULT: "#10B981",
          mint: "#D1FAE5",
        },
        chrome: {
          DEFAULT: "#C9D1D9",
          light: "#E6EBF0",
          dark: "#8A97A4",
        },
        offwhite: "#F8FAFC",
        charcoal: "#17211D",
      },
      fontFamily: {
        sans: ["var(--font-sans)", "system-ui", "sans-serif"],
        display: ["var(--font-display)", "var(--font-sans)", "sans-serif"],
      },
      boxShadow: {
        ambient: "0 20px 60px -20px rgba(6, 78, 59, 0.18)",
        chrome: "0 1px 0 rgba(255,255,255,0.9) inset, 0 -1px 0 rgba(138,151,164,0.25) inset, 0 12px 30px -12px rgba(23,33,29,0.18)",
        glow: "0 0 0 1px rgba(16,185,129,0.18), 0 18px 40px -18px rgba(16,185,129,0.45)",
      },
      borderRadius: {
        "4xl": "2rem",
        "5xl": "2.75rem",
      },
      keyframes: {
        float: {
          "0%, 100%": { transform: "translateY(0) rotate(0deg)" },
          "50%": { transform: "translateY(-14px) rotate(1.5deg)" },
        },
        drift: {
          "0%, 100%": { transform: "translate3d(0,0,0) scale(1)" },
          "50%": { transform: "translate3d(12px,-18px,0) scale(1.04)" },
        },
        shimmer: {
          "0%": { backgroundPosition: "-200% 0" },
          "100%": { backgroundPosition: "200% 0" },
        },
      },
      animation: {
        float: "float 9s ease-in-out infinite",
        drift: "drift 14s ease-in-out infinite",
        shimmer: "shimmer 6s linear infinite",
      },
    },
  },
  plugins: [],
};

export default config;
