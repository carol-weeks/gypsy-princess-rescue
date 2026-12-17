/* The look of The Gypsy Princess Rescue, in the style of Thunder Ridge Heroes: every screen has a big title,
   a row of pictures and its own background color. White text on these colors is easy to read (contrast 4.5 or more).
   The pictures are decoration only; screen readers skip them.
   Copyright (C) 2026 Carol. GPL-3.0-or-later. See LICENSE.
   The desktop version reads this same file, so the LOOK value must stay plain JSON, ending with a
   line that holds only a closing brace and semicolon. */
const LOOK = {
 "home": {"title": "The Gypsy Princess Rescue", "art": "👑 🎻 🌼 🦄 🏰 💖", "color": "#6a1b9a"},
 "stages": {
  "first_run": {"title": "Welcome", "art": "👑 🎻 🌼 🦄 🏰 💖", "color": "#6a1b9a"},
  "intro": {"title": "The Gypsy Princess Rescue", "art": "👑 🎻 🌼 🦄 🏰 💖", "color": "#6a1b9a"},
  "level": {"title": "Choose Your Level", "art": "🌱 🌷 👑", "color": "#4a148c"},
  "account": {"title": "Players", "art": "👤 💾 🔑", "color": "#6a1b9a"},
  "settings": {"title": "Settings", "art": "⚙️ 🎵 🔊", "color": "#37474f"},
  "manual": {"title": "Instruction Manual", "art": "📖 ❓", "color": "#37474f"},
  "scoreboard": {"title": "Scoreboard", "art": "🏆 ⭐", "color": "#4e342e"},
  "tale": {"title": "The Tale of the Gypsy Princess", "art": "🔥 📖 🌙 🎻", "color": "#5d4037"},
  "route": {"title": "The Journey", "art": "🌲 🛤️ 🦉 🏮", "color": "#1b5e20"},
  "quiz": {"title": "The Guardian's Questions", "art": "🛡️ ❓ 🐉", "color": "#283593"},
  "gate_done": {"title": "The Gate Opens", "art": "🚪 ✨ ⭐", "color": "#2e7d32"},
  "chest": {"title": "The Treasure Chest", "art": "🧰 💎 🗝️", "color": "#6d4c41"},
  "rescue": {"title": "The Rescue", "art": "🗝️ 👸 💖", "color": "#ad1457"},
  "life": {"title": "Life in Bellflower", "art": "🏡 🌸 🎻", "color": "#00695c"},
  "ending": {"title": "The End of the Story", "art": "🎉 👑 💖 🎆", "color": "#880e4f"},
  "mini_menu": {"title": "Mini Games", "art": "🎮 ⭐ 🦄", "color": "#1565c0"},
  "mini_game": {"title": "Mini Game", "art": "🎮 ⭐", "color": "#1565c0"},
  "mini_result": {"title": "Mini Game Finished", "art": "⭐ 🎉", "color": "#1565c0"}
 },
 "chapters": {
  "lantern": {"art": "🏰 🏮 👑", "color": "#4a148c"},
  "archive": {"art": "📜 🕯️ 📚", "color": "#3e2723"},
  "cave": {"art": "🐉 💎 🔥", "color": "#424242"},
  "stair": {"art": "🗝️ 🕯️ 🏰", "color": "#263238"},
  "bridge": {"art": "🌉 🌊 🦆", "color": "#01579b"},
  "forest": {"art": "🌿 🦉 🍄", "color": "#1b5e20"},
  "maze": {"art": "🌽 🧭 🌾", "color": "#795548"},
  "meadow": {"art": "🦄 🌸 🌈", "color": "#c2185b"},
  "vines": {"art": "🌹 🌿 🚪", "color": "#33691e"},
  "ball": {"art": "💃 🎻 👑", "color": "#880e4f"}
 },
 "chapter_stages": ["chapter", "chapter_end"]
};
