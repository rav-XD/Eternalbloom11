/** @type {import('tailwindcss').Config} */
export default {
  content: {
    relative: true,
    files: ["./index.html", "./src/**/*.{js,jsx}"],
  },
  theme: {
    extend: {
      colors: {
        night: "#090b1a",
        moon: "#f2dfc2",
        bloom: "#cdb4e9",
      },
      fontFamily: {
        display: ["Italiana", "Georgia", "serif"],
        sans: ["DM Sans", "sans-serif"],
      },
    },
  },
  plugins: [],
};
