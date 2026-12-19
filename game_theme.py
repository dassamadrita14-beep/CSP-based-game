"""CSS theme for the Streamlit mystery game."""

CSS = """
<style>
.stApp {background: radial-gradient(circle at 20% 0%, #2a2d4a 0%, #14152a 60%, #0b0c18 100%);}
.stApp, .stApp p, .stApp li, .stApp label, .stApp span,
[data-testid="stMarkdownContainer"], [data-testid="stMetricValue"],
[data-testid="stMetricLabel"], [data-testid="stCheckbox"] {color: #ecebf5;}
[data-testid="stSidebar"] {background: #101122;}
[data-testid="stHeader"] {background: transparent;}
.hero {text-align:center; padding: 30px 0 10px 0;}
.magnifier {font-size: 90px; line-height: 1;}
.game-title {font-family: Georgia, 'Times New Roman', serif; font-size: 64px; font-weight: 900;
  letter-spacing: 6px; margin: 6px 0; color: #ffd166 !important; text-shadow: 0 4px 24px rgba(255,209,102,.45);}
.tagline {font-size: 19px; color: #b8b6d6 !important; margin-bottom: 18px;}
.h2 {font-family: Georgia, serif; font-size: 36px; color: #ffd166; text-align:center; margin: 6px 0 14px 0;}
.card {background: rgba(255,255,255,.06); border: 1px solid rgba(255,255,255,.14); border-radius: 18px;
  padding: 14px 12px; text-align: center; height: 100%;}
.card > img {display:block; margin: 0 auto 8px auto;}
.card .nm {font-size: 22px; font-weight: 800; color: #ffd166;}
.card .rl {font-size: 14px; color: #8fd3ff; font-weight: 700; margin-bottom: 4px;}
.card .bio {font-size: 14px; color: #c9c7e3;}
.story {background: rgba(255,255,255,.07); border-left: 6px solid #ffd166; border-radius: 12px;
  padding: 18px 22px; font-size: 19px; line-height: 1.6;}
.loc {border-radius: 16px; position: relative; display:flex; align-items:center; justify-content:center;
  box-shadow: 0 6px 18px rgba(0,0,0,.4); overflow: hidden;}
.loc-emoji {filter: drop-shadow(0 4px 6px rgba(0,0,0,.5));}
.loc-label {position:absolute; bottom:6px; left:0; right:0; text-align:center; font-weight:800;
  color:#fff; text-shadow: 0 2px 6px #000; font-size: 15px;}
.tag {display:inline-block; background: rgba(255,255,255,.1); border-radius: 20px; padding: 3px 11px;
  margin: 3px 4px 3px 0; font-size: 14px; white-space: nowrap;}
.legend {line-height: 2.0;}
.clue {background: rgba(255,209,102,.10); border: 1px solid rgba(255,209,102,.35); border-radius: 12px;
  padding: 10px 14px; margin-bottom: 8px; font-size: 18px;}
.clue.new {background: rgba(255,209,102,.24); border-color: #ffd166;}
.clue .num {display:inline-block; width: 28px; height: 28px; line-height: 28px; text-align:center;
  background:#ffd166; color:#222; border-radius: 50%; font-weight: 800; margin-right: 10px; font-size: 15px;}
.chip {display:inline-block; background: rgba(255,255,255,.12); border-radius: 8px; padding: 1px 6px;
  margin: 2px; font-size: 17px; vertical-align: middle;}
.chip.sure {background: rgba(46,204,113,.35); border: 1px solid #2ecc71;}
.row-label {font-size: 12px; color: #9a98bb; margin-top: 6px;}
.status-ok {color:#ff8a80; font-weight: 800;} .status-clear {color:#69f0ae; font-weight: 800;}
.verdict {text-align:center; font-family: Georgia, serif; font-size: 48px; font-weight: 900; margin: 8px 0;}
.win {color:#69f0ae;} .lose {color:#ff8a80;}
div.stButton > button {border-radius: 12px; font-weight: 700;}
</style>
"""
