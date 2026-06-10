import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Songo Pro - Anna", layout="centered")

# --- 1. GESTION DU STATE PYTHON ---
if "board" not in st.session_state:
    st.session_state.board = [7] * 14
    st.session_state.scores = [0, 0]
    st.session_state.tour = 0  # 0 = J1, 1 = J2
    st.session_state.message = "Le Joueur 1 commence !"

# Réception de l'action via les composants Streamlit (sans rechargement d'URL)
# Cette méthode règle le problème du jeu qui ne réagissait pas
action_data = st.text_input("action_trigger", key="action_trigger", label_visibility="collapsed")

if action_data:
    if action_data == "reset":
        st.session_state.board = [7] * 14
        st.session_state.scores = [0, 0]
        st.session_state.tour = 0
        st.session_state.message = "Partie réinitialisée. Joueur 1 commence !"
    elif action_data.startswith("play:"):
        pit = int(action_data.split(":")[1])
        board = st.session_state.board
        tour = st.session_state.tour
        
        # Logique et règles du Songo
        if (tour == 0 and pit > 6) or (tour == 1 and pit < 7):
            st.session_state.message = "❌ Ce n'est pas votre camp !"
        elif board[pit] == 0:
            st.session_state.message = "❌ Cette case est vide !"
        else:
            seeds = board[pit]
            board[pit] = 0
            current = pit
            while seeds > 0:
                current = (current + 1) % 14
                if current == pit:
                    current = (current + 1) % 14
                board[current] += 1
                seeds -= 1
            
            captured = 0
            while True:
                in_adversary_camp = (tour == 0 and 7 <= current <= 13) or (tour == 1 and 0 <= current <= 6)
                if in_adversary_camp and (board[current] in [2, 3, 4]):
                    captured += board[current]
                    board[current] = 0
                    current = (current - 1 + 14) % 14
                else:
                    break
            
            st.session_state.scores[tour] += captured
            st.session_state.tour = 1 - tour
            st.session_state.message = f"Au tour du Joueur {st.session_state.tour + 1}"
    
    # On vide le trigger et on relance proprement
    st.session_state.action_trigger = ""
    st.rerun()

# --- 2. PRÉPARATION DES DONNÉES POUR L'INTERFACE ---
board_json = st.session_state.board
s0, s1 = st.session_state.scores[0], st.session_state.scores[1]
active_0 = "active" if st.session_state.tour == 0 else ""
active_1 = "active" if st.session_state.tour == 1 else ""

p2_html = "".join([f'<div class="pit {"disabled" if st.session_state.tour == 0 else ""}" onclick="sendMove({i})"><span class="seeds">{board_json[i]}</span></div>' for i in range(13, 6, -1)])
p1_html = "".join([f'<div class="pit {"disabled" if st.session_state.tour == 1 else ""}" onclick="sendMove({i})"><span class="seeds">{board_json[i]}</span></div>' for i in range(0, 7)])

# --- 3. LE CODE HTML AVEC FOND BLEU, CHRONO ET PRÉNOM ---
html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        /* Fond d'écran bleu dégradé moderne */
        body {{ 
            background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 50%, #0f172a 100%); 
            font-family: 'Segoe UI', Arial, sans-serif; 
            color: #fff; 
            margin: 0; 
            padding: 10px; 
            display: flex; 
            justify-content: center;
            min-height: 100vh;
        }}
        .game-container {{ text-align: center; background: rgba(0, 0, 0, 0.5); padding: 20px; border-radius: 20px; width: 100%; max-width: 650px; box-shadow: 0 10px 30px rgba(0,0,0,0.5); border: 1px solid rgba(255,255,255,0.1); }}
        
        /* En-tête avec titre et Chronomètre */
        .header-area {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px; border-bottom: 1px solid rgba(255,255,255,0.1); padding-bottom: 10px; }}
        h1 {{ color: #e2e8f0; margin: 0; font-size: 1.8rem; letter-spacing: 1px; }}
        .timer {{ background: #1e293b; padding: 6px 12px; border-radius: 20px; color: #38bdf8; font-weight: bold; font-family: monospace; font-size: 1.1rem; border: 1px solid #0284c7; display: flex; align-items: center; gap: 5px; }}
        
        .scoreboard {{ display: flex; justify-content: space-between; margin-bottom: 15px; }}
        .score {{ background: #1e293b; padding: 10px 20px; border-radius: 8px; border: 2px solid transparent; font-size: 0.95rem; transition: all 0.3s; }}
        .score.active {{ border-color: #38bdf8; box-shadow: 0 0 15px rgba(56, 189, 248, 0.5); background: #0f172a; }}
        .score span {{ font-weight: bold; color: #f59e0b; font-size: 1.2rem; }}
        .status {{ font-size: 1.1rem; color: #cbd5e1; margin-bottom: 15px; font-weight: bold; min-height: 27px; }}
        
        /* Le magnifique plateau en bois conservé */
        .board {{ background: #5c3a21; border: 10px solid #362213; border-radius: 25px; padding: 20px; display: flex; flex-direction: column; gap: 20px; box-shadow: inset 0 0 25px rgba(0,0,0,0.9), 0 10px 20px rgba(0,0,0,0.4); }}
        .row {{ display: flex; justify-content: center; gap: 12px; }}
        .pit {{ width: 62px; height: 62px; background: #231408; border-radius: 50%; display: flex; justify-content: center; align-items: center; cursor: pointer; box-shadow: inset 0 6px 10px rgba(0,0,0,0.9), 0 2px 3px rgba(255,255,255,0.1); transition: all 0.15s ease; }}
        .pit:hover:not(.disabled) {{ background: #3a220f; transform: scale(1.08); box-shadow: inset 0 4px 8px rgba(0,0,0,0.8), 0 0 8px rgba(56,189,248,0.4); }}
        .pit.disabled {{ cursor: not-allowed; opacity: 0.35; pointer-events: none; }}
        .seeds {{ color: #f59e0b; font-size: 1.4rem; font-weight: bold; text-shadow: 2px 2px 4px rgba(0,0,0,0.9); }}
        
        .reset-btn {{ margin-top: 15px; background-color: #38bdf8; color: #0f172a; border: none; padding: 10px 20px; font-size: 0.9rem; font-weight: bold; border-radius: 6px; cursor: pointer; transition: background 0.2s; }}
        .reset-btn:hover {{ background-color: #7dd3fc; }}
        
        /* Signature avec ton prénom en bas */
        .footer-credit {{ margin-top: 20px; font-size: 0.85rem; color: #94a3b8; font-style: italic; letter-spacing: 0.5px; }}
        .footer-credit span {{ color: #38bdf8; font-weight: bold; font-style: normal; }}
    </style>
</head>
<body>
    <div class="game-container">
        <div class="header-area">
            <h1>🎴 Songo Master</h1>
            <div class="timer">⏱️ <span id="time-display">00:00</span></div>
        </div>
        
        <div class="scoreboard">
            <div class="score {active_1}">Joueur 2 (Haut) : <span>{s1}</span></div>
            <div class="score {active_0}">Joueur 1 (Bas) : <span>{s0}</span></div>
        </div>
        <div class="status">{st.session_state.message}</div>
        <div class="board">
            <div class="row">{p2_html}</div>
            <div class="row">{p1_html}</div>
        </div>
        <button class="reset-btn" onclick="resetGame()">Réinitialiser le jeu</button>
        
        <div class="footer-credit">Développé avec passion par <span>Anna</span></div>
    </div>

    <script>
        // Gestion du Chronomètre
        if (!window.parent.songoStartTime) {{
            window.parent.songoStartTime = Date.now();
        }}
        setInterval(() => {{
            const elapsed = Math.floor((Date.now() - window.parent.songoStartTime) / 1000);
            const mins = String(Math.floor(elapsed / 60)).padStart(2, '0');
            const secs = String(elapsed % 60).padStart(2, '0');
            document.getElementById('time-display').innerText = mins + ':' + secs;
        }}, 1000);

        // Système de communication ultra-stable avec Streamlit
        function sendMove(pitIndex) {{
            const inputs = window.parent.document.querySelectorAll('input[type="text"]');
            if(inputs.length > 0) {{
                inputs[0].value = "play:" + pitIndex;
                inputs[0].dispatchEvent(new Event('change', {{ bubbles: true }}));
            }}
        }}
        function resetGame() {{
            window.parent.songoStartTime = Date.now(); // Reset aussi le chrono
            const inputs = window.parent.document.querySelectorAll('input[type="text"]');
            if(inputs.length > 0) {{
                inputs[0].value = "reset";
                inputs[0].dispatchEvent(new Event('change', {{ bubbles: true }}));
            }}
        }}
    </script>
</body>
</html>
"""

# Masquer la zone de texte technique d'injection et afficher le jeu
st.markdown("<style>div[data-testid='stTextInput'] {display:none;}</style>", unsafe_allow_html=True)
components.html(html_content, height=530, scrolling=False)