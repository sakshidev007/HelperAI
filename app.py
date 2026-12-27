"""
Interactive Black Screen UX & Judge Telemetry Panel (Engineer 4 & 1)
Runs a clean, zero-distraction black-screen voice interface with a live debug panel.
"""
import streamlit as st
import json
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from packages.engine.state_machine import CitizenSession, Step
from packages.backend.llm_extractor import LLMFactExtractor

st.set_page_config(page_title="Ek Chakkar - Voice Public Service Navigator", layout="wide")

st.markdown("""
<style>
.black-screen {
    background-color: #050505;
    color: #00FF66;
    padding: 40px;
    border-radius: 12px;
    text-align: center;
    font-family: monospace;
    min-height: 400px;
}
.voice-indicator {
    font-size: 24px;
    margin-top: 20px;
    animation: blinker 1.5s linear infinite;
}
@keyframes blinker {
  50% { opacity: 0.3; }
}
</style>
""", unsafe_allow_html=True)

if "session" not in st.session_state:
    st.session_state.session = CitizenSession("SESSION_IND_2026_09")
    st.session_state.extractor = LLMFactExtractor()
    st.session_state.transcripts = []

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📱 Citizen View (Black-Screen Voice UX)")
    st.markdown('<div class="black-screen">'
                '<h1>[ EK CHAKKAR VOICE INTERFACE ]</h1>'
                '<p>Screen Dimmed • Wake Lock Active • Hands-Free</p>'
                '<div class="voice-indicator">🎙️ Listening for spoken input...</div>'
                '</div>', unsafe_allow_html=True)
    
    user_input = st.text_input("Simulate Spoken Audio Input (STT Transcript):", key="voice_input")
    if st.button("Send Spoken Turn"):
        sess = st.session_state.session
        ext = st.session_state.extractor
        
        st.session_state.transcripts.append(f"User: {user_input}")
        
        facts = ext.parse_speech_to_facts(user_input)
        if facts["out_of_bounds_flag"]:
            reply = "REFUSAL: I am authorized to assist only with official public service guidelines. I cannot process this request."
        elif sess.current_step == Step.CONSENT:
            reply = sess.process_consent(user_input)
        elif sess.current_step == Step.NEED:
            reply = sess.process_need(user_input)
        elif sess.current_step == Step.KEY_QUESTIONS:
            inc = facts["extracted_income"] if facts["extracted_income"] else 180000
            res = sess.process_key_questions(inc)
            reply = f"{res['message']} Source Proof: Page {res['proof_receipt']['page']}, Line {res['proof_receipt']['line']}."
        elif sess.current_step == Step.DOCUMENTS:
            for d_id, st_val in facts["document_mentions"].items():
                sess.update_document_status(d_id, st_val)
            cf = sess.generate_case_file()
            reply = "Thank you. Your Service-Readiness Case File has been generated."
        else:
            reply = "Your case file is ready for review."
            
        st.session_state.transcripts.append(f"Agent: {reply}")

with col2:
    st.subheader("🔍 Judge Telemetry & Source Citation Receipts")
    st.markdown("**Real-Time Transcript Log:**")
    for t in st.session_state.transcripts:
        st.write(t)
        
    st.divider()
    st.markdown("**1-Page Service-Readiness Case File Output:**")
    if st.session_state.session.current_step == Step.CASE_FILE:
        st.json(st.session_state.session.generate_case_file())
    else:
        st.info("Case file will generate automatically upon completing the 6-step voice journey.")
