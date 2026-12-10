/**
 * PHANToM Grid :: Design System Tokens for Tailwind CSS (tailwind_tokens.js)
 * Version: v2.0.0-SOVEREIGN-PENTA-THEME
 */

module.exports = {
  theme: {
    extend: {
      colors: {
        forge: {
          bg: "#F4F3EF",
          iron: "#1F2428",
          brass: "#B45309",
          furnace: "#EA580C"
        },
        crimson: {
          void: "#0B0E14",
          hull: "#8B1E24",
          gold: "#C89D54",
          ion: "#A5F3FC"
        },
        aurelian: {
          ceramic: "#F8FAFC",
          baroque: "#D97706",
          navy: "#0F172A",
          antimatter: "#38BDF8"
        },
        sylvan: {
          ivory: "#FAF8F5",
          teal: "#0F766E",
          brass: "#B48A4E",
          emerald: "#10B981"
        },
        obsidian: {
          base: "#111318",
          champagne: "#C5A059",
          carbon: "#2A2F3A",
          plasma: "#60A5FA"
        }
      },
      fontFamily: {
        faction: ["Cinzel", "Trajan Pro", "serif"],
        section: ["DIN 1451", "Montserrat", "sans-serif"],
        telemetry: ["Share Tech Mono", "JetBrains Mono", "monospace"],
        subtitle: ["Montserrat ExtraBold", "Nunito Black", "sans-serif"]
      }
    }
  }
};
