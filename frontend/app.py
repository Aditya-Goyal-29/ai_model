import streamlit as st
import pandas as pd
import cv2
import os
import numpy as np
import sys
import time
from datetime import datetime
import streamlit.components.v1 as components

# Backend imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from backend.core.face_engine import load_faces, recognize
from backend.core.attendance import mark_attendance

# Page config
st.set_page_config(
    page_title="Smart Attendance Pro", 
    layout="wide",
    page_icon="💠",
    initial_sidebar_state="expanded"
)

# Custom CSS for a sleek, dark-themed world-class UI
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');
    
    /* Overall app styling */
    .stApp {
        background-color: #0B0F19;
        background-image: 
            radial-gradient(at 0% 0%, rgba(15, 23, 42, 1) 0, transparent 50%), 
            radial-gradient(at 50% 0%, rgba(30, 27, 75, 0.6) 0, transparent 50%), 
            radial-gradient(at 100% 0%, rgba(15, 23, 42, 1) 0, transparent 50%);
        background-attachment: fixed;
        color: #E2E8F0;
        font-family: 'Outfit', sans-serif;
    }
    
    header {visibility: hidden;}

    h1, h2, h3, h4, h5, h6, p, span, div, input, select, button {
        font-family: 'Outfit', sans-serif;
    }

    h1 {
        background: linear-gradient(135deg, #A855F7 0%, #3B82F6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 3.5rem !important;
        letter-spacing: -0.05em;
        text-align: center;
        margin-bottom: 0.5rem;
    }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #6366F1 0%, #A855F7 100%);
        color: white;
        border-radius: 12px;
        border: none;
        padding: 0.6rem 1.5rem;
        font-weight: 600;
        font-size: 1rem;
        box-shadow: 0 4px 14px 0 rgba(99, 102, 241, 0.39);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        width: 100%;
        margin-top: 10px;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px) scale(1.02);
        box-shadow: 0 6px 20px rgba(99, 102, 241, 0.5);
    }

    /* Inputs and Selects */
    .stTextInput > div > div > input, .stSelectbox > div > div > select {
        background-color: rgba(30, 41, 59, 0.5) !important;
        border: 1px solid rgba(148, 163, 184, 0.2) !important;
        color: #F8FAFC !important;
        border-radius: 12px;
        padding: 0.75rem 1rem;
        transition: all 0.3s ease;
    }

    .stTextInput > div > div > input:focus, .stSelectbox > div > div > select:focus {
        border-color: #A855F7 !important;
        box-shadow: 0 0 0 2px rgba(168, 85, 247, 0.2) !important;
    }
    
    /* Tabs styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background-color: transparent;
        padding: 10px 0;
    }

    .stTabs [data-baseweb="tab"] {
        background-color: rgba(30, 41, 59, 0.4);
        border-radius: 10px;
        border: 1px solid rgba(255, 255, 255, 0.05);
        padding: 8px 16px;
        color: #94A3B8;
        font-weight: 500;
        transition: all 0.3s ease;
    }

    .stTabs [aria-selected="true"] {
        background-color: rgba(99, 102, 241, 0.15);
        border: 1px solid rgba(99, 102, 241, 0.4);
        color: #818CF8 !important;
        box-shadow: 0 0 15px rgba(99, 102, 241, 0.1);
    }

    /* Glass effect cards */
    .glass-card {
        background: rgba(30, 41, 59, 0.4);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border-radius: 20px;
        border: 1px solid rgba(255, 255, 255, 0.08);
        box-shadow: 0 10px 30px -10px rgba(0, 0, 0, 0.5);
        padding: 2rem;
        margin: 1.5rem 0;
        transition: transform 0.3s ease;
    }
    
    .glass-card:hover {
        transform: translateY(-4px);
    }

    .glass-card h3 {
        margin-top: 0;
        color: #F8FAFC;
        font-weight: 600;
    }
    
    .glass-card p {
        color: #94A3B8;
        font-size: 0.95rem;
    }

    /* Sidebar tweaks */
    [data-testid="stSidebar"] {
        background-color: rgba(15, 23, 42, 0.6) !important;
        backdrop-filter: blur(20px);
        border-right: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    /* Metrics inside container */
    [data-testid="metric-container"] {
        background: rgba(30, 41, 59, 0.4);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        backdrop-filter: blur(8px);
    }
    
    [data-testid="stMetricLabel"] {
        font-size: 1rem !important;
        color: #94A3B8 !important;
        font-weight: 500 !important;
    }
    
    [data-testid="stMetricValue"] {
        font-size: 2.2rem !important;
        font-weight: 700 !important;
        background: linear-gradient(135deg, #6366F1 0%, #A855F7 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    /* Alerts and Messages */
    .success-box {
        background: rgba(16, 185, 129, 0.1);
        border: 1px solid rgba(16, 185, 129, 0.2);
        color: #34D399;
        padding: 1rem 1.5rem;
        border-radius: 12px;
        text-align: center;
        font-weight: 500;
        box-shadow: 0 4px 15px rgba(16, 185, 129, 0.1);
        margin: 1rem 0;
    }
    
    .warning-box {
        background: rgba(245, 158, 11, 0.1);
        border: 1px solid rgba(245, 158, 11, 0.2);
        color: #FBBF24;
        padding: 1rem 1.5rem;
        border-radius: 12px;
        text-align: center;
        font-weight: 500;
        margin: 1rem 0;
    }

    /* DataFrame adjustments */
    [data-testid="stDataFrame"] {
        border-radius: 16px;
        overflow: hidden;
        border: 1px solid rgba(255,255,255,0.05);
    }
</style>
""", unsafe_allow_html=True)

# Header with animated gradient title and subtitle
st.markdown("""
<div style='text-align: center; margin-bottom: 2rem; margin-top: -2rem;'>
    <h1>Smart Attendance</h1>
    <p style='color: #94A3B8; font-size: 1.1rem; font-weight: 400; max-width: 600px; margin: 0 auto; letter-spacing: 0.5px;'>
        Next-Generation Face Recognition & Classroom Intelligence
    </p>
</div>
""", unsafe_allow_html=True)

# Sidebar for navigation and info
with st.sidebar:
    st.markdown("""
    <div style='text-align: left; margin-bottom: 1rem;'>
        <h3 style='color: #F8FAFC; margin-top: 0; display: flex; align-items: center; gap: 8px;'>
            <span style='font-size: 1.5rem;'>⚡</span> Core Status
        </h3>
    </div>
    """, unsafe_allow_html=True)
    
    if os.path.exists("attendance.csv"):
        df = pd.read_csv("attendance.csv")
        total_students = df['Name'].nunique() if 'Name' in df.columns else 0
        total_records = len(df)
        st.metric("Enrolled Students", total_students)
        st.metric("Total Check-ins", total_records)
    else:
        st.metric("Enrolled Students", "0")
        st.metric("Total Check-ins", "0")
    
    st.markdown("---")
    st.markdown("""
    <div style='padding: 0.5rem;'>
        <h4 style='color: #F8FAFC; margin-bottom: 1rem; font-size: 1.1rem;'>Platform Capabilities</h4>
        <div style='font-size: 0.95rem; color: #94A3B8; display: flex; flex-direction: column; gap: 12px;'>
            <div style="display: flex; align-items: center; gap: 10px;">
                <div style="background: rgba(99, 102, 241, 0.2); padding: 6px; border-radius: 6px; color: #818CF8;">👁️</div>
                <span>Real-time face tracking</span>
            </div>
            <div style="display: flex; align-items: center; gap: 10px;">
                <div style="background: rgba(168, 85, 247, 0.2); padding: 6px; border-radius: 6px; color: #C084FC;">📚</div>
                <span>Multi-subject handling</span>
            </div>
            <div style="display: flex; align-items: center; gap: 10px;">
                <div style="background: rgba(52, 211, 153, 0.2); padding: 6px; border-radius: 6px; color: #34D399;">⚡</div>
                <span>Instant verification</span>
            </div>
            <div style="display: flex; align-items: center; gap: 10px;">
                <div style="background: rgba(244, 63, 94, 0.2); padding: 6px; border-radius: 6px; color: #FB7185;">📊</div>
                <span>Live intelligence dashboard</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# Main content with styled tabs
tab1, tab2, tab3, tab4 = st.tabs(["👤 Student Onboarding", "📷 Session Scanner", "📈 Intelligence Hub", "🖼️ Event Gallery"])

with tab1:
    st.markdown("""
    <div class='glass-card'>
        <h3>👤 Student Onboarding</h3>
        <p>Register a new student identity to the facial recognition database. Please ensure good lighting and look directly into the camera.</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2 = st.columns([2, 1])
    with col1:
        name = st.text_input("Full Name", placeholder="e.g., Alex Johnson", 
                           help="Enter the exact name as per identity documents")
    
    with col2:
        st.markdown("<div style='height: 0px;'></div>", unsafe_allow_html=True)
        if st.button("Initialize Biometrics", use_container_width=True, key="register"):
            with st.spinner("Locking coordinates and extracting features..."):
                cap = cv2.VideoCapture(0)
                ret, frame = cap.read()
                
                if ret:
                    try:
                        import face_recognition
                        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                        faces = face_recognition.face_locations(rgb)
                        
                        if faces:
                            encoding = face_recognition.face_encodings(rgb, faces)[0]
                            os.makedirs("data/faces", exist_ok=True)
                            np.save(f"data/faces/{name}", encoding)
                            st.markdown(f"""
                            <div class='success-box'>
                                <b>✅ Successfully verified and registered {name}!</b>
                            </div>
                            """, unsafe_allow_html=True)
                            st.balloons()
                        else:
                            st.markdown("""
                            <div class='warning-box'>
                                ⚠️ No face detected. Please ensure good lighting and face the camera directly.
                            </div>
                            """, unsafe_allow_html=True)
                    except Exception as e:
                        st.error("Biometric registration interrupted. Please try again.")
                cap.release()

with tab2:
    st.markdown("""
    <div class='glass-card'>
        <h3>📷 Live Attendance Scanner</h3>
        <p>Initialize the facial recognition engine to automatically log attendance for the selected session.</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2 = st.columns([1, 2])
    with col1:
        subject = st.selectbox("Current Session / Subject", 
                             ["Advanced Mathematics", "Quantum Physics", "Organic Chemistry", "Computer Science", "Molecular Biology"],
                             help="Select the context for this attendance block")
    
    with col2:
        st.markdown("<div style='height: 0px;'></div>", unsafe_allow_html=True)
        if st.button("Start Vision Engine", use_container_width=True):
            st.markdown("""
            <div class='success-box' style='background: rgba(99, 102, 241, 0.1); border-color: rgba(99, 102, 241, 0.2); color: #818CF8;'>
                 <b>Vision engine active! Monitoring stream...</b>
            </div>
            """, unsafe_allow_html=True)
            
            # Using an empty placeholder for the stream
            video_container = st.container()
            with video_container:
                FRAME = st.empty()
                
            cap = cv2.VideoCapture(0)
            known_encodings, known_names = load_faces()
            matched = False
            
            # Progress bar for scanning duration
            progress_bar = st.progress(0)
            
            for i in range(80):
                progress_bar.progress(int((i/80)*100))
                ret, frame = cap.read()
                if not ret:
                    break
                
                results = recognize(frame, known_encodings, known_names)
                
                for person, (top, right, bottom, left) in results:
                    if person != "Unknown":
                        mark_attendance(person, subject)
                        os.makedirs("data/attendance_images", exist_ok=True)
                        filename = datetime.now().strftime("%Y%m%d_%H%M%S")
                        cv2.imwrite(f"data/attendance_images/{person}_{filename}.jpg", frame)
                        
                        st.markdown(f"""
                        <div class='success-box'>
                             <b>Match Confirmed: {person} logged for {subject}!</b> 
                        </div>
                        """, unsafe_allow_html=True)
                        st.balloons()
                        matched = True
                        break
                
                FRAME.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), use_container_width=True)
                
                if matched:
                    break
                time.sleep(0.1)
            
            progress_bar.empty()
            cap.release()
            time.sleep(1)
            st.rerun()

with tab3:
    st.markdown("""
    <div class='glass-card'>
        <h3>📈 Intelligence Hub</h3>
        <p>Live metrics and historical data tracking for all sessions.</p>
    </div>
    """, unsafe_allow_html=True)
    
    if os.path.exists("attendance.csv"):
        df = pd.read_csv("attendance.csv")
        
        if "Subject" not in df.columns:
            df["Subject"] = "Unknown"
        
        st.markdown("<br>", unsafe_allow_html=True)
        # Metrics row
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Unique Students", df['Name'].nunique())
        col2.metric("Total Logs", len(df))
        col3.metric("Today's Captures", len(df[df['Time'].str.contains(datetime.now().strftime('%Y-%m-%d'))]))
        col4.metric("Daily Average", f"{len(df)/(df['Name'].nunique() or 1):.1f}")
        
        st.markdown("<br><br>", unsafe_allow_html=True)
        # Charts row
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("<h4 style='color: #F8FAFC; margin-bottom: 1rem;'>Participation by Student</h4>", unsafe_allow_html=True)
            st.bar_chart(df["Name"].value_counts().head(10), height=350)
        
        with col2:
            st.markdown("<h4 style='color: #F8FAFC; margin-bottom: 1rem;'>Distribution by Subject</h4>", unsafe_allow_html=True)
            st.bar_chart(df["Subject"].value_counts(), height=350)
        
        st.markdown("<br><hr style='border-color: rgba(255,255,255,0.05);'><br>", unsafe_allow_html=True)
        st.markdown("<h4 style='color: #F8FAFC; margin-bottom: 1rem;'>Raw Event Stream</h4>", unsafe_allow_html=True)
        st.dataframe(df.tail(20).iloc[::-1], use_container_width=True)
        
    else:
        st.markdown("""
        <div class='warning-box'>
            📭 Data source empty. Initialize the biometric engine and log captures to populate the dashboard.
        </div>
        """, unsafe_allow_html=True)

with tab4:
    st.markdown("""
    <div class='glass-card'>
        <h3>🖼️ Event Gallery</h3>
        <p>Review the recent visual snapshots captured during verification phases.</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    folder = "data/attendance_images"
    if os.path.exists(folder):
        images = sorted(os.listdir(folder), reverse=True)
        
        if images:
            cols = st.columns(5)
            for i, img in enumerate(images[:10]):  # Let's show up to 10
                with cols[i % 5]:
                    student_id = img.split('_')[0]
                    st.image(os.path.join(folder, img), use_container_width=True)
                    st.markdown(f"<p style='text-align: center; font-size: 0.85rem; color: #94A3B8; margin-top: -10px;'>{student_id}</p>", unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style='text-align: center; color: #94A3B8; padding: 2rem;'>
                📸 Event stream empty. Awaiting first capture...
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style='text-align: center; color: #94A3B8; padding: 2rem;'>
            📸 Image volume uninitialized. Submitting an attendance log will create it.
        </div>
        """, unsafe_allow_html=True)

# Footer
st.markdown("""
<div style='text-align: center; padding: 3rem 0; color: #475569; font-family: Outfit; font-size: 0.9rem;'>
    <p>⚡ Powered by Advanced Vision Networks | Intelligent Classroom Infrastructure</p>
</div>
""", unsafe_allow_html=True)
