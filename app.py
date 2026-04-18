import streamlit as st
import cv2
import numpy as np
from detector import IkeaDetector
from database import init_db, log_detection
import time

def main():
    st.set_page_config(page_title="IKEA Treasure Hunt", page_icon="🕵️‍♂️", layout="centered")
    init_db()

    # Define Hunt Clues
    CLUES = [
        {"target": "bottle", "question": "I help you stay hydrated during long walks in IKEA. Find me!", "hint": "Look in the Kitchen/Dining section."},
        {"target": "measurement_tape", "question": "Size matters! You need me to check if that sofa fits. Find me!", "hint": "I'm yellow and located near the furniture displays."},
        {"target": "ipson_box", "question": "I hold your secrets and your screws. Find the box!", "hint": "Check the office storage area."}
    ]

    # Session State Initialization
    if 'page' not in st.session_state:
        st.session_state.page = "reg" # reg -> rules -> game -> won
        st.session_state.username = ""
        st.session_state.mobile = ""
        st.session_state.clue_index = 0
        st.session_state.detector = IkeaDetector('products')

    # --- PAGE: REGISTRATION ---
    if st.session_state.page == "reg":
        st.image("ikealogo.png", width=150)
        st.header("IKEA Treasure Hunt")
        st.subheader("Join the AR Experience!")
        
        name = st.text_input("Full Name", placeholder="Enter name")
        mobile = st.text_input("Mobile Number", placeholder="10-digit number", max_chars=10)
        
        if st.button("CONTINUE", use_container_width=True):
            if name and len(mobile) == 10:
                st.session_state.username = name
                st.session_state.mobile = mobile
                st.session_state.page = "rules"
                st.rerun()
            else:
                st.error("Please enter valid name and mobile.")

    # --- PAGE: RULES ---
    elif st.session_state.page == "rules":
        st.header("How to Play!")
        st.markdown("""
        - **Explore**: Walk around IKEA to find the zones.
        - **Scan**: Use your camera to scan markers.
        - **Solve**: Solve clues to unlock levels.
        - **Win**: Complete all to earn rewards!
        """)
        if st.button("START HUNTING", use_container_width=True):
            st.session_state.page = "game"
            st.rerun()
        if st.button("Back"):
            st.session_state.page = "reg"
            st.rerun()

    # --- PAGE: GAME ---
    elif st.session_state.page == "game":
        current_clue = CLUES[st.session_state.clue_index]
        
        st.subheader(f"Level {st.session_state.clue_index + 1} of {len(CLUES)}")
        st.info(f"❓ **Clue:** {current_clue['question']}")
        
        with st.expander("Need a hint?"):
            st.write(current_clue['hint'])

        img_file = st.camera_input("Scan the object")

        if img_file is not None:
            file_bytes = np.asarray(bytearray(img_file.read()), dtype=np.uint8)
            frame = cv2.imdecode(file_bytes, 1)
            
            with st.spinner("Verifying..."):
                found_product, match_count = st.session_state.detector.detect_with_count(frame)
            
            if found_product == current_clue['target'] and match_count >= 30:
                st.success(f"✨ BULLSEYE! Found: {found_product}! ({match_count} matches)")
                log_detection(found_product)
                
                if st.session_state.clue_index + 1 < len(CLUES):
                    if st.button("NEXT LEVEL", use_container_width=True):
                        st.session_state.clue_index += 1
                        st.rerun()
                else:
                    st.session_state.page = "won"
                    st.rerun()
            else:
                st.error(f"❌ Try again! (Matches: {match_count}. Need 30.)")

    # --- PAGE: VICTORY ---
    elif st.session_state.page == "won":
        st.balloons()
        st.header("🎉 CONGRATULATIONS!")
        st.subheader(f"Well done, {st.session_state.username}!")
        st.write("You have found all the treasures.")
        
        st.markdown("""
        <div style="border: 3px dashed #0051ba; padding: 20px; text-align: center; font-size: 2em; background: #f9f9f9;">
            IKEA-WIN-2024
        </div>
        """, unsafe_allow_html=True)
        
        st.write("Show this code at checkout!")
        
        if st.button("Play Again"):
            st.session_state.page = "reg"
            st.session_state.clue_index = 0
            st.rerun()

if __name__ == "__main__":
    main()
