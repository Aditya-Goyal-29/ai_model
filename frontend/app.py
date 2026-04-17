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
    page_icon="🎓",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional look
st.markdown("""
<style>
    @import url('[fonts.googleapis.com](https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap)');
    
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem 0;
    }
    
    .stApp {
        background: #f8fafc;
    }
    
    h1 {
        color: #1e293b;
        font-family: 'Poppins', sans-serif;
        font-weight: 700;
        font-size: 3rem;
        text-align: center;
        margin-bottom: 1rem;
        text-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    .stButton > button {
        background: linear-gradient(45deg, #6366f1, #8b5cf6);
        color: white;
        border-radius: 12px;
        border: none;
        padding: 0.75rem 2rem;
        font-weight: 600;
        font-size: 1.1rem;
        font-family: 'Poppins', sans-serif;
        box-shadow: 0 10px 30px rgba(99, 102, 241, 0.4);
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 15px 40px rgba(99, 102, 241, 0.6);
    }
    
    .stTextInput > div > div > input {
        border-radius: 12px;
        border: 2px solid #e2e8f0;
        padding: 0.75rem;
        font-family: 'Poppins', sans-serif;
        font-weight: 500;
    }
    
    .stSelectbox > div > div > select {
        border-radius: 12px;
        border: 2px solid #e2e8f0;
        padding: 0.75rem;
        font-family: 'Poppins', sans-serif;
        font-weight: 500;
    }
    
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 20px;
        box-shadow: 0 10px 40px rgba(0,0,0,0.1);
        border: 1px solid #f1f5f9;
    }
    
    .glass-card {
        background: rgba(255,255,255,0.95);
        backdrop-filter: blur(20px);
        border-radius: 24px;
        border: 1px solid rgba(255,255,255,0.2);
        box-shadow: 0 20px 60px rgba(0,0,0,0.1);
        padding: 2rem;
        margin: 1rem 0;
    }
    
    .success-box {
        background: linear-gradient(45deg, #10b981, #059669);
        color: white;
        padding: 1rem;
        border-radius: 16px;
        text-align: center;
        font-weight: 600;
    }
    
    .warning-box {
        background: linear-gradient(45deg, #f59e0b, #d97706);
        color: white;
        padding: 1rem;
        border-radius: 16px;
        text-align: center;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# Header with animated gradient title
st.markdown("""
<div style='text-align: center; margin-bottom: 3rem;'>
    <h1>🎓 Smart Attendance Pro</h1>
    <p style='color: #64748b; font-size: 1.3rem; font-weight: 500; font-family: Poppins;'>AI-Powered Face Recognition System</p>
</div>
""", unsafe_allow_html=True)

# Sidebar for navigation and info
with st.sidebar:
    st.markdown("""
    <div class='glass-card' style='text-align: center;'>
        <h3 style='color: #1e293b; margin-top: 0;'>📊 Quick Stats</h3>
    """, unsafe_allow_html=True)
    
    if os.path.exists("attendance.csv"):
        df = pd.read_csv("attendance.csv")
        total_students = df['Name'].nunique() if 'Name' in df.columns else 0
        total_records = len(df)
        st.metric("Total Students", total_students)
        st.metric("Attendance Records", total_records)
    else:
        st.metric("Total Students", "0")
        st.metric("Attendance Records", "0")
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; padding: 1rem;'>
        <h4 style='color: #475569;'>✨ Features</h4>
        <ul style='font-size: 0.9rem; color: #64748b; text-align: left;'>
            <li>• Real-time face recognition</li>
            <li>• Multi-subject support</li>
            <li>• Instant attendance marking</li>
            <li>• Live dashboard</li>
            <li>• Image gallery</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

# Main content with tabs
tab1, tab2, tab3, tab4 = st.tabs(["👤 Register Student", "📸 Mark Attendance", "📊 Dashboard", "🖼️ Gallery"])

with tab1:
    st.markdown("""
    <div class='glass-card'>
        <h3 style='color: #1e293b; text-align: center;'>Register New Student Face</h3>
        <p style='color: #64748b; text-align: center;'>Capture and save face encoding for future recognition</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    with col1:
        name = st.text_input("👤 Student Name", placeholder="Enter full name...", 
                           help="Enter the student's full name for identification")
    
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🎥 Register Face", use_container_width=True, key="register"):
            with st.spinner("🔍 Detecting face..."):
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
                            st.success(f"✅ **{name}'s face registered successfully!**")
                            st.balloons()
                        else:
                            st.error("❌ No face detected. Please ensure good lighting and face the camera.")
                    except Exception as e:
                        st.error("❌ Registration failed. Please try again.")
                cap.release()

with tab2:
    st.markdown("""
    <div class='glass-card'>
        <h3 style='color: #1e293b; text-align: center;'>Mark Attendance</h3>
        <p style='color: #64748b; text-align: center;'>Select subject and start live recognition</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 3])
    with col1:
        subject = st.selectbox("📚 Subject", 
                             ["Mathematics", "Physics", "Chemistry", "Computer Science", "Biology"],
                             help="Choose the subject for today's attendance")
    
    with col2:
        if st.button("🚀 Start Attendance Scanner", use_container_width=True):
            st.markdown("""
            <div class='success-box'>
                📸 Live scanning started! Look at the camera...
            </div>
            """, unsafe_allow_html=True)
            
            cap = cv2.VideoCapture(0)
            FRAME = st.empty()
            known_encodings, known_names = load_faces()
            matched = False
            
            for i in range(80):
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
                            🎉 **{person}** marked present for **{subject}!** ✅
                        </div>
                        """, unsafe_allow_html=True)
                        st.balloons()
                        matched = True
                        break
                
                FRAME.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), use_container_width=True)
                
                if matched:
                    break
                time.sleep(0.1)
            
            cap.release()
            time.sleep(1)
            st.rerun()

with tab3:
    st.markdown("""
    <div class='glass-card'>
        <h3 style='color: #1e293b;'>📊 Real-time Dashboard</h3>
    </div>
    """, unsafe_allow_html=True)
    
    if os.path.exists("attendance.csv"):
        df = pd.read_csv("attendance.csv")
        
        if "Subject" not in df.columns:
            df["Subject"] = "Unknown"
        
        # Metrics row
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Students", df['Name'].nunique())
        col2.metric("Total Records", len(df))
        col3.metric("Today's Attendance", len(df[df['Time'].str.contains(datetime.now().strftime('%Y-%m-%d'))]))
        col4.metric("Avg Attendance", f"{len(df)/df['Name'].nunique():.1f}/day")
        
        # Charts row
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("<h4 style='color: #1e293b;'>👥 Student Attendance</h4>", unsafe_allow_html=True)
            st.bar_chart(df["Name"].value_counts().head(10), height=400)
        
        with col2:
            st.markdown("<h4 style='color: #1e293b;'>📚 Subject-wise</h4>", unsafe_allow_html=True)
            st.bar_chart(df["Subject"].value_counts(), height=400)
        
        st.markdown("---")
        st.markdown("<h4 style='color: #1e293b;'>📋 Recent Attendance Records</h4>", unsafe_allow_html=True)
        st.dataframe(df.tail(20), use_container_width=True)
        
    else:
        st.markdown("""
        <div class='warning-box'>
            📭 No attendance records yet. Start by registering students and marking attendance!
        </div>
        """, unsafe_allow_html=True)

with tab4:
    st.markdown("""
    <div class='glass-card'>
        <h3 style='color: #1e293b;'>🖼️ Recent Attendance Photos</h3>
        <p style='color: #64748b;'>Latest captured images from attendance sessions</p>
    </div>
    """, unsafe_allow_html=True)
    
    folder = "data/attendance_images"
    if os.path.exists(folder):
        images = sorted(os.listdir(folder), reverse=True)
        
        if images:
            cols = st.columns(5)
            for i, img in enumerate(images[:5]):
                with cols[i]:
                    st.image(os.path.join(folder, img), 
                           caption=img.split('_')[-1].split('.')[0],
                           use_container_width=True)
        else:
            st.info("📸 No images yet. Mark some attendance to see captures here!")
    else:
        st.info("📸 No images folder found. Attendance captures will appear here!")

# Footer
st.markdown("""
<div style='text-align: center; padding: 2rem; color: #64748b; font-family: Poppins;'>
    <p>✨ Powered by AI Face Recognition | Built with ❤️ for seamless classroom management</p>
</div>
""", unsafe_allow_html=True)
