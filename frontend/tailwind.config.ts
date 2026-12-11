import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        graph: {
          bg: "#0a0e1a",
          panel: "#0f1629",
          border: "#1e2d4a",
          accent: "#3b82f6",
          accent2: "#8b5cf6",
          person: "#10b981",
          tech: "#f59e0b",
          event: "#ef4444",
          jira: "#6366f1",
        },
      },
      fontFamily: {
        mono: ["JetBrains Mono", "Fira Code", "monospace"],
      },
    },
  },
  plugins: [],
};
export default config;
