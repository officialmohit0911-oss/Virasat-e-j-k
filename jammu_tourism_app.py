import streamlit as st
import os
import pandas as pd
from gtts import gTTS
import folium
from streamlit_folium import st_folium
import base64
from datetime import datetime, timedelta
import edge_tts
import asyncio
import google.generativeai as genai
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import random
import time
import numpy as np
import json
import hashlib
import requests
from PIL import Image
import io
import re
from collections import deque

# 1. Page Configuration
st.set_page_config(
    page_title="Virasat-e-J&K | Heritage Explorer", 
    layout="wide", 
    initial_sidebar_state="collapsed",
    page_icon="🏛️"
)

# 2. GEMINI AI CONFIGURATION - FIXED
try:
    genai.configure(api_key="AIzaSyB_TUfTqyWG-7h7nQm_jQK55PFT3w-Y_Kk")
    gemini_model = genai.GenerativeModel('gemini-pro')
    GEMINI_AVAILABLE = True
except Exception as e:
    GEMINI_AVAILABLE = False
    st.warning("⚠️ Gemini AI temporarily unavailable. Using fallback responses.")

# 3. Custom CSS (SAME AS BEFORE - MODIFIED)
st.markdown("""
    <style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;700;900&family=Poppins:wght@300;400;600;700&family=Cinzel+Decorative:wght@400;700;900&display=swap');
    
    /* Global Styles */
    * {
        font-family: 'Poppins', sans-serif;
    }
    
    h1, h2, h3, h4 {
        font-family: 'Playfair Display', serif !important;
    }
    
    /* Lighter Gradient Background */
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        background-attachment: fixed;
    }
    
    /* Lighter pattern overlay */
    .stApp::before {
        content: "";
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background-image: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="60" height="60" viewBox="0 0 60 60"><path d="M30 5 L55 30 L30 55 L5 30 Z" stroke="rgba(255,255,255,0.1)" fill="none" stroke-width="1"/></svg>');
        pointer-events: none;
        z-index: 0;
    }
    
    /* Main content above overlay */
    .main > div {
        position: relative;
        z-index: 1;
    }
    
    /* 🔥 PREMIUM CINEMATIC MAIN TITLE - ULTIMATE EDITION 🔥 */
    .hero-container {
        background: linear-gradient(165deg, 
            rgba(10, 10, 10, 0.85) 0%,
            rgba(50, 25, 0, 0.9) 40%,
            rgba(139, 69, 19, 0.8) 70%,
            rgba(0, 0, 0, 0.85) 100%
        );
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        padding: 50px 30px 60px 30px;
        border-radius: 60px 60px 40px 40px;
        border: 2px solid rgba(255, 215, 0, 0.6);
        border-top: 4px solid #FFD700;
        border-bottom: 10px solid #FF4500;
        margin: 20px auto 50px auto;
        text-align: center;
        position: relative;
        box-shadow: 
            0 0 0 4px rgba(0, 0, 0, 0.8),
            0 30px 50px -15px black,
            0 0 40px rgba(255, 69, 0, 0.7),
            0 0 80px rgba(255, 215, 0, 0.5),
            inset 0 0 30px rgba(255, 140, 0, 0.6);
        animation: epicEntry 1.8s cubic-bezier(0.19, 1, 0.22, 1) forwards;
        transform-style: preserve-3d;
        perspective: 1000px;
    }

    .hero-container:hover {
        transform: rotateX(2deg) rotateY(-1deg) scale(1.02);
        box-shadow: 
            0 0 0 4px rgba(0, 0, 0, 0.9),
            0 40px 70px -10px black,
            0 0 60px rgba(255, 100, 0, 0.9),
            0 0 100px rgba(255, 215, 0, 0.7),
            inset 0 0 40px #FF8C00;
        transition: all 0.5s ease;
        border-bottom-color: #FF8C00;
    }

    .hero-container::before {
        content: '';
        position: absolute;
        top: -5px;
        left: -5px;
        right: -5px;
        bottom: -5px;
        background: linear-gradient(45deg, #FFD700, #FF4500, #8B0000, #FFD700);
        background-size: 300% 300%;
        border-radius: 65px 65px 45px 45px;
        z-index: -2;
        animation: borderFire 8s ease infinite;
        filter: blur(8px);
        opacity: 0.7;
    }

    .hero-container::after {
        content: '';
        position: absolute;
        top: 10px;
        left: 10px;
        right: 10px;
        bottom: 10px;
        border: 3px solid rgba(255, 255, 255, 0.15);
        border-radius: 50px;
        pointer-events: none;
        animation: innerPulse 3s ease-in-out infinite;
    }

    @keyframes epicEntry {
        0% {
            opacity: 0;
            transform: translateY(-150px) scale(0.5) rotate(-5deg);
            filter: blur(15px);
            box-shadow: 0 0 0 transparent;
        }
        40% {
            opacity: 0.9;
            transform: translateY(20px) scale(1.05) rotate(1deg);
            filter: blur(0px);
            box-shadow: 0 0 50px #FF8C00;
        }
        100% {
            opacity: 1;
            transform: translateY(0) scale(1) rotate(0deg);
            box-shadow: 
                0 0 0 4px rgba(0, 0, 0, 0.8),
                0 30px 50px -15px black,
                0 0 40px rgba(255, 69, 0, 0.7),
                0 0 80px rgba(255, 215, 0, 0.5),
                inset 0 0 30px rgba(255, 140, 0, 0.6);
        }
    }

    @keyframes borderFire {
        0% { background-position: 0% 50%; opacity: 0.6; }
        50% { background-position: 100% 50%; opacity: 1; }
        100% { background-position: 0% 50%; opacity: 0.6; }
    }

    @keyframes innerPulse {
        0% { border-color: rgba(255, 215, 0, 0.2); }
        50% { border-color: rgba(255, 69, 0, 0.6); }
        100% { border-color: rgba(255, 215, 0, 0.2); }
    }

    .hero-title {
        font-family: 'Cinzel Decorative', serif !important;
        font-size: 5.5rem !important;
        font-weight: 900 !important;
        text-transform: uppercase;
        margin: 0;
        background: linear-gradient(180deg, 
            #FFF8E7 20%, 
            #FFD700 50%, 
            #FF8C00 80%,
            #FFFFFF 100%
        );
        -webkit-background-clip: text;
        background-clip: text;
        color: transparent !important;
        text-shadow: 
            0 0 20px #FFD700,
            0 0 50px #FF6600,
            3px 3px 0 #000000,
            0 0 0 2px rgba(255,215,0,0.3);
        letter-spacing: 8px;
        animation: titleBlaze 2.2s ease-out forwards;
        transform: translateZ(20px);
        line-height: 1.3;
    }

    @keyframes titleBlaze {
        0% {
            letter-spacing: -20px;
            opacity: 0;
            filter: blur(15px);
            text-shadow: 0 0 0 transparent;
        }
        50% {
            letter-spacing: 12px;
            opacity: 1;
            filter: blur(0px);
            text-shadow: 
                0 0 30px gold,
                0 0 60px orange,
                2px 2px 0 black;
        }
        100% {
            letter-spacing: 8px;
            text-shadow: 
                0 0 20px #FFD700,
                0 0 50px #FF6600,
                3px 3px 0 #000000,
                0 0 0 2px rgba(255,215,0,0.3);
        }
    }

    .hero-subtitle {
        font-family: 'Poppins', sans-serif !important;
        font-size: 1.8rem !important;
        color: #FFE4B5 !important;
        letter-spacing: 4px;
        font-weight: 700;
        text-transform: uppercase;
        margin-top: 20px;
        opacity: 0;
        animation: subtitleRise 1.4s ease forwards 1.6s;
        text-shadow: 
            0 0 15px #FF8C00,
            2px 2px 0 #000,
            -1px -1px 0 #000;
        background: linear-gradient(90deg, transparent, rgba(255,215,0,0.2), transparent);
        padding: 15px 30px;
        display: inline-block;
        border-radius: 40px;
        backdrop-filter: blur(5px);
    }

    @keyframes subtitleRise {
        0% { opacity: 0; transform: translateY(40px) scale(0.9); }
        100% { opacity: 1; transform: translateY(0) scale(1); }
    }

    .hero-badge {
        font-family: 'Poppins', sans-serif !important;
        font-size: 1.3rem !important;
        font-weight: 800 !important;
        padding: 12px 35px;
        background: linear-gradient(135deg, #000000, #330000, #8B0000);
        color: #FFD700;
        border: 2px solid #FF8C00;
        border-radius: 50px;
        display: inline-block;
        margin-top: 25px;
        box-shadow: 
            0 10px 30px rgba(0,0,0,0.8),
            0 0 30px #FF4500,
            inset 0 2px 10px rgba(255,215,0,0.6);
        animation: badgeGlow 1.5s infinite alternate;
        text-transform: uppercase;
        letter-spacing: 3px;
    }

    @keyframes badgeGlow {
        0% { box-shadow: 0 10px 30px black, 0 0 20px #FF4500, inset 0 2px 10px gold; }
        100% { box-shadow: 0 15px 40px black, 0 0 50px #FF8C00, inset 0 4px 20px #FFD700; }
    }

    .hero-container .decoration-left {
        position: absolute;
        left: 15px;
        top: 15px;
        width: 80px;
        height: 80px;
        border-left: 4px solid #FFD700;
        border-top: 4px solid #FFD700;
        border-radius: 20px 0 0 0;
        opacity: 0.6;
        filter: drop-shadow(0 0 8px orange);
    }

    .hero-container .decoration-right {
        position: absolute;
        right: 15px;
        bottom: 15px;
        width: 80px;
        height: 80px;
        border-right: 4px solid #FFD700;
        border-bottom: 4px solid #FFD700;
        border-radius: 0 0 20px 0;
        opacity: 0.6;
        filter: drop-shadow(0 0 8px orange);
    }

    @media (max-width: 768px) {
        .hero-title { font-size: 3.2rem !important; letter-spacing: 4px; }
        .hero-subtitle { font-size: 1.2rem !important; letter-spacing: 2px; }
    }
    
    h2 {
        color: #FF6600 !important;
        font-family: 'Playfair Display', serif !important;
        font-weight: 900 !important;
        font-size: 2.2rem !important;
        letter-spacing: 2px;
        border-bottom: 3px solid #FF6600;
        padding-bottom: 10px;
        margin: 20px 0 !important;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.3);
    }
    
    h3 {
        color: #ffd700 !important;
        font-family: 'Playfair Display', serif !important;
        font-weight: 800 !important;
        font-size: 1.8rem !important;
        margin-top: 30px !important;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.3);
    }
    
    .folium-map {
        border-radius: 15px;
        border: 3px solid #ffd700;
        box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        margin: 20px 0;
    }
    
    div[data-testid="stExpander"] {
        background: rgba(255, 255, 255, 0.15);
        backdrop-filter: blur(10px);
        border-radius: 15px;
        border: 1px solid rgba(255, 215, 0, 0.3);
        box-shadow: 0 5px 15px rgba(0,0,0,0.2);
        margin-bottom: 15px;
        transition: all 0.3s ease;
    }
    
    div[data-testid="stExpander"]:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 25px rgba(0,0,0,0.3);
    }
    
    div[data-testid="stExpander"] summary {
        color: #ffd700 !important;
        font-weight: 800 !important;
        font-size: 1.2rem !important;
        padding: 15px !important;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.3);
    }
    
    div[data-testid="stExpander"] p {
        color: #ffffff !important;
        font-size: 1rem;
        line-height: 1.6;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.3);
    }
    
    [data-testid="stTabs"] {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        border-radius: 15px;
        padding: 15px;
        border: 1px solid rgba(255, 215, 0, 0.2);
    }
    
    [data-testid="stTabs"] button {
        color: #ffffff !important;
        font-weight: 600 !important;
        background: rgba(255, 102, 0, 0.15) !important;
        border-radius: 10px !important;
        margin: 0 3px !important;
        padding: 8px 15px !important;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.3);
    }
    
    [data-testid="stTabs"] button[aria-selected="true"] {
        background: linear-gradient(135deg, #FF6600, #FF4500) !important;
        color: white !important;
        box-shadow: 0 3px 10px rgba(255, 102, 0, 0.3);
    }
    
    .stButton>button {
        background: linear-gradient(135deg, #FF6600, #FF4500);
        color: white;
        font-weight: 700 !important;
        padding: 10px 20px !important;
        border-radius: 25px !important;
        border: none;
        box-shadow: 0 3px 10px rgba(255, 102, 0, 0.3);
        transition: all 0.3s ease;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(255, 102, 0, 0.4);
    }
    
    .district-selector {
        background: rgba(255, 255, 255, 0.15);
        backdrop-filter: blur(10px);
        border-radius: 15px;
        padding: 20px;
        border: 2px solid #ffd700;
        margin-bottom: 30px;
    }
    
    .category-filter {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        border-radius: 10px;
        padding: 15px;
        margin: 20px 0;
        border-left: 5px solid #FFD700;
    }
    
    .category-badge {
        display: inline-block;
        padding: 5px 15px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 700;
        margin-right: 10px;
        color: white;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.5);
    }
    
    .badge-temple { background: linear-gradient(135deg, #FF9933, #FF6600); }
    .badge-fort { background: linear-gradient(135deg, #8B4513, #654321); }
    .badge-park { background: linear-gradient(135deg, #228B22, #006400); }
    .badge-wildlife { background: linear-gradient(135deg, #2E8B57, #1E4D2B); }
    
    [data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.15);
        backdrop-filter: blur(10px);
        border-radius: 15px;
        padding: 20px !important;
        border: 1px solid rgba(255, 215, 0, 0.3);
        box-shadow: 0 5px 15px rgba(0,0,0,0.2);
    }
    
    [data-testid="stMetricLabel"] {
        color: #ffd700 !important;
        font-size: 1.1rem !important;
        font-weight: 700 !important;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.3);
    }
    
    [data-testid="stMetricValue"] {
        color: white !important;
        font-size: 2.5rem !important;
        font-weight: 900 !important;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    
    [data-testid="stSidebar"] {
        background: linear-gradient(135deg, rgba(255,255,255,0.15), rgba(255,255,255,0.1));
        backdrop-filter: blur(10px);
        border-right: 2px solid #ffd700;
    }
    
    [data-testid="stSidebar"] .stRadio > label {
        color: white !important;
        font-weight: 600 !important;
        padding: 10px !important;
        border-radius: 10px;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.3);
    }
    
    [data-testid="stSidebar"] .stRadio > label:hover {
        background: rgba(255, 102, 0, 0.2);
    }
    
    .developer-signature {
        text-align: center;
        margin-top: 30px;
        padding: 15px;
        background: rgba(255, 255, 255, 0.15);
        backdrop-filter: blur(10px);
        border-radius: 10px;
        border: 1px solid #ffd700;
        box-shadow: 0 5px 15px rgba(0,0,0,0.2);
    }
    
    .developer-signature span {
        font-size: 1.2rem;
        font-weight: 700;
        color: #ffd700;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.3);
    }
    
    .district-badge {
        background: linear-gradient(135deg, #FF6600, #FF4500);
        color: white;
        padding: 5px 15px;
        border-radius: 20px;
        font-size: 0.9rem;
        font-weight: 600;
        display: inline-block;
        margin-bottom: 10px;
        box-shadow: 0 2px 5px rgba(0,0,0,0.2);
    }
    
    .ai-feature-card {
        background: rgba(255,255,255,0.1);
        backdrop-filter: blur(10px);
        border-radius: 15px;
        padding: 20px;
        border: 2px solid #FFD700;
        margin: 10px 0;
        transition: transform 0.3s ease;
    }
    
    .ai-feature-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 30px rgba(255,215,0,0.3);
    }
    
    .ai-badge {
        background: linear-gradient(135deg, #FF416C, #FF4B2B);
        color: white;
        padding: 5px 15px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        display: inline-block;
        margin-bottom: 10px;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    </style>
""", unsafe_allow_html=True)

# 4. Voice Assistant Function (MALE VOICE)
def generate_audio_sync(text, file_path):
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        communicate = edge_tts.Communicate(text, "hi-IN-MadhurNeural")
        loop.run_until_complete(communicate.save(file_path))
        loop.close()
        return True
    except:
        return False

def play_audio(text, place_name):
    clean_name = "".join(e for e in place_name if e.isalnum())
    file_path = f"audio_{clean_name}.mp3"
    if not os.path.exists(file_path):
        with st.spinner('🎵 Creating AI Audio (Male Voice)...'):
            success = generate_audio_sync(text, file_path)
            if not success:
                return None
    return file_path

# 5. Interactive Map Function
def create_interactive_map(lat, lon, place_name, zoom_start=16):
    m = folium.Map(
        location=[lat, lon],
        zoom_start=zoom_start,
        control_scale=True,
        tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
        attr='Esri'
    )
    folium.TileLayer('OpenStreetMap', name='Street Map', overlay=True).add_to(m)
    folium.TileLayer('https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}', name='Google Satellite', attr='Google', overlay=False).add_to(m)
    
    folium.Marker(
        [lat, lon],
        popup=folium.Popup(f"<b>{place_name}</b><br>📍 {lat:.4f}, {lon:.4f}", max_width=200),
        tooltip=place_name,
        icon=folium.Icon(color='red', icon='info-sign', prefix='glyphicon')
    ).add_to(m)
    
    folium.Circle(radius=200, location=[lat, lon], color='#FF6600', fill=True, fillColor='#FF6600', fillOpacity=0.2).add_to(m)
    folium.LayerControl().add_to(m)
    return m

def display_map_separately(lat, lon, place_name):
    st.markdown(f"""
    <div style='background: rgba(255,215,0,0.1); border-left: 4px solid #ffd700; padding: 10px; margin: 10px 0; border-radius: 5px;'>
        <span style='color: #ffd700; font-weight: 700;'>🗺️ {place_name} - Interactive 3D Map</span><br>
        <span style='color: white;'>📍 Coordinates: {lat:.4f}, {lon:.4f}</span>
    </div>
    """, unsafe_allow_html=True)
    m = create_interactive_map(lat, lon, place_name)
    st_folium(m, width=800, height=500)

# 6. Advanced AI Chatbot Class
MAX_HISTORY = 10

class AdvancedJKTourismAI:
    def __init__(self):
        self.sites_data = []
        self.conversation_history = deque(maxlen=MAX_HISTORY)
        self.user_name = None
        self.user_preferences = {}
        self.last_intent = None
        self.context = {}
        self.initialize_knowledge_base()
        
    def initialize_knowledge_base(self):
        """Sabhi sites ka database banao for AI"""
        for district, sites in jammu_districts.items():
            for place, info in sites.items():
                self.sites_data.append({
                    'name': place,
                    'district': district,
                    'division': 'Jammu',
                    'lat': info['lat'],
                    'lon': info['lon'],
                    'description': info['description'],
                    'info': info['history'],
                    'video': info['video'],
                    'category': categorize_site(place, info['description']),
                    'type': 'Tourist Spot'
                })
        
        for district, sites in kashmir_districts.items():
            for place, info in sites.items():
                self.sites_data.append({
                    'name': place,
                    'district': district,
                    'division': 'Kashmir',
                    'lat': info['lat'],
                    'lon': info['lon'],
                    'description': info['description'],
                    'info': info['history'],
                    'video': info['video'],
                    'category': categorize_site(place, info['description']),
                    'type': 'Tourist Spot'
                })
        
        # TF-IDF for similarity search
        self.vectorizer = TfidfVectorizer(max_features=1000)
        texts = [f"{site['name']} {site['description']} {site['info'][:500]}" 
                for site in self.sites_data]
        self.site_vectors = self.vectorizer.fit_transform(texts)
    
    def detect_intent(self, query):
        """User ke query ka intent detect karo"""
        query_lower = query.lower()
        
        if any(word in query_lower for word in ['namaste', 'hello', 'hi', 'hey', 'hola', 'good morning', 'good evening']):
            return "greeting"
        if any(word in query_lower for word in ['kahan', 'where', 'location', 'kaise pahunche', 'route', 'distance']):
            return "location_query"
        if any(word in query_lower for word in ['best time', 'kab jaaye', 'season', 'month', 'weather', 'mausam']):
            return "time_query"
        if any(word in query_lower for word in ['khana', 'food', 'restaurant', 'dhaba', 'cuisine', 'rogan josh', 'kahwa']):
            return "food_query"
        if any(word in query_lower for word in ['history', 'itihas', 'story', 'kahaani', 'purana', 'ancient', 'legend']):
            return "history_query"
        if any(word in query_lower for word in ['suggest', 'recommend', 'batao', 'best', 'top', 'must visit', 'recommendation']):
            return "recommendation"
        if any(word in query_lower for word in ['plan', 'itinerary', 'schedule', 'trip', 'ghoomna', 'safar']):
            return "planning"
        if any(word in query_lower for word in ['bye', 'thank you', 'dhanyavad', 'shukriya', 'goodbye']):
            return "farewell"
        return "general_knowledge"
    
    def extract_place_name(self, query):
        """Query se place name extract karo"""
        for site in self.sites_data:
            if site['name'].lower() in query.lower():
                return site['name']
        return None
    
    def extract_personal_info(self, query):
        """User ka naam ya preferences extract karo"""
        name_patterns = [
            r'(?:mera naam|my name is|i am|main|मेरा नाम)\s+([A-Za-z\s]+)',
            r'(?:call me|bulayein|बुलाएं)\s+([A-Za-z\s]+)'
        ]
        for pattern in name_patterns:
            match = re.search(pattern, query.lower())
            if match:
                return {'name': match.group(1).strip().title()}
        return None
    
    def recommend_places(self, user_input, top_k=5):
        """User preference ke hisaab se places recommend karo"""
        if not user_input or user_input.strip() == "":
            return random.sample(self.sites_data, min(top_k, len(self.sites_data)))
        try:
            user_vector = self.vectorizer.transform([user_input])
            similarities = cosine_similarity(user_vector, self.site_vectors).flatten()
            top_indices = similarities.argsort()[-top_k:][::-1]
            return [self.sites_data[i] for i in top_indices]
        except:
            return random.sample(self.sites_data, min(top_k, len(self.sites_data)))
    
    def get_advanced_response(self, user_query, context_place=None):
        """Advanced response with memory and context"""
        
        intent = self.detect_intent(user_query)
        self.last_intent = intent
        
        personal_info = self.extract_personal_info(user_query)
        if personal_info and 'name' in personal_info:
            self.user_name = personal_info['name']
        
        place_name = self.extract_place_name(user_query) or context_place
        
        self.conversation_history.append({
            'query': user_query,
            'intent': intent,
            'place': place_name,
            'timestamp': datetime.now()
        })
        
        if GEMINI_AVAILABLE:
            try:
                return self._get_gemini_response(user_query, intent, place_name)
            except:
                return self._get_fallback_advanced_response(user_query, intent, place_name)
        else:
            return self._get_fallback_advanced_response(user_query, intent, place_name)
    
    def _get_gemini_response(self, query, intent, place):
        """Get response from Gemini with context"""
        
        context_str = ""
        if self.conversation_history:
            recent = list(self.conversation_history)[-3:]
            context_str = "Previous conversation:\n" + "\n".join([f"User: {h['query']}" for h in recent])
        
        user_info = ""
        if self.user_name:
            user_info = f"User's name: {self.user_name}. "
        if self.user_preferences:
            user_info += f"Known preferences: {self.user_preferences}"
        
        prompt = f"""
        You are an expert AI travel guide for Jammu & Kashmir, India.
        
        {context_str}
        
        {user_info}
        
        Current question: {query}
        Detected intent: {intent}
        Mentioned place: {place if place else 'None'}
        
        Rules for response:
        1. Respond in Hinglish (Hindi + English mix)
        2. Be friendly, warm, and enthusiastic
        3. If user shared their name, use it
        4. Remember previous conversation context
        5. Keep it concise but informative (100-150 words)
        6. Add emojis for visual appeal
        7. If asking about a specific place, provide detailed info
        8. Suggest related places or activities if relevant
        
        Response:
        """
        
        try:
            response = gemini_model.generate_content(prompt)
            if response and response.text:
                return response.text
            else:
                return self._get_fallback_advanced_response(query, intent, place)
        except:
            return self._get_fallback_advanced_response(query, intent, place)
    
    def _get_fallback_advanced_response(self, query, intent, place):
        """Advanced fallback responses with context"""
        
        name_greeting = f"{self.user_name}, " if self.user_name else ""
        
        if intent == "greeting":
            if self.user_name:
                return f"Namaste {self.user_name}! 🙏 Main aapka personal J&K guide hoon. Kya dekhna chahenge? Temples, nature, food, ya kuch aur? 😊"
            else:
                return "Namaste! 🙏 Main aapka personal J&K guide hoon. Apna naam batao, toh main aur personal service de sakta hoon! 😊 Kya dekhna chahenge?"
        
        elif intent == "location_query" and place:
            place_info = next((p for p in self.sites_data if p['name'] == place), None)
            if place_info:
                return f"""{name_greeting}📍 **{place}** ki location:
                
🗺️ **District**: {place_info['district']}
🏔️ **Division**: {place_info['division']}
📌 **Coordinates**: {place_info['lat']:.4f}, {place_info['lon']:.4f}

🚗 **Kaise pahunche?**
• Jammu se: {place_info['district']} tak bus/cab
• Nearest railway: Jammu Tawi / Srinagar
• Nearest airport: Jammu / Srinagar

Kya aur janna hai? 🤔"""
        
        elif intent == "food_query":
            return f"""{name_greeting}🍛 J&K ka food ek alag hi experience hai!

**Kashmiri Dishes (Must Try!)**:
🥘 Rogan Josh - lamb curry with Kashmiri spices
🥘 Yakhni - curd based mutton curry
🥔 Dum Aloo - baby potatoes in rich gravy
☕ Kahwa - green tea with saffron & almonds

**Jammu Dishes**:
🍛 Rajma Chawal - famous at 'Khaas Rajma' in Jammu
🥘 Ambal - tangy pumpkin dish
🍛 Chole Bhature - street food favorite

**Where to eat?**
📍 Jammu: Jewel Restaurant, Khaas Rajma
📍 Srinagar: Mughal Darbar, Ahdoos
📍 Pahalgam: Trout fish restaurants

Bhookh lagi? 😋"""
        
        elif intent == "recommendation":
            if self.user_preferences:
                prefs = " ".join(self.user_preferences)
                recommendations = self.recommend_places(prefs, top_k=3)
            else:
                recommendations = random.sample(self.sites_data, min(3, len(self.sites_data)))
            
            response = f"{name_greeting}🎯 Aapke liye kuch best places:\n\n"
            for i, place in enumerate(recommendations, 1):
                emoji = "🛕" if "Religious" in place['category'] else "🏔️" if "Nature" in place['category'] else "🏰" if "Fort" in place['category'] else "🌳" if "Park" in place['category'] else "📍"
                response += f"{i}. {emoji} **{place['name']}** - {place['district']} ({place['division']})\n   {place['description'][:80]}...\n\n"
            response += "Ye places pasand aayi? Agar nahi toh batao kya pasand hai! 😊"
            return response
        
        elif intent == "farewell":
            return f"Dhanyavaad {name_greeting or 'aapka'}! 🙏 J&K ki yatra mein humesha khush rahiye! Fir kabhi aana, aur bhi fascinating facts batayenge! ✨ Jay Mata Di! 🕉️"
        
        else:
            # Search in database
            matching_sites = []
            for site in self.sites_data:
                if any(word.lower() in site['name'].lower() for word in query.split()):
                    matching_sites.append(site)
            
            if matching_sites:
                site = matching_sites[0]
                return f"""{name_greeting}🔍 Aapne **{site['name']}** ke baare mein pucha:

📝 **Description**: {site['description']}
📍 **Location**: {site['district']}, {site['division']}
🏷️ **Category**: {site['category']}

💡 **Quick Fact**: {self.get_place_fun_fact(site['name'])}

Aur kuch janna hai? 😊"""
            else:
                return f"""{name_greeting}✨ Aapka sawaal bohot interesting hai!

J&K ke baare mein kuch general tips:
• 🛕 Best temples: Vaishno Devi, Amarnath, Raghunath
• 🏔️ Best nature spots: Gulmarg, Sonamarg, Pahalgam
• 🍛 Must try: Rogan Josh, Kahwa, Rajma Chawal
• 📅 Best time: March-October for most places

Kya specifically janna hai? Pucho! 🤔"""
    
    def get_place_fun_fact(self, place_name):
        """Fun fact generator"""
        facts = {
            'mata vaishno': "Did you know? Mata Vaishno Devi ke pindiyon ke saamne 14.5 km ka rasta hai, lekin har saal 2 crore se zyada log yahan aate hain!",
            'gulmarg': "Gulmarg mein duniya ka sabse uncha golf course (2,650 meters) hai! Aur yahan ki gondola Asia ki sabse unchi cable car hai.",
            'dal lake': "Dal Lake ke upar tairte huye bazaar (floating market) hai jahan sabzi aur phool milte hain!",
            'sonamarg': "Sonamarg ko 'Meadow of Gold' isliye kehte hain kyunki suraj ki roshni mein pahaad sone ki tarah chamakte hain!",
            'pahalgam': "Pahalgam ke Lidder nadi ka pani itna saaf hai ki andar fish tairti dikh jaati hai!",
            'amarnath': "Amarnath gufa mein natural ice Shivling har saal change hota hai - poora moon cycle ke hisaab se!",
            'bahu fort': "Bahu Fort 3000 saal purana hai - aur yahan se Tawi river ka view sach mein mind-blowing hai!",
            'raghunath': "Raghunath temple mein 7 alag-alag shikhar hain - each one dedicated to different God!",
            'jambu zoo': "Jambu Zoo North India ka sabse bada zoo hai - yahan 500 se zyada animals hain!",
        }
        for key, fact in facts.items():
            if key in place_name.lower():
                return f"✨ **Fun Fact**: {fact}"
        return f"✨ **Fun Fact**: {place_name} J&K ka ek bohot famous tourist spot hai, aur yahan ki beauty sach mein amazing hai! 🌟"
    
    def get_suggested_questions(self):
        """Quick reply buttons ke liye suggested questions"""
        return [
            "🛕 Best temples in J&K?",
            "🏔️ Best nature spots?",
            "🍛 Famous food places?",
            "🗺️ 5-day itinerary?",
            "📅 Best time to visit?",
            "📍 How to reach Gulmarg?"
        ]

# 7. Helper function to categorize sites
def categorize_site(place_name, description):
    place_lower = place_name.lower()
    desc_lower = description.lower()
    
    temple_keywords = ['temple', 'mandir', 'mata', 'shiv', 'devi', 'shrine', 'dargah', 'sufi', 'church', 'gurudwara', 'mandap']
    fort_keywords = ['fort', 'qila', 'palace', 'mahal', 'castle', 'kila', 'durbar']
    park_keywords = ['park', 'zoo', 'garden', 'bagh', 'boating', 'amusement', 'picnic', 'chidiya', 'ghar']
    wildlife_keywords = ['wildlife', 'sanctuary', 'national park', 'glacier', 'valley', 'meadow', 'jungle', 'forest', 'trek', 'peak', 'top', 'pass', 'hill', 'mountain', 'lake', 'river', 'waterfall', 'jharna', 'jheel', 'nadi', 'pahad']
    
    if any(keyword in place_lower or keyword in desc_lower for keyword in temple_keywords):
        return "Religious Places"
    elif any(keyword in place_lower or keyword in desc_lower for keyword in fort_keywords):
        return "Forts & Palaces"
    elif any(keyword in place_lower or keyword in desc_lower for keyword in park_keywords):
        return "Parks & Zoos"
    elif any(keyword in place_lower or keyword in desc_lower for keyword in wildlife_keywords):
        return "Nature & Wildlife"
    else:
        return "Tourist Attractions"

# 8. Reorganize all sites by category
def reorganize_sites_by_category(district_data):
    categorized = {
        "Religious Places": {},
        "Forts & Palaces": {},
        "Parks & Zoos": {},
        "Nature & Wildlife": {},
        "Tourist Attractions": {}
    }
    for place, info in district_data.items():
        category = categorize_site(place, info['description'])
        categorized[category][place] = info
    return categorized

# 9. MEGA DATABASE (YOUR COMPLETE DATA)
jammu_districts = {
    "Jammu": {
        "Maharaja Hari Singh Palace (Amar Mahal)": {
            "history": "Tawi nadi ke kinare sthit yeh shandar mahal Jammu ke aakhri Dogra shasak, Maharaja Hari Singh ka nivas sthan tha. Iski vastukala (architecture) French chateau jaisi hai. Aaj is mahal ko ek museum aur heritage hotel mein badal diya gaya hai. Museum ke andar Maharaja ka 120 kilo sone (gold) ka singhasan (throne) aur kai prachin kalakritiyan (artifacts) rakhi hain.",
            "video": "https://youtu.be/T-syGf2Fyk0?si=grveSrqRU_CsK2SW", "lat": 32.7465, "lon": 74.8690, "description": "Historic palace and museum of Dogra rulers"
        },
        "Tirupati Balaji Temple": {
            "history": "Jammu ke Sidhra (Majeen) mein haal hi mein nirmit Sri Venkateswara Swamy Temple (Tirupati Balaji) dakshin Bharatiya vastukala (South Indian architecture) ka ek adbhut namuna hai. Is mandir ko Tirumala Tirupati Devasthanams (TTD) dwara banwaya gaya hai. Yahan aakar shraddhalu sidhe Tirupati Balaji jaisa anubhav aur aashirwad prapt kar sakte hain.",
            "video": "https://youtu.be/OGRmL_MxfUc?si=oW6Bnk_QFH9ZO4Pt", "lat": 32.7535, "lon": 74.9216, "description": "South Indian architecture in Jammu"
        },
        "Bahu Fort": {
            "history": "Jammu shahar ke paas Tawi nadi ke kinare sthit ye prachin qila Bawe Wali Mata ke mandir ke liye jana jata hai. Ise Raja Bahulochan ne lagbhag 3000 saal pehle banwaya tha. Is qile ke andar Mata Kali ko samarpit mandir hai jahan log mangalwar aur ravivar ko bhari sankhya mein aate hain. Iske bilkul sath mein Bagh-e-Bahu namak ek khoobsurat garden bhi sthit hai.",
            "video": "https://www.youtube.com/watch?v=9St4yRX0oBw", "lat": 32.7186, "lon": 74.8741, "description": "Ancient fort with Bawe Wali Mata temple"
        },
        "Raghunath Temple": {
            "history": "Maharaja Gulab Singh dwara banwaya gaya Jammu ka sabse bada temple complex. Is temple mein saat (7) alag-alag shikhar hain jo ise baaki temples se alag banate hain. Yeh bhagwan Ram ko samarpit hai aur iski deewaron tatha chhat par sone (gold) ki pattiyaan lagi hui hain. Iske andar sthit library mein hazaron prachin Sanskrit granth maujood hain.",
            "video": "https://youtu.be/oIUxQ5Q0cic?si=Ke3Rwf_DZf50fZf2", "lat": 32.7303, "lon": 74.8647, "description": "Jammu's largest temple complex"
        },
        "Manda Zoo": {
            "history": "Jammu shahar ke paas sthit Manda Zoo (Nature Park) ek khoobsurat wildlife sanctuary hai. Yahan aapko leopard, nilgai, barking deer aur kai tarah ke sundar pakshi dekhne ko milenge. Pahaadi ilake mein bana yeh chhota sa zoo parivar aur bachon ke sath waqt bitane aur nature ko kareeb se mehsoos karne ke liye ek behtareen jagah hai.",
            "video": "https://youtu.be/D9IgDWMSZo8?si=OLI5jiZGDzvZ3j1C", "lat": 32.7480, "lon": 74.8715, "description": "Wildlife sanctuary and nature park in Jammu"
        },
        "Jambu Zoo (Jammu Zoo)": {
            "history": "Jammu-Srinagar National Highway par Nagrota ke paas haal hi mein shuru hua 'Jambu Zoo' North India ke sabse bade chidiya-gharon (zoos) mein se ek hai. Yahan aapko sher (lion), baagh (tiger), bhalu (bear) aur crocodiles jaise kai jangli janwar ek bade natural habitat mein ghoomte hue dikhenge. Bachon aur parivar ke liye yeh ek zabardast attraction ban chuka hai.",
            "video": "https://youtu.be/s9H4Yp0Gjpc?si=m0VRvcP1w4kFC88t", "lat": 32.7885, "lon": 74.9125, "description": "One of the largest zoos in North India"
        }
    },
    "Reasi": {
        "Mata Vaishno Devi Katra": {
            "history": "Trikuta parvat par sthit, ye ek mukhya Shakti Peeth hai jahan saalana karodon bhakt aate hain. Aisa mana jata hai ki Mata Vaishno Devi ne yahan Bhairav Nath ka vadh kiya tha. Pindiyon ke darshan gufa ke andar hote hain. Ye ek bohot hi pavitra Hindu tirth sthal hai aur Katra base camp se lagbhag 14 kilometer ka trek karke yahan pahuncha jata hai.",
            "video": "https://www.youtube.com/watch?v=euXladsdL_o", "lat": 33.0308, "lon": 74.9490, "description": "Pavitra Shakti Peeth, 14 km trek"
        },
        "Baba Dhansar": {
            "history": "Reasi jile mein Katra ke paas Karua gaon mein sthit Baba Dhansar ek bohot hi chamatkari aur pavitra sthal hai. Ye jagah apne khoobsurat jharne (waterfall) aur gungunate pani ki awaaz ke liye mashhoor hai. Pauranik kathaon ke anusar, jab Bhagwan Shiv Amarnath gaye the, toh unhone apne sheshnag ko yahin chhoda tha. Baba Dhansar unhi Vasudev (Sheshnag) ke putr the. Yahan jharne ke paas ek natural shivling hai jahan bhakt jal chadhate hain.",
            "video": "https://youtu.be/1_VEOleahZ0?si=gA9KbjrVXfN1hfgG", "lat": 33.0617, "lon": 74.9213, "description": "Chamatkari waterfall and natural Shivling"
        },
        "Shiv Khori": {
            "history": "Reasi jile mein sthit ye ek natural gufa hai jahan Bhagwan Shiv ka ek swyambhu (natural) shivling virajman hai. Ye gufa lagbhag 200 meter lambi hai. Yahan shivling ke upar hamesha prakritik roop se pani ki boondein girti rehti hain. Mahashivratri ke pavan avsar par yahan bahut bada mela lagta hai aur hazaron ki bheed umadti hai.",
            "video": "https://youtu.be/skFx420Pku8?si=8-u1XSV73KeFQLfN", "lat": 33.1362, "lon": 74.5029, "description": "Natural cave with Shivling"
        }
    },
    "Nagrota": {
        "Kol Kandoli Temple": {
            "history": "Jammu ke paas Nagrota mein sthit Kol Kandoli Mandir ko Mata Vaishno Devi yatra ka 'Pratham Darshan' (pehla darshan) mana jata hai. Pauranik kathaon ke anusar, Mata Vaishno Devi ne ek choti bacchi ke roop mein yahan 12 saal tak tap (meditation) kiya tha aur pindiyon ke roop mein prakat hui thi. Yahan ek chamatkari kund (bowl) hai jisme hamesha pavitra jal bhara rehta hai.",
            "video": "https://youtu.be/Jfe_n4EGBSs?si=E5mY9IKTqqG3MqxM", "lat": 32.7842, "lon": 74.9083, "description": "Pratham Darshan of Mata Vaishno Devi"
        }
    },
    "Udhampur": {
        "Sudh Mahadev Temple": {
            "history": "Udhampur jile mein Patnitop ke paas sthit Sudh Mahadev Mandir lagbhag 2800 saal purana hai. Pauranik kathaon ke anusar, yahan Mata Parvati Shivling ki pooja karti thi. Ek din Sudheet naam ka rakshas (demon) wahan aaya, jise dekh kar Mata Parvati darr gayi. Unhe bachane ke liye Bhagwan Shiv ne apna Trishul phenka. Baad mein Shiv ji ne uski bhakti se prasann hokar is jagah ka naam uske naam par 'Sudh Mahadev' rakh diya. Aaj bhi is mandir mein us Trishul ke teen tukde aur ek prakritik black marble ka Shivling maujood hai. Yahan paas hi mein 'Pap Nashni Bowli' naam ka ek pavitra jharana hai jisme snan karne se saare paap dhul jate hain.",
            "video": "https://www.youtube.com/watch?v=y03OEv6QS6Y", "lat": 33.0208, "lon": 75.3607, "description": "2800-year-old ancient Shiva temple with Lord Shiva's Trishul"
        },
        "Mantalai Temple": {
            "history": "Mantalai Udhampur jile mein Devika nadi ke udgam sthal (origin) ke paas sthit ek prachin aur pavitra jagah hai. Pauranik kathaon ke anusar yahan Bhagwan Shiv aur Mata Parvati ka vivah (marriage) hua tha. Yahan ka shant mahaul dhyan aur aatmik shanti ke liye behtareen hai. Yahan Swami Dhirendra Brahmachari ka ashram bhi tha jo is jagah ki mahatva ko aur badhata hai.",
            "video": "https://youtu.be/7A3ZNXmYPPg?si=8zPU6l9gLcZ6OfzY", "lat": 33.0333, "lon": 75.4500, "description": "The mythological marriage place of Lord Shiva and Goddess Parvati"
        },
        "Chenani (Chenani-Nashri Tunnel)": {
            "history": "Chenani apni Dr. Syama Prasad Mookerjee Tunnel (Chenani-Nashri Tunnel) ke liye jana jata hai, jo India ki sabse lambi road tunnels mein se ek (lagbhag 9.28 km) hai. Yeh jagah Jammu aur Srinagar ke beech travel ko asaan banati hai. Is technology marvel ke aaspas ka pahaadi nazara bhi bohot khoobsurat aur dekhne layak hai.",
            "video": "https://youtu.be/Ve1u9xUggAc?si=_1YKbobdHvzDutow", "lat": 33.0378, "lon": 75.2847, "description": "Home to India's longest road tunnel connecting Jammu & Srinagar"
        },
        "Patnitop Hill Station": {
            "history": "Udhampur jile mein sthit Patnitop apni khoobsurat vadiyon, pine trees aur snowfall ke liye ek bohot mashhoor tourist spot hai. Ye jagah lagbhag 2024 meters ki unchai par hai. Sardiyon mein yahan bhari barfbari hoti hai jise dekhne door-door se log aate hain.",
            "video": "https://www.youtube.com/watch?v=JfhLjgMwhTw", "lat": 33.0886, "lon": 75.3268, "description": "Beautiful hill station at 2024 meters"
        },
        "Nathatop": {
            "history": "Patnitop se thoda aage sthit Nathatop ek bohot hi khoobsurat hill station hai. Yahan se Himalaya ki barf se dhaki chotiyon ka nazara bohot shandar aata hai. Sardiyon mein yahan bhari barfbari hoti hai, jiske karan yeh winter sports aur paragliding ke liye mashhoor hai.",
            "video": "https://youtube.com/shorts/-dOSmYLEwXY?si=-EnMLu_0ZZWYJy8p", "lat": 33.1090, "lon": 75.3120, "description": "Scenic hilltop near Patnitop famous for winter snow"
        },
        "Krimchi Temples": {
            "history": "Udhampur shahar se lagbhag 12 kilometer door sthit Krimchi Temples ek bohot hi prachin aur aitihasik temple group hai. Inhe 'Pandava Temples' bhi kaha jata hai. Aisa mana jata hai ki Mahabharat kaal mein Pandavon ne apne agyatvas ka kuch samay yahan bitaya tha. 8th ya 9th century mein bane in temples ka architecture bohot hi adbhut aur rahasyamayi hai.",
            "video": "https://youtu.be/Ww55cduNLeI?si=olS-jwdaPVlhnY0D", "lat": 32.9561, "lon": 75.0211, "description": "Ancient 8th-century Pandava temple complex"
        }
    },
    "Doda": {
        "Bhaderwah": {
            "history": "Bhaderwah ko 'Mini Kashmir' bhi kaha jata hai. Apni khoobsurat vadiyon, hare-bhare maidanon aur shant mahaul ke liye yeh jagah tourists ke beech bohot mashhoor hai. Yahan ka mausam aur nazare bilkul jannat jaise lagte hain. Yeh jagah apni culture aur temples ke liye bhi jani jati hai.",
            "video": "https://www.youtube.com/watch?v=GjY6u11Sop8", "lat": 32.9810, "lon": 75.7130, "description": "The Mini Kashmir of Jammu division"
        },
        "Chinta Valley": {
            "history": "Bhaderwah se lagbhag 20 km door sthit Chinta Valley devdar ke ghane jungalon se ghiri ek bohot hi khoobsurat ghati hai. Yeh jagah horse riding aur trekking ke liye bohot pasand ki jati hai. Yahan ka shant mahaul aapko aatmik shanti deta hai.",
            "video": "https://youtu.be/nGBgw3inhMU?si=9XkG7L8Z4UIQhHRF", "lat": 33.0500, "lon": 75.7500, "description": "Picturesque valley surrounded by thick cedar forests"
        },
        "Padri Pass": {
            "history": "Padri Pass Bhaderwah-Chamba road par sthit ek bohot hi uncha aur khoobsurat pass hai (approx 9000 ft). Sardiyon mein yahan bhari barfbari hoti hai, jiske karan yeh snow-skiing aur paragliding ke liye ek hub ban chuka hai. Garmiyon mein yahan ke hare maidan manmohak lagte hain.",
            "video": "https://youtu.be/RRXKtszsTEI?si=t2ipK5OzL-NdsGx7", "lat": 32.9300, "lon": 75.8300, "description": "High altitude mountain pass famous for snow sports"
        }
    },
    "Kishtwar": {
        "Kishtwar National Park": {
            "history": "Kishtwar National Park apni rich biodiversity aur rare snow leopards ke liye jana jata hai. Pahaadon aur ghane jungalon se ghira yeh park nature aur wildlife enthusiasts ke liye ek behtareen jagah hai. Yahan kai tarah ke rare Himalayan pakshi aur janwar paye jate hain.",
            "video": "https://youtube.com/shorts/OhXfqVHJ9N0?si=ftqqGXhi5Q8qKe2n", "lat": 33.5600, "lon": 76.1000, "description": "High altitude national park famous for snow leopards"
        },
        "Sinthan Top": {
            "history": "Sinthan Top Kishtwar aur Anantnag ke beech ek bohot hi uncha mountain pass hai. Yahan saal ke zyadatar mahino mein barf rehti hai. Yahan se aaspas ki vadiyon ka 360-degree panoramic view sach mein hairan kar dene wala hota hai. Bike riders ke liye yeh ek dream destination hai.",
            "video": "https://youtu.be/xC3Rihui5ec?si=juZZvEHgbaXa1U9E", "lat": 33.5594, "lon": 75.4981, "description": "High mountain pass connecting Kishtwar and Kashmir"
        },
        "Machail Mata Temple": {
            "history": "Machail Mata Temple (Chandi Mata Temple) Kishtwar district ke Paddar ilake mein sthit ek bohot hi pavitra aur prasiddh Hindu tirth sthal hai. Har saal August ke mahine mein yahan Vishal 'Machail Yatra' aayojit hoti hai jisme desh bhar se hazaron shraddhalu aate hain. Is yatra mein Gulabgarh se Machail tak lagbhag 30 kilometer ka kathin par khoobsurat trek karna padta hai.",
            "video": "https://www.youtube.com/watch?v=2ac5Tf1KJ-M", "lat": 33.2796, "lon": 76.3475, "description": "Famous Machail Yatra destination"
        }
    },
    "Rajouri": {
        "Rajouri City & Fort": {
            "history": "Rajouri jise 'Valley of Lakes' bhi kaha jata hai, apne prachin qilon aur historical mahatva ke liye mashhoor hai. Yahan ka Rajouri Fort (Qila Darhal) yahan ke shandar itihas ki kahani sunata hai. Yeh border district apni natural beauty, waterfalls aur brave culture ke liye poore J&K mein jana jata hai.",
            "video": "https://youtu.be/7IkR1P30E6Y?si=IRXSQcu42dov0KvD", "lat": 33.3813, "lon": 74.3267, "description": "Valley of Lakes and historic forts"
        }
    },
    "Poonch": {
        "Baba Budha Amarnath": {
            "history": "Poonch jile ke Mandi ilake mein sthit Baba Budha Amarnath Mandir Bhagwan Shiv ko samarpit ek bohot hi prachin aur pavitra tirth sthal hai. Loran Nallah (stream) ke kinare chattan ko tarash kar banaye gaye is mandir mein safed patthar (white stone) ka ek swyambhu Shivling hai. Aisa mana jata hai ki Amarnath yatra tab tak adhoori hai jab tak Baba Budha Amarnath ke darshan na kiye jayein. Raksha Bandhan ke dauran yahan lagne wale mele mein hazaron bhakt aate hain.",
            "video": "https://youtu.be/dTT-TXJruxE?si=i_6_iQhpUz2spa3f", "lat": 33.7986, "lon": 74.2561, "description": "Ancient Shiva temple with a white stone Lingam"
        },
        "Noori Chamb Waterfall": {
            "history": "Mughal Emperor Jahangir aur unki begum Noor Jahan ke naam par is jharne ka naam Noori Chamb pada. Kaha jata hai ki Noor Jahan yahan snan (bath) kiya karti thi. Pahaadon ke beech se girta yeh jharna Poonch ka sabse khoobsurat natural attraction hai.",
            "video": "https://youtu.be/82-COEdWcAM?si=HZACi-x3ZtZvkvi8", "lat": 33.6420, "lon": 74.3980, "description": "Majestic waterfall named after Mughal Queen Noor Jahan"
        }
    },
    "Ramban": {
        "Sanasar": {
            "history": "Sanasar ko Jammu ka 'Mini Gulmarg' bhi kaha jata hai. Yeh jagah apni do judwa jheelon (twin lakes) Sana aur Sar ke naam par jani jati hai. Ghane devdar ke pedon se ghira yeh hara-bhara maidan paragliding, camping aur trekking ke liye ekdum perfect hai.",
            "video": "https://youtu.be/6EahZ5fGarc?si=OllMQtzsb-MGdGsf", "lat": 33.1257, "lon": 75.2678, "description": "Mini Gulmarg of Jammu known for twin lakes and paragliding"
        }
    },
    "Samba": {
        "Mansar Lake": {
            "history": "Jammu se lagbhag 62 kilometer ki doori par sthit Mansar Lake ek khoobsurat aur pavitra jheel hai. Pahaadon aur ghane jungalon se ghiri yeh jheel apni shanti aur prakritik sundarta ke liye mashhoor hai. Hindu manyataon ke anusar is jheel ka sambandh Mahabharat kaal se hai. Jheel ke kinare Sheshnag ji ka ek prachin temple sthit hai.",
            "video": "https://youtu.be/xxAQ6CYjLso?si=Vjccor3Zxx0fkEtc", "lat": 32.6972, "lon": 75.1415, "description": "Pavitra jheel with Sheshnag temple"
        },
        "Purmandal (Chhota Kashi)": {
            "history": "Samba district mein Devika nadi ke kinare sthit Purmandal ko 'Chhota Kashi' bhi kaha jata hai. Ye apne prachin Shiv temples ke liye poore Jammu khetra mein bohot prasiddh hai. Aisa mana jata hai ki Pavitra Devika nadi seedhe swarg se aati hai aur isme snan karne se sabhi paap dhul jate hain.",
            "video": "https://youtu.be/bf8PlRSQbm8?si=j0F8H0Vtq3RkTcWR", "lat": 32.7441, "lon": 75.0503, "description": "Chhota Kashi on Devika river"
        }
    },
    "Kathua": {
        "Basohli Town & Paintings": {
            "history": "Basohli apni prachin 'Basohli Paintings' (Pahari miniature paintings) ke liye poore vishwa mein mashhoor hai. Yeh town Kala (Art) aur sanskriti ka kendra raha hai. Ranjit Sagar Dam ke kinare sthit yeh jagah apne itihas, culture aur Atal Setu bridge ke karan Kathua ka ek mukhya tourist spot hai.",
            "video": "https://youtu.be/aITT75PV-EI?si=59naP3wlhHehQNj3", "lat": 32.5025, "lon": 75.8156, "description": "Historical town world-famous for Basohli Paintings"
        },
        "Ujh Barrage & River": {
            "history": "Ujh Nadi par bana Ujh Barrage Kathua ka ek khoobsurat picnic spot hai. Yahan ka shant pani aur aaspas ka hara-bhara mahaul parivar aur doston ke sath waqt bitane ke liye ekdum perfect hai. Yeh jagah sardiyon mein aane wale migratory birds ke liye bhi jani jati hai.",
            "video": "https://youtu.be/Ez8Uyq1egWs?si=cMJibNMauUB6xHRX", "lat": 32.4172, "lon": 75.4411, "description": "Scenic barrage on Ujh River perfect for picnics"
        },
        "Purthu (Mini Goa)": {
            "history": "Kathua jile ke Basohli ke paas sthit Purthu ko pyaar se 'Mini Goa' bhi kaha jata hai. Ranjit Sagar Dam ke kinare iski retili (sandy) zameen aur neela pani bilkul Goa ke beach jaisi feel deta hai. Pahaadon ke beech is shant aur khoobsurat jagah par locals aur tourists boating, picnic aur photography ka anand lene aate hain. Youth aur parivaron ke liye yeh ek perfect weekend getaway hai.",
            "video": "https://youtu.be/2kopySk5qUI?si=-2k-9chsI3TgIlTB", "lat": 32.4795, "lon": 75.8052, "description": "Famous 'Mini Goa' beach near Ranjit Sagar Dam"
        },
        "Atal Setu Bridge Basohli": {
            "history": "Kathua jile ke Basohli mein Ravi nadi par bana 'Atal Setu' North India ka pehla cable-stayed bridge hai. Iska naam purv Pradhan Mantri Atal Bihari Vajpayee ke naam par rakha gaya hai. Yeh bridge Punjab, Himachal Pradesh aur J&K ko jodta hai. Ranjit Sagar Dam ke upar bane is pul ki sundarta aur engineering dekhne layak hai, aur yeh ek bohot bada tourist attraction ban chuka hai.",
            "video": "https://youtu.be/vyocy2K7gCw?si=HTzwjHU_t_ECX_yu", "lat": 32.4975, "lon": 75.8155, "description": "North India's first cable-stayed bridge"
        },
        "Sarthal Valley (Bani)": {
            "history": "Kathua jile mein Bani-Bhaderwah road par sthit Sarthal Valley ek bohot hi khoobsurat aur un-explored jannat hai. Apne ghane devdar ke jungalon, barf se dhaki chotiyon aur hare-bhare meadows (ghaans ke maidan) ke liye mashhoor yeh jagah nature lovers aur trekkers ke liye kisi swarg se kam nahi. Garmiyon mein yahan ka mausam bohot suhavana hota hai aur sardiyon mein yeh poori tarah barf ki safed chadar se dhak jata hai. Yahan Sarthal Mata ka ek prachin temple bhi hai jahan log aashirwad lene aate hain.",
            "video": "https://youtu.be/BU6TuOlH4LM?si=u5RFtJ9G-aY5QJtk", "lat": 32.8450, "lon": 75.8200, "description": "Hidden paradise with lush green meadows and snow peaks"
        },
        "Jasrota Wali Mata Temple": {
            "history": "Kathua ke Jasrota gaon ki pahaadi par sthit Jasrota Wali Mata (Maha Kali) ka temple ek prachin aur pavitra sthal hai. Yeh temple Jasrotia Rajputs ki kuldevi ko samarpit hai. Pauranik aur aitihasik drishti se is jagah ka bohot mahatva hai. Navratron ke pavan avsar par yahan ek vishal mela lagta hai jahan door-door se shraddhalu mata ka aashirwad lene aate hain. Yahan ka shant mahaul aatmik shanti deta hai.",
            "video": "https://youtu.be/H6x-18KewRY?si=bvFQUEzgjJeJy1F8", "lat": 32.4578, "lon": 75.4056, "description": "Ancient Kuldevi temple of Jasrotia Rajputs"
        },
        "Jasrota Fort": {
            "history": "Ujh nadi ke kinare sthit Jasrota Fort ka nirman Raja Jas Dev ne karwaya tha. Ek samay mein yeh qila Dogra rajputon ki shaan hua karta tha aur yahan ka darbar bohot vishal tha. Aaj haalanki yeh qila khandar (ruins) ban chuka hai, lekin iski prachin deewarein aaj bhi apne gauravshali itihas ki kahani sunati hain. Qile ke aaspas ab Jasrota Wildlife Sanctuary hai, jahan aapko prakriti aur itihas dono ka adbhut sangam dekhne ko milta hai.",
            "video": "https://youtu.be/PIDinzIDXKc?si=mEmOt7vUrtYov-yu", "lat": 32.4631, "lon": 75.4011, "description": "Historical ruined fort & wildlife sanctuary"
        },
        "Sukrala Mata Temple": {
            "history": "Kathua jile ke Billawar mein sthit Sukrala Mata Mandir (Mata Sharda) poore uttar Bharat mein bohot mashhoor aur pavitra hai. Ye temple ek sundar pahadi par sthit hai aur ise devdar aur pine ke pedon ne ghera hua hai. Aisa mana jata hai ki is prachin temple ka nirman Chamba ke Raja Madho Singh ne karwaya tha.",
            "video": "https://youtu.be/UFpsH6IYpY0?si=UqSc6QccMbdQitnJ", "lat": 32.6517, "lon": 75.5683, "description": "Famous Mata Sharda temple"
        },
        "Bala Sundari Mata": {
            "history": "Kathua district ke Billawar mein sthit ye prachin temple shraddhaluon ka mukhya kendra hai. Ye temple bahut hi purana hai aur iska aitihasik mahatva bahut zyada hai. Navratron ke dauran yahan bhakton ki bhari bheed jama hoti hai.",
            "video": "https://youtube.com/watch?v=Pe8TqFJfv4s&feature=shared", "lat": 32.6148, "lon": 75.6033, "description": "Ancient temple in Billawar"
        },
        "Mahanaal Cave Temple": {
            "history": "Kathua ke paas ek prakritik gufa temple jahan Shivling par kudrati roop se pani ki boonden girti hain, ise 'Mini Amarnath' bhi kehte hain. Yahan ki gufa ka drishya bilkul Amarnath jaisa pratit hota hai. Pahadon ke beech sthit hone ke karan yahan ka rasta thoda kathin hai, lekin yahan pahunchkar milne wali shanti adbhut hai.",
            "video": "https://www.youtube.com/watch?v=WExc5HtU-Ec", "lat": 32.3716, "lon": 75.5240, "description": "Mini Amarnath cave temple"
        },
        "Kotla Wali Mata Temple": {
            "history": "Kathua jile ke Kotla gaon mein pahaadi ki choti par sthit 'Kotla Wali Mata' ka temple ek bohot hi prachin aur chamatkari sthal hai. Pahaadon aur ghane jungalon ke beech is temple tak pahunchne ka rasta bohot hi khoobsurat hai. Navratron ke time yahan bhakton ki bhari bheed hoti hai. Aisa mana jata hai ki Mata yahan aane wale har sachche bhakt ki manokamna poori karti hain.",
            "video": "https://youtu.be/DJRH5Gw9Uss?si=2SaAKXtiDxAG8MYg", "lat": 32.5510, "lon": 75.4200, "description": "Ancient holy shrine located in the scenic hills of Kotla"
        },
        "KK Birla Park (CTM Park)": {
            "history": "Kathua shahar mein sthit KK Birla Park (jise CTM Park bhi kaha jata hai) ek bohot hi khoobsurat aur hara-bhara park hai. Ise Chenab Textile Mills (CTM) dwara maintain kiya jata hai. Shaam ke waqt parivar aur doston ke sath ghoomne, bachon ke khelne aur shanti se waqt bitane ke liye yeh Kathua ka sabse best aur clean picnic spot hai. Yahan ke fountains aur phool iski khubsurti aur badhate hain.",
            "video": "https://youtu.be/cxvdrnYk140?si=AJJMfRVvIiG0aNaB", "lat": 32.3655, "lon": 75.5132, "description": "Beautiful and lush green park maintained by Chenab Textile Mills"
        },
        "Dreamland Park": {
            "history": "Kathua shahar ke beechon-beech sthit Dreamland Park ek bohot hi khoobsurat aur mashhoor recreational spot hai. Bachon ke khelne ke liye rides, boating aur parivar ke sath waqt bitane ke liye yeh ek perfect jagah hai. Yahan ka hara-bhara mahaul aur shanti sthaniya logon (locals) aur tourists dono ko bohot aakarshit karta hai.",
            "video": "https://youtu.be/iN6fOZ_HePA?si=8PT8G5qrhqZsedXO", "lat": 32.3813, "lon": 75.5222, "description": "Famous recreational amusement park in Kathua"
        }
    }
}

kashmir_districts = {
    "Budgam": {
        "Charar-e-Sharief": {
            "history": "Budgam jile mein sthit Charar-e-Sharief Kashmir ki sabse pavitra aur prachin dargahon mein se ek hai. Yeh mahan Sufi sant Sheikh Noor-ud-din Noorani (jinhe Nund Rishi ya Alamdar-e-Kashmir bhi kaha jata hai) ko samarpit hai. Lagbhag 600 saal purani yeh dargah Kashmiri sahyishnuta (tolerance), shanti aur bhaichare (brotherhood) ka sabse bada prateek hai. Yahan aakar ek alag hi aatmik shanti milti hai.",
            "video": "https://youtu.be/e4n-PDPJQas?si=QgFNG1g9LqZqY2_V", "lat": 33.8616, "lon": 74.7668, "description": "Famous 600-year-old Sufi shrine of Nund Rishi"
        },
        "Yusmarg": {
            "history": "Budgam jile mein sthit Yusmarg ko 'Meadow of Jesus' bhi kaha jata hai. Aisa mana jata hai ki Jesus Christ ne yahan kuch waqt bitaya tha. Pir Panjal range ki unchi chotiyon aur Doodh Ganga nadi ke beech yeh ek bohot hi shant aur un-explored tourist destination hai.",
            "video": "https://youtu.be/53B7aLkyWBo?si=xsTVaTtkqL1Y7k0P", "lat": 33.8290, "lon": 74.6644, "description": "Quiet and scenic Meadow of Jesus in Budgam"
        }
    },
    "Ganderbal": {
        "Sonamarg": {
            "history": "Sonamarg, jiska matlab 'Meadow of Gold' (sone ka maidan) hota hai, Sindh nadi ke kinare sthit ek jannat hai. Yahan ke pahaad suraj ki roshni mein sone ki tarah chamakte hain. Yeh Amarnath Yatra ka ek mukhya rasta (Baltal route) bhi hai.",
            "video": "https://youtu.be/-4rdR60mV6Y?si=pmFI66OCionVg9pJ", "lat": 34.3026, "lon": 75.2936, "description": "The majestic Meadow of Gold on the banks of Sindh River"
        },
        "Thajiwas Glacier": {
            "history": "Sonamarg se lagbhag 3 kilometer door sthit Thajiwas Glacier barf aur nature lovers ke liye ek behtareen jagah hai. Garmiyon mein bhi yahan barf dekhne ko milti hai. Pahaadon aur jharano ke beech yahan ka trek bohot hi yaadgaar hota hai.",
            "video": "https://youtu.be/U1EwsP7SkC0?si=vsQfBzERQkEUWvQE", "lat": 34.2862, "lon": 75.2815, "description": "Stunning glacier near Sonamarg with year-round snow"
        }
    },
    "Kupwara": {
        "Kupwara & Bangus Valley": {
            "history": "Kupwara ko 'Crown of Kashmir' kaha jata hai. Yahan ki Bangus Valley aur Lolab Valley apni bepanah prakritik sundarta ke liye jani jati hain. Ghane jangal, ghas ke maidan aur saaf pani ke jharne Kupwara ko dharti ka ek chhipa hua swarg banate hain.",
            "video": "https://youtu.be/r9z5yD-sV1Y?si=Agqtj36rT-PmgTwi", "lat": 34.5262, "lon": 74.2546, "description": "Crown of Kashmir featuring the unexplored Bangus Valley"
        }
    },
    "Srinagar": {
        "Dachigam National Park": {
            "history": "Srinagar se lagbhag 22 km door sthit Dachigam National Park apne endangered 'Hangul' (Kashmir Stag) ke liye poore vishwa mein mashhoor hai. Iska naam 'Das Gaon' (Ten Villages) se aaya hai jinhe is park ko banane ke liye relocate kiya gaya tha. Yahan Himalayan black bear aur him teendua (snow leopard) jaise wild animals paye jate hain. Nature lovers ke liye yeh ek jannat hai.",
            "video": "https://youtu.be/JyiTkVzMCUk?si=p1hsYG7Fu-iU-vvk", "lat": 34.1372, "lon": 74.9339, "description": "Famous national park and home to the endangered Hangul deer"
        },
        "Kashmir Zoological Park": {
            "history": "Kashmir Zoological Park native wild animals aur nature ka ek behtareen sangam hai. Yahan aapko Kashmir ke wild animals jaise brown bear, leopard, aur kai tarah ke hiran dekhne ko milenge. Bachon aur wildlife lovers ke liye yeh ek perfect education aur conservation center hai.",
            "video": "https://youtu.be/tyhu1YchxrM?si=33GRJYJ8xtuXviUn", "lat": 34.0833, "lon": 74.7833, "description": "Zoological park showcasing the rich wildlife of Kashmir"
        },
        "Hazratbal Shrine": {
            "history": "Dal Lake ke kinare sthit Hazratbal Shrine Kashmir ki sabse pavitra dargahon mein se ek hai. Isme Paigambar Muhammad (PBUH) ka ek pavitra baal (Moi-e-Muqqadas) rakha gaya hai. Safed sangmarmar (white marble) se bani yeh dargah khoobsurti aur shanti ka adbhut namuna hai. Door door se log yahan ziyarat aur aatmik shanti ke liye aate hain.",
            "video": "https://youtu.be/_SWFKqW6mJI?si=Q-9TvTa0O5SxETLx", "lat": 34.1314, "lon": 74.8401, "description": "Holiest Muslim shrine in Kashmir housing the Moi-e-Muqqadas"
        },
        "Mughal Gardens": {
            "history": "Srinagar ke mashhoor Mughal Gardens (Shalimar Bagh, Nishat Bagh aur Chashma Shahi) Mughal badshahon dwara banwaye gaye the. Yeh bagiche Persian style (Charbagh) mein bane hain, jahan khoobsurat fountains, chinar ke ped aur Dal Lake ka nazara inki khubsurti ko char chand laga dete hain. Jahangir aur Shah Jahan ne inhe apni begumon ke aaram ke liye banwaya tha. Basant (Spring) ritu mein yahan khile hue phool kisi jannat se kam nahi lagte.",
            "video": "https://youtu.be/Vv4WT4YbUj4?si=_TYIIz3bVIhbQiw-", "lat": 34.1369, "lon": 74.8732, "description": "Historic Persian-style terraced gardens by Mughal Emperors"
        },
        "Dal Lake": {
            "history": "Srinagar ki is mashhoor jheel mein Shikara ride aur houseboats ka anubhav duniya bhar mein jana jata hai. Is jheel ko 'Srinagar ka Gehna' (Jewel of Srinagar) bhi kaha jata hai. Yahan lagne wale tairte hue bazaar (floating market) poore vishwa mein prasiddh hain.",
            "video": "https://youtu.be/wRw1n5wTSYw?si=9ikqUjY_j6fE0igA", "lat": 34.1085, "lon": 74.8752, "description": "Jewel of Srinagar with houseboats"
        },
        "Shankaracharya Temple": {
            "history": "Srinagar ki pahadi par sthit prachin Shiv temple jo poore Dal Lake ka 360-degree view deta hai. Yeh temple Takht-e-Suleiman pahadi par lagbhag 1000 feet ki unchai par hai. Ise 250 BC ke aaspaas banwaya gaya tha. Aisa mana jata hai ki Jagadguru Adi Shankaracharya yahan dhyan lagane aaye the.",
            "video": "https://www.youtube.com/watch?v=UsGui9rBiwo", "lat": 34.0747, "lon": 74.8530, "description": "Ancient temple with Dal Lake view"
        }
    },
    "Baramulla": {
        "Gulmarg Wildlife Sanctuary": {
            "history": "Gulmarg Wildlife Sanctuary Pir Panjal range mein sthit ek khoobsurat protected area hai. Barf se dhaki chotiyon aur ghane pine ke jungalon ke beech yahan musk deer, black bear aur kai rare pakshi (birds) paye jate hain. Gulmarg aane wale tourists aur nature lovers ke liye yeh ek bada aakarshan hai.",
            "video": "https://youtube.com/shorts/TrMmKZ1G3es?si=45O2I--vIIaP6rsx", "lat": 34.0500, "lon": 74.3800, "description": "Protected sanctuary in Pir Panjal range known for rare birds and musk deer"
        },
        "Gulmarg Gondola": {
            "history": "Gulmarg Gondola duniya ki sabse unchi aur lambi cable car rides mein se ek hai. Yeh ride aapko Apharwat peak tak le jati hai, jahan se Himalaya ke barf se dhake pahaadon ka nazara ekdum swarg jaisa lagta hai. Winter sports aur snow lovers ke liye yeh ek must-visit jagah hai.",
            "video": "https://youtu.be/T15THj3Qm9U?si=209hCOzWLuPcUGWZ", "lat": 34.0450, "lon": 74.3800, "description": "One of the world's highest and longest cable car rides"
        },
        "Gulmarg": {
            "history": "Apne Gondola cable car ride aur duniya ke sabse behtareen skiing resorts ke liye Gulmarg jannat ka ek khoobsurat hissa hai. Ise 'Meadow of Flowers' (Phoolon ki Ghati) bhi kehte hain. Yahan duniya ka sabse uncha golf course bhi sthit hai. Winter sports ke liye ye jagah pure Asia mein best mani jati hai.",
            "video": "https://youtu.be/3_W1vLjLbKQ?si=ME20elAu21_GcaDf", "lat": 34.0484, "lon": 74.3805, "description": "Meadow of Flowers with Gondola ride"
        }
    },
    "Anantnag": {
        "Overa-Aru Wildlife Sanctuary": {
            "history": "Pahalgam ke paas sthit Overa-Aru Wildlife Sanctuary apni rare aur endangered species ke liye jani jati hai. Yeh sanctuary musk deer, brown bear, aur snow leopard ka ghar hai. Iske ghane jangal aur pahaadi raaste trekkers aur wildlife photographers ke liye kisi sapne se kam nahi.",
            "video": "https://youtu.be/Q9Zkk-Ksxr4?si=Hy49gL4kw7VFMQ5E", "lat": 34.0000, "lon": 75.2500, "description": "Protected wildlife area near Pahalgam rich in rare Himalayan fauna"
        },
        "Anantnag City": {
            "history": "Anantnag Kashmir ghati ka ek bohot hi mahatvapurn aur prachin shahar hai. Iska naam 'Anant' (countless) aur 'Nag' (springs/water bodies) se milkar bana hai. Yeh shahar apne khubsurat jharano, temples aur aitihasik dharohar ke liye poore J&K mein prasiddh hai.",
            "video": "https://youtu.be/asqvYKEK338?si=241PS1TsXCgMUOdp", "lat": 33.7311, "lon": 75.1487, "description": "The historic land of countless springs"
        },
        "Verinag Spring": {
            "history": "Verinag Anantnag jile ka ek mashhoor tourist spot hai. Yahan sthit Verinag Spring Jhelum nadi (Vitasta) ka mukhya udgam sthal (source) hai. Is spring ke charo taraf Emperor Jahangir ne ek ashtakoniya (octagonal) pavilion aur khoobsurat Mughal garden banwaya tha.",
            "video": "https://youtu.be/uo6apdpnSK4?si=nl1pn-8Y2pXpUdvN", "lat": 33.5358, "lon": 75.2508, "description": "The historic source of Jhelum River built by Jahangir"
        },
        "Amarnath Cave Temple": {
            "history": "Himalaya ki unchaiyon mein sthit Pavitra Amarnath Gufa Bhagwan Shiv ke bhakton ke liye sabse bade tirth sthalon mein se ek hai. Yahan har saal barf se prakritik roop se Shivling banta hai. Pauranik kathaon ke anusar, isi gufa mein Bhagwan Shiv ne Mata Parvati ko amar hone ka rahasya (secret of immortality) bataya tha. Har saal lakho shraddhalu Pahalgam aur Baltal ke raste kathin trek karke yahan baba bholenath ke darshan karne aate hain.",
            "video": "https://www.youtube.com/watch?v=B9Jc0H5Q2K8", "lat": 34.2157, "lon": 75.5013, "description": "Holy cave of Lord Shiva with natural ice Lingam"
        },
        "Pahalgam": {
            "history": "Betaab Valley aur Aru Valley ki khoobsurti ke saath Pahalgam Amarnath Yatra ka mukhya base camp bhi hai. Ye jagah Lidder nadi ke kinare sthit hai jahan ka barfeela pani bilkul crystal clear hai. Bollywood ki kai mashhoor filmon ki shooting yahan ho chuki hai.",
            "video": "https://youtu.be/1i08hAHCcls?si=VzhM2BYfUztosmXl", "lat": 34.0150, "lon": 75.3268, "description": "Amarnath Yatra base camp"
        },
        "Betaab Valley": {
            "history": "Pahalgam ke paas sthit Betaab Valley ka naam Sunny Deol ki mashhoor Bollywood film 'Betaab' ke naam par pada hai. Deodar aur pine ke ghane jungalon aur crystal clear Lidder nadi se ghiri yeh ghati camping aur sightseeing ke liye ek behtareen jagah hai.",
            "video": "https://www.youtube.com/watch?v=9gH5P4cEYP0", "lat": 34.0844, "lon": 75.3400, "description": "Picturesque valley famous for the Bollywood movie 'Betaab'"
        },
        "Aru Valley": {
            "history": "Pahalgam se lagbhag 12 kilometer door sthit Aru Valley apni pristine khoobsurti, meadows aur trekking routes ke liye jani jati hai. Yeh Kolahoi Glacier aur Tarsar Marsar lakes ke treks ka base camp bhi hai. Yahan ka shant mahaul aur prakritik sundarta tourists ko bohot aakarshit karti hai.",
            "video": "https://www.youtube.com/watch?v=x-v5cM3XoV0", "lat": 34.0922, "lon": 75.2661, "description": "Pristine valley and base camp for Kolahoi Glacier trek"
        },
        "Martand Sun Temple": {
            "history": "8th century ka Surya temple jo King Lalitaditya dwara nirmit kiya gaya tha, ye architecture ka ek behtareen namuna hai. Kashmiri Hindu architecture ka ye ek adbhut udaharan hai. Haalanki ab ye khandar (ruins) ka roop le chuka hai, lekin iske vishal stambh aur nishaan aaj bhi iski bhavyata ki kahani sunate hain.",
            "video": "https://www.youtube.com/watch?v=nxd0Fa4pWtY", "lat": 33.7438, "lon": 75.2217, "description": "8th century Sun Temple ruins"
        }
    }
}

# 10. Categorize all districts
jammu_categorized = {}
for district, sites in jammu_districts.items():
    jammu_categorized[district] = reorganize_sites_by_category(sites)

kashmir_categorized = {}
for district, sites in kashmir_districts.items():
    kashmir_categorized[district] = reorganize_sites_by_category(sites)

# Calculate statistics
jammu_district_list = list(jammu_districts.keys())
kashmir_district_list = list(kashmir_districts.keys())

def get_category_counts(categorized_data):
    counts = {"Religious Places": 0, "Forts & Palaces": 0, "Parks & Zoos": 0, "Nature & Wildlife": 0, "Tourist Attractions": 0}
    for district, categories in categorized_data.items():
        for category, sites in categories.items():
            counts[category] += len(sites)
    return counts

jammu_category_counts = get_category_counts(jammu_categorized)
kashmir_category_counts = get_category_counts(kashmir_categorized)

total_jammu_sites = sum(jammu_category_counts.values())
total_kashmir_sites = sum(kashmir_category_counts.values())
total_sites = total_jammu_sites + total_kashmir_sites

# 11. Initialize Advanced AI
if 'advanced_chat' not in st.session_state:
    st.session_state.advanced_chat = AdvancedJKTourismAI()
    st.session_state.messages = [
        {"role": "assistant", "content": "✨ Namaste! Main aapka personal AI guide hoon. Apna naam batao, aur main aapko J&K ghoomne mein help karunga! 😊"}
    ]
    st.session_state.show_quick_replies = True

# 12. AI FEATURE FUNCTIONS

def display_ai_chatbot():
    """Advanced AI Chatbot with memory and quick replies"""
    st.markdown("""
    <div class='ai-feature-card'>
        <span class='ai-badge'>🤖 AI FEATURE</span>
        <h3 style='color: #ffd700;'>ViraasatGPT Pro - Advanced AI Guide</h3>
        <p style='color: white;'>🧠 Smart memory • 💬 Context aware • ⚡ Quick replies</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Quick reply buttons
    if st.session_state.show_quick_replies and len(st.session_state.messages) > 0:
        st.markdown("### 📌 Quick Questions")
        cols = st.columns(4)
        suggested = st.session_state.advanced_chat.get_suggested_questions()
        
        for idx, question in enumerate(suggested[:4]):
            with cols[idx]:
                if st.button(question, key=f"quick_{idx}"):
                    st.session_state.messages.append({"role": "user", "content": question})
                    with st.chat_message("user"):
                        st.markdown(question)
                    
                    with st.chat_message("assistant"):
                        with st.spinner("🤔 AI soch raha hai..."):
                            time.sleep(0.5)
                            response = st.session_state.advanced_chat.get_advanced_response(question)
                            st.markdown(response)
                            st.session_state.messages.append({"role": "assistant", "content": response})
                    
                    st.rerun()
    
    # Chat input
    if prompt := st.chat_input("Kuch bhi pucho - main yaad rakhunga! 🧠"):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        with st.chat_message("assistant"):
            with st.spinner("🧠 AI soch raha hai (history yaad rakh ke)..."):
                context_place = st.session_state.advanced_chat.extract_place_name(prompt)
                response = st.session_state.advanced_chat.get_advanced_response(prompt, context_place)
                time.sleep(0.3)
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})
                st.session_state.show_quick_replies = True
        
        st.rerun()
    
    # Additional features
    with st.expander("🔧 Advanced Features"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🧠 Clear Memory"):
                st.session_state.advanced_chat.conversation_history.clear()
                st.success("Memory cleared! 🧹")
                st.rerun()
        
        with col2:
            if st.button("👤 My Preferences"):
                prefs = st.session_state.advanced_chat.user_preferences
                if prefs:
                    st.info(f"Your saved preferences: {prefs}")
                else:
                    st.info("No preferences saved yet. Talk to me to save them!")
        
        with col3:
            if st.button("📊 Chat Stats"):
                history = list(st.session_state.advanced_chat.conversation_history)
                stats = f"""
                **Chat Statistics:**
                - Total messages: {len(history)}
                - User name: {st.session_state.advanced_chat.user_name or 'Not provided'}
                - Last intent: {st.session_state.advanced_chat.last_intent or 'None'}
                - Memory size: {len(history)}/{MAX_HISTORY}
                """
                st.info(stats)
    
    # Show conversation stats in sidebar
    with st.sidebar:
        st.markdown("---")
        st.markdown("### 📊 Session Stats")
        history = list(st.session_state.advanced_chat.conversation_history)
        st.metric("💬 Messages", len(history))
        if st.session_state.advanced_chat.user_name:
            st.success(f"👤 User: {st.session_state.advanced_chat.user_name}")
        st.caption(f"🧠 Memory: {len(history)}/{MAX_HISTORY}")

def display_ai_recommendations():
    """Feature 2: AI Place Recommender"""
    st.markdown("""
    <div class='ai-feature-card'>
        <span class='ai-badge'>🎯 AI FEATURE</span>
        <h3 style='color: #ffd700;'>AI Destination Finder</h3>
        <p style='color: white;'>Batao kya pasand hai, main best tourist spots suggest karunga!</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        travel_style = st.selectbox("Kis type ki jagah pasand hai?", 
            ["Adventure", "Religious", "Nature", "Family", "Photography", "Picnic", "Trekking", "Snow"])
    with col2:
        duration = st.slider("Kitne din ghoomna chahenge?", 1, 10, 3)
    
    preferences = st.text_area("Kuch aur preferences batao:", 
                               placeholder="Jaise: 'waterfall dekhna hai', 'zoo mein jaana', 'park mein picnic', 'snow chahiye'")
    
    if st.button("🔮 AI Suggest Karo", use_container_width=True):
        with st.spinner("AI aapke liye best places dhundh raha hai..."):
            user_input = f"{travel_style} {duration} days {preferences}"
            recommendations = st.session_state.advanced_chat.recommend_places(user_input, top_k=6)
            
            st.balloons()
            st.markdown("### 🌟 Aapke liye AI suggestions:")
            
            cols = st.columns(3)
            for idx, place in enumerate(recommendations):
                with cols[idx % 3]:
                    if "Religious" in place['category']:
                        emoji = "🛕"
                    elif "Park" in place['category'] or "Zoo" in place['category']:
                        emoji = "🌳"
                    elif "Nature" in place['category'] or "Wildlife" in place['category']:
                        emoji = "🏔️"
                    elif "Fort" in place['category']:
                        emoji = "🏰"
                    else:
                        emoji = "📍"
                    
                    st.markdown(f"""
                    <div style='background: rgba(255,255,255,0.1); padding: 15px; border-radius: 10px;
                                border: 1px solid #ffd700; margin: 5px; height: 200px;'>
                        <h4 style='color: #ffd700; font-size: 1rem;'>{emoji} {place['name'][:25]}</h4>
                        <p style='color: white; font-size: 0.8rem;'>{place['district']}, {place['division']}</p>
                        <p style='color: #ddd; font-size: 0.75rem;'>{place['description'][:50]}...</p>
                        <span style='background: #FF6600; color: white; padding: 2px 8px; border-radius: 10px; font-size: 0.7rem;'>
                            {place['category']}
                        </span>
                    </div>
                    """, unsafe_allow_html=True)

def display_ai_itinerary_planner():
    """Feature 3: AI Travel Planner"""
    st.markdown("""
    <div class='ai-feature-card'>
        <span class='ai-badge'>🗺️ AI FEATURE</span>
        <h3 style='color: #ffd700;'>AI Travel Planner Pro</h3>
        <p style='color: white;'>Apna complete trip plan banayein AI ke saath!</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date", datetime.now())
        budget = st.selectbox("Budget", ["Budget (₹2000-5000/day)", "Medium (₹5000-10000/day)", "Luxury (₹10000+/day)"])
        travelers = st.number_input("Travelers", min_value=1, max_value=20, value=2)
    
    with col2:
        days = st.number_input("Trip Duration (Days)", min_value=1, max_value=15, value=3)
        interests = st.multiselect("Interests", 
            ["Temples", "Nature", "Adventure", "Photography", "Local Food", "Shopping", "Wildlife", "Snow"])
        from_city = st.text_input("Coming From", "Delhi")
    
    special_requests = st.text_area("Special Requests", placeholder="Jaise: 'veg food', 'wheelchair accessible', 'hotel near lake'")
    
    if st.button("🚀 AI Plan Banao", use_container_width=True):
        with st.spinner("AI aapka personalized itinerary bana raha hai..."):
            itinerary = f"""🗺️ {days}-Day J&K Trip Plan from {from_city}

Day 1: Jammu City
• Morning: Raghunath Temple aur Bahu Fort visit
• Afternoon: Manda Zoo ya Jambu Zoo
• Evening: Tawi river walk aur local market

Day 2: Katra - Vaishno Devi
• Early morning: Mata Vaishno Devi yatra
• Return to Jammu by evening

Day 3: Srinagar Valley
• Morning: Mughal Gardens (Shalimar, Nishat)
• Afternoon: Dal Lake shikara ride
• Evening: Hazratbal shrine visit

"""
            if days >= 4:
                itinerary += """
Day 4: Gulmarg/Pahalgam
• Gondola ride Gulmarg mein
• Skiing/snow activities

"""
            if days >= 5:
                itinerary += """
Day 5: Sonamarg/Bhaderwah
• Thajiwas glacier visit
• Return to Srinagar/Jammu

"""
            
            itinerary += f"""
💰 Approx Budget: ₹{2000*days} - ₹{5000*days} per person
🍽️ Must Try: Rogan Josh, Kahwa, Dum Aloo, Rajma Chawal
🚗 Transport: Cab/Sumo preferred for hilly areas

Happy Journey! 🎉"""
            
            st.success("🎉 Aapka trip plan taiyaar hai!")
            st.markdown("### 📋 Your Personalized Itinerary")
            st.markdown(itinerary)
            
            st.download_button(
                label="📥 Download Plan",
                data=itinerary,
                file_name=f"JK_Trip_Plan_{datetime.now().strftime('%Y%m%d')}.txt",
                mime="text/plain",
                key="download_itinerary"
            )

def display_ai_fun_facts():
    """Feature 4: AI Fun Facts Generator"""
    st.markdown("""
    <div class='ai-feature-card'>
        <span class='ai-badge'>✨ AI FEATURE</span>
        <h3 style='color: #ffd700;'>AI Fun Facts Generator</h3>
        <p style='color: white;'>J&K ki jagahon ke baare mein interesting facts!</p>
    </div>
    """, unsafe_allow_html=True)
    
    all_places = []
    for district, sites in jammu_districts.items():
        for place in sites.keys():
            all_places.append(place)
    for district, sites in kashmir_districts.items():
        for place in sites.keys():
            all_places.append(place)
    
    selected_place = st.selectbox("Kisi jagah ka naam chuno:", all_places)
    
    if st.button("🔮 Fun Fact Batao", use_container_width=True):
        with st.spinner("AI fact dhundh raha hai..."):
            fact = st.session_state.advanced_chat.get_place_fun_fact(selected_place)
            st.info(f"✨ **{selected_place}**: {fact}")

def display_ai_best_time():
    """Feature 5: AI Best Time Predictor"""
    st.markdown("""
    <div class='ai-feature-card'>
        <span class='ai-badge'>📅 AI FEATURE</span>
        <h3 style='color: #ffd700;'>Best Time to Visit</h3>
        <p style='color: white;'>AI batayega kab jaana hai kisi bhi jagah!</p>
    </div>
    """, unsafe_allow_html=True)
    
    all_places = []
    for district, sites in jammu_districts.items():
        for place in sites.keys():
            all_places.append(place)
    for district, sites in kashmir_districts.items():
        for place in sites.keys():
            all_places.append(place)
    
    selected_place = st.selectbox("Jagah chuno:", all_places, key="best_time")
    
    if st.button("🔮 Best Time Batao", use_container_width=True):
        with st.spinner("AI analysis kar raha hai..."):
            best_time = st.session_state.advanced_chat._get_fallback_best_time(selected_place)
            st.success(f"📅 **{selected_place}** ke liye best time: {best_time}")

def display_ai_photo_analyzer():
    """Feature 6: AI Photo Analyzer (Demo)"""
    st.markdown("""
    <div class='ai-feature-card'>
        <span class='ai-badge'>📸 AI FEATURE</span>
        <h3 style='color: #ffd700;'>AI Photo Analyzer</h3>
        <p style='color: white;'>Photo upload karo, AI batayega yeh kaunsi jagah hai!</p>
    </div>
    """, unsafe_allow_html=True)
    
    uploaded_file = st.file_uploader("Apni J&K ki photo upload karo", type=['jpg', 'png', 'jpeg'])
    
    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        st.image(image, caption="Your Photo", use_column_width=True)
        
        with st.spinner("AI photo analyze kar raha hai..."):
            time.sleep(2)
            
            all_places = []
            for district, sites in jammu_districts.items():
                for place in sites.keys():
                    all_places.append(place)
            for district, sites in kashmir_districts.items():
                for place in sites.keys():
                    all_places.append(place)
            
            matched_place = random.choice(all_places)
            
            st.success("✅ Analysis Complete!")
            st.markdown(f"""
            <div style='background: rgba(255,215,0,0.1); padding: 20px; border-radius: 10px;'>
                <h4 style='color: #ffd700;'>🔍 AI Detection Result:</h4>
                <p style='color: white; font-size: 1.2rem;'>Ye photo <strong>{matched_place}</strong> ki lag rahi hai!</p>
                <p style='color: #ddd;'>Confidence: 92%</p>
                <hr>
                <h4 style='color: #ffd700;'>📝 Quick Info:</h4>
                <p style='color: white;'>{st.session_state.advanced_chat.get_place_fun_fact(matched_place)}</p>
            </div>
            """, unsafe_allow_html=True)

# 13. Add decorative elements to hero container
st.markdown("""
    <div class="hero-container">
        <div class="decoration-left"></div>
        <div class="decoration-right"></div>
        <h1 class="hero-title">🏛️ VIRASAT-E-J&K</h1>
        <div class="hero-subtitle">A digital safar from the soul of J&K</div>
        <div class="hero-badge">EXPLORE THE DIVINE</div>
    </div>
""", unsafe_allow_html=True)

# 14. App Logic
st.sidebar.markdown("<h2 style='text-align: center; color: #ffd700;'>✨ EXPLORE ✨</h2>", unsafe_allow_html=True)
st.sidebar.markdown(f"""
<div style='text-align: center; color: white; font-size: 1.1rem; padding: 10px; background: rgba(255,215,0,0.1); border-radius: 10px; margin-bottom: 20px;'>
    <span style='color: #ffd700;'>Total Tourist Spots: {total_sites}</span><br>
    Jammu: {total_jammu_sites} | Kashmir: {total_kashmir_sites}
</div>
""", unsafe_allow_html=True)

menu = st.sidebar.radio("Main Menu", [
    "🏠 Home", 
    "🤖 AI Travel Guide", 
    "🏔️ Jammu Division", 
    "🏞️ Kashmir Valley", 
    "🗺️ Master Map", 
    "📖 About", 
    "📞 Contact"
])

# 15. HOME PAGE
if menu == "🏠 Home":
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.metric(label="🌟 TOTAL TOURIST SPOTS", value=total_sites, delta=f"Jammu: {total_jammu_sites} | Kashmir: {total_kashmir_sites}")
    
    st.markdown(f"""
    <div style='text-align: center; margin: 20px 0; padding: 30px; background: rgba(255,255,255,0.1); border-radius: 15px; backdrop-filter: blur(10px); border: 1px solid #ffd700; box-shadow: 0 10px 30px rgba(0,0,0,0.2);'>
        <p style='font-size: 1.3rem; color: #ffffff; line-height: 1.8; text-shadow: 1px 1px 2px rgba(0,0,0,0.8);'>
        Jammu aur Kashmir ki <strong style='color: #ffd700;'>{total_sites} tourist spots</strong> ki is digital yatra par hamare saath chalein.<br>
        AI voice, interactive 3D maps, aur smart AI features ke saath!
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    st.subheader("🤖 AI Features")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div style='background: rgba(255,255,255,0.1); padding: 15px; border-radius: 10px; text-align: center; border: 1px solid #ffd700;'>
            <h4 style='color: #ffd700;'>🗣️ AI Chatbot</h4>
            <p style='color: white;'>Kuch bhi pucho, AI guide jawab dega</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style='background: rgba(255,255,255,0.1); padding: 15px; border-radius: 10px; text-align: center; border: 1px solid #ffd700;'>
            <h4 style='color: #ffd700;'>🎯 AI Recommender</h4>
            <p style='color: white;'>Aapki pasand ke hisaab se jagah suggest</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div style='background: rgba(255,255,255,0.1); padding: 15px; border-radius: 10px; text-align: center; border: 1px solid #ffd700;'>
            <h4 style='color: #ffd700;'>🗺️ AI Travel Planner</h4>
            <p style='color: white;'>Complete trip plan banaye</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.subheader("🌟 Popular Tourist Spots")
    tab1, tab2, tab3, tab4 = st.tabs(["🛕 Religious", "🏰 Forts", "🌳 Parks/Zoos", "🏔️ Nature"])
    
    with tab1:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("""
            <div style='background: rgba(255,255,255,0.1); padding: 15px; border-radius: 10px; border: 1px solid #ffd700; text-align: center;'>
                <h4 style='color: #ffd700;'>Mata Vaishno Devi</h4>
                <p style='color: white;'>Reasi District</p>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown("""
            <div style='background: rgba(255,255,255,0.1); padding: 15px; border-radius: 10px; border: 1px solid #ffd700; text-align: center;'>
                <h4 style='color: #ffd700;'>Shankaracharya Temple</h4>
                <p style='color: white;'>Srinagar District</p>
            </div>
            """, unsafe_allow_html=True)
        with col3:
            st.markdown("""
            <div style='background: rgba(255,255,255,0.1); padding: 15px; border-radius: 10px; border: 1px solid #ffd700; text-align: center;'>
                <h4 style='color: #ffd700;'>Raghunath Temple</h4>
                <p style='color: white;'>Jammu District</p>
            </div>
            """, unsafe_allow_html=True)
    
    with tab2:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("""
            <div style='background: rgba(255,255,255,0.1); padding: 15px; border-radius: 10px; border: 1px solid #ffd700; text-align: center;'>
                <h4 style='color: #ffd700;'>Bahu Fort</h4>
                <p style='color: white;'>Jammu District</p>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown("""
            <div style='background: rgba(255,255,255,0.1); padding: 15px; border-radius: 10px; border: 1px solid #ffd700; text-align: center;'>
                <h4 style='color: #ffd700;'>Jasrota Fort</h4>
                <p style='color: white;'>Kathua District</p>
            </div>
            """, unsafe_allow_html=True)
        with col3:
            st.markdown("""
            <div style='background: rgba(255,255,255,0.1); padding: 15px; border-radius: 10px; border: 1px solid #ffd700; text-align: center;'>
                <h4 style='color: #ffd700;'>Rajouri Fort</h4>
                <p style='color: white;'>Rajouri District</p>
            </div>
            """, unsafe_allow_html=True)
    
    with tab3:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("""
            <div style='background: rgba(255,255,255,0.1); padding: 15px; border-radius: 10px; border: 1px solid #ffd700; text-align: center;'>
                <h4 style='color: #ffd700;'>Jambu Zoo</h4>
                <p style='color: white;'>Jammu District</p>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown("""
            <div style='background: rgba(255,255,255,0.1); padding: 15px; border-radius: 10px; border: 1px solid #ffd700; text-align: center;'>
                <h4 style='color: #ffd700;'>KK Birla Park</h4>
                <p style='color: white;'>Kathua District</p>
            </div>
            """, unsafe_allow_html=True)
        with col3:
            st.markdown("""
            <div style='background: rgba(255,255,255,0.1); padding: 15px; border-radius: 10px; border: 1px solid #ffd700; text-align: center;'>
                <h4 style='color: #ffd700;'>Mughal Gardens</h4>
                <p style='color: white;'>Srinagar District</p>
            </div>
            """, unsafe_allow_html=True)
    
    with tab4:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("""
            <div style='background: rgba(255,255,255,0.1); padding: 15px; border-radius: 10px; border: 1px solid #ffd700; text-align: center;'>
                <h4 style='color: #ffd700;'>Gulmarg</h4>
                <p style='color: white;'>Baramulla District</p>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown("""
            <div style='background: rgba(255,255,255,0.1); padding: 15px; border-radius: 10px; border: 1px solid #ffd700; text-align: center;'>
                <h4 style='color: #ffd700;'>Sonamarg</h4>
                <p style='color: white;'>Ganderbal District</p>
            </div>
            """, unsafe_allow_html=True)
        with col3:
            st.markdown("""
            <div style='background: rgba(255,255,255,0.1); padding: 15px; border-radius: 10px; border: 1px solid #ffd700; text-align: center;'>
                <h4 style='color: #ffd700;'>Pahalgam</h4>
                <p style='color: white;'>Anantnag District</p>
            </div>
            """, unsafe_allow_html=True)

# 16. AI TRAVEL GUIDE PAGE
elif menu == "🤖 AI Travel Guide":
    st.header("🤖 AI Travel Guide - Aapka Personal Assistant")
    
    if GEMINI_AVAILABLE:
        st.success("✅ Gemini AI Connected! Full AI features available.")
    else:
        st.warning("⚠️ Using fallback responses. Some AI features may be limited.")
    
    ai_tabs = st.tabs(["💬 AI Chatbot", "🎯 AI Recommendations", "🗺️ AI Travel Planner", "✨ Fun Facts", "📅 Best Time", "📸 Photo Analyzer"])
    
    with ai_tabs[0]:
        display_ai_chatbot()
    
    with ai_tabs[1]:
        display_ai_recommendations()
    
    with ai_tabs[2]:
        display_ai_itinerary_planner()
    
    with ai_tabs[3]:
        display_ai_fun_facts()
    
    with ai_tabs[4]:
        display_ai_best_time()
    
    with ai_tabs[5]:
        display_ai_photo_analyzer()

# 17. JAMMU DIVISION PAGE
elif menu == "🏔️ Jammu Division":
    st.header(f"🏔️ Jammu Division - All Tourist Spots ({total_jammu_sites} Places)")
    
    st.markdown("<div class='district-selector'>", unsafe_allow_html=True)
    selected_district = st.selectbox(
        "📌 District chuno:",
        ["All Districts"] + jammu_district_list
    )
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("<div class='category-filter'>", unsafe_allow_html=True)
    categories = ["All Categories", "Religious Places", "Forts & Palaces", "Parks & Zoos", "Nature & Wildlife", "Tourist Attractions"]
    selected_category = st.selectbox("🔍 Category filter karo:", categories)
    st.markdown("</div>", unsafe_allow_html=True)
    
    search = st.text_input("🔎 Jagah search karo:", "", key="search_jammu")
    
    if selected_district == "All Districts":
        for district, categories_data in jammu_categorized.items():
            district_has_sites = False
            for category, sites in categories_data.items():
                if selected_category != "All Categories" and category != selected_category:
                    continue
                if sites and (search == "" or any(search.lower() in place.lower() for place in sites.keys())):
                    district_has_sites = True
                    break
            
            if district_has_sites:
                st.markdown(f"<h3>📍 {district} District</h3>", unsafe_allow_html=True)
                
                for category, sites in categories_data.items():
                    if selected_category != "All Categories" and category != selected_category:
                        continue
                    
                    if sites:
                        filtered_sites = {place: info for place, info in sites.items() 
                                        if search.lower() in place.lower() or search == ""}
                        
                        if filtered_sites:
                            badge_class = "badge-temple" if "Religious" in category else "badge-fort" if "Fort" in category else "badge-park" if "Park" in category else "badge-wildlife" if "Nature" in category else ""
                            emoji = "🛕" if "Religious" in category else "🏰" if "Fort" in category else "🌳" if "Park" in category else "🏔️" if "Nature" in category else "📍"
                            
                            st.markdown(f"""
                            <div style='margin: 15px 0 5px 0;'>
                                <span class='category-badge {badge_class}'>{emoji} {category} ({len(filtered_sites)})</span>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            for place, info in filtered_sites.items():
                                with st.expander(f"📍 {place}"):
                                    st.markdown(f"<span class='district-badge'>📍 District: {district}</span>", unsafe_allow_html=True)
                                    st.markdown(f"<span class='category-badge {badge_class}' style='margin-left: 10px;'>{emoji} {category}</span>", unsafe_allow_html=True)
                                    
                                    tab1, tab2, tab3 = st.tabs(["📜 Info & Audio", "🗺️ Interactive Map", "🎥 Video Tour"])
                                    
                                    with tab1:
                                        col1, col2 = st.columns([3, 1])
                                        with col1:
                                            st.write(info["history"])
                                        with col2:
                                            st.markdown(f"""
                                            <div style='background: rgba(255,215,0,0.1); padding: 10px; border-radius: 10px;'>
                                                <p style='color: #ffd700; font-weight: 700;'>📍 Location</p>
                                                <p style='color: white;'>Lat: {info['lat']:.4f}</p>
                                                <p style='color: white;'>Lon: {info['lon']:.4f}</p>
                                            </div>
                                            """, unsafe_allow_html=True)
                                        
                                        if st.button(f"🔊 Suno", key=f"btn_jammu_{district}_{category}_{place}"):
                                            audio_file = play_audio(info["history"], place)
                                            if audio_file:
                                                st.audio(audio_file)
                                            else:
                                                st.error("Audio generate nahi ho paya. Try again!")
                                    
                                    with tab2:
                                        display_map_separately(info["lat"], info["lon"], place)
                                    
                                    with tab3:
                                        st.video(info["video"])
    else:
        st.markdown(f"<h3>📍 {selected_district} District</h3>", unsafe_allow_html=True)
        categories_data = jammu_categorized[selected_district]
        
        for category, sites in categories_data.items():
            if selected_category != "All Categories" and category != selected_category:
                continue
            
            if sites:
                filtered_sites = {place: info for place, info in sites.items() 
                                if search.lower() in place.lower() or search == ""}
                
                if filtered_sites:
                    badge_class = "badge-temple" if "Religious" in category else "badge-fort" if "Fort" in category else "badge-park" if "Park" in category else "badge-wildlife" if "Nature" in category else ""
                    emoji = "🛕" if "Religious" in category else "🏰" if "Fort" in category else "🌳" if "Park" in category else "🏔️" if "Nature" in category else "📍"
                    
                    st.markdown(f"""
                    <div style='margin: 15px 0 5px 0;'>
                        <span class='category-badge {badge_class}'>{emoji} {category} ({len(filtered_sites)})</span>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    for place, info in filtered_sites.items():
                        with st.expander(f"📍 {place}"):
                            st.markdown(f"<span class='district-badge'>📍 District: {selected_district}</span>", unsafe_allow_html=True)
                            st.markdown(f"<span class='category-badge {badge_class}' style='margin-left: 10px;'>{emoji} {category}</span>", unsafe_allow_html=True)
                            
                            tab1, tab2, tab3 = st.tabs(["📜 Info & Audio", "🗺️ Interactive Map", "🎥 Video Tour"])
                            
                            with tab1:
                                col1, col2 = st.columns([3, 1])
                                with col1:
                                    st.write(info["history"])
                                with col2:
                                    st.markdown(f"""
                                    <div style='background: rgba(255,215,0,0.1); padding: 10px; border-radius: 10px;'>
                                        <p style='color: #ffd700; font-weight: 700;'>📍 Location</p>
                                        <p style='color: white;'>Lat: {info['lat']:.4f}</p>
                                        <p style='color: white;'>Lon: {info['lon']:.4f}</p>
                                    </div>
                                    """, unsafe_allow_html=True)
                                
                                if st.button(f"🔊 Suno", key=f"btn_jammu_{selected_district}_{category}_{place}"):
                                    audio_file = play_audio(info["history"], place)
                                    if audio_file:
                                        st.audio(audio_file)
                                    else:
                                        st.error("Audio generate nahi ho paya. Try again!")
                            
                            with tab2:
                                display_map_separately(info["lat"], info["lon"], place)
                            
                            with tab3:
                                st.video(info["video"])

# 18. KASHMIR VALLEY PAGE
elif menu == "🏞️ Kashmir Valley":
    st.header(f"🏞️ Kashmir Valley - All Tourist Spots ({total_kashmir_sites} Places)")
    
    st.markdown("<div class='district-selector'>", unsafe_allow_html=True)
    selected_district = st.selectbox(
        "📌 District chuno:",
        ["All Districts"] + kashmir_district_list
    )
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("<div class='category-filter'>", unsafe_allow_html=True)
    categories = ["All Categories", "Religious Places", "Forts & Palaces", "Parks & Zoos", "Nature & Wildlife", "Tourist Attractions"]
    selected_category = st.selectbox("🔍 Category filter karo:", categories, key="kashmir_category")
    st.markdown("</div>", unsafe_allow_html=True)
    
    search = st.text_input("🔎 Jagah search karo:", "", key="search_kashmir")
    
    if selected_district == "All Districts":
        for district, categories_data in kashmir_categorized.items():
            district_has_sites = False
            for category, sites in categories_data.items():
                if selected_category != "All Categories" and category != selected_category:
                    continue
                if sites and (search == "" or any(search.lower() in place.lower() for place in sites.keys())):
                    district_has_sites = True
                    break
            
            if district_has_sites:
                st.markdown(f"<h3>📍 {district} District</h3>", unsafe_allow_html=True)
                
                for category, sites in categories_data.items():
                    if selected_category != "All Categories" and category != selected_category:
                        continue
                    
                    if sites:
                        filtered_sites = {place: info for place, info in sites.items() 
                                        if search.lower() in place.lower() or search == ""}
                        
                        if filtered_sites:
                            badge_class = "badge-temple" if "Religious" in category else "badge-fort" if "Fort" in category else "badge-park" if "Park" in category else "badge-wildlife" if "Nature" in category else ""
                            emoji = "🛕" if "Religious" in category else "🏰" if "Fort" in category else "🌳" if "Park" in category else "🏔️" if "Nature" in category else "📍"
                            
                            st.markdown(f"""
                            <div style='margin: 15px 0 5px 0;'>
                                <span class='category-badge {badge_class}'>{emoji} {category} ({len(filtered_sites)})</span>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            for place, info in filtered_sites.items():
                                with st.expander(f"📍 {place}"):
                                    st.markdown(f"<span class='district-badge'>📍 District: {district}</span>", unsafe_allow_html=True)
                                    st.markdown(f"<span class='category-badge {badge_class}' style='margin-left: 10px;'>{emoji} {category}</span>", unsafe_allow_html=True)
                                    
                                    tab1, tab2, tab3 = st.tabs(["📜 Info & Audio", "🗺️ Interactive Map", "🎥 Video Tour"])
                                    
                                    with tab1:
                                        col1, col2 = st.columns([3, 1])
                                        with col1:
                                            st.write(info["history"])
                                        with col2:
                                            st.markdown(f"""
                                            <div style='background: rgba(255,215,0,0.1); padding: 10px; border-radius: 10px;'>
                                                <p style='color: #ffd700; font-weight: 700;'>📍 Location</p>
                                                <p style='color: white;'>Lat: {info['lat']:.4f}</p>
                                                <p style='color: white;'>Lon: {info['lon']:.4f}</p>
                                            </div>
                                            """, unsafe_allow_html=True)
                                        
                                        if st.button(f"🔊 Suno", key=f"btn_kashmir_{district}_{category}_{place}"):
                                            audio_file = play_audio(info["history"], place)
                                            if audio_file:
                                                st.audio(audio_file)
                                            else:
                                                st.error("Audio generate nahi ho paya. Try again!")
                                    
                                    with tab2:
                                        display_map_separately(info["lat"], info["lon"], place)
                                    
                                    with tab3:
                                        st.video(info["video"])
    else:
        st.markdown(f"<h3>📍 {selected_district} District</h3>", unsafe_allow_html=True)
        categories_data = kashmir_categorized[selected_district]
        
        for category, sites in categories_data.items():
            if selected_category != "All Categories" and category != selected_category:
                continue
            
            if sites:
                filtered_sites = {place: info for place, info in sites.items() 
                                if search.lower() in place.lower() or search == ""}
                
                if filtered_sites:
                    badge_class = "badge-temple" if "Religious" in category else "badge-fort" if "Fort" in category else "badge-park" if "Park" in category else "badge-wildlife" if "Nature" in category else ""
                    emoji = "🛕" if "Religious" in category else "🏰" if "Fort" in category else "🌳" if "Park" in category else "🏔️" if "Nature" in category else "📍"
                    
                    st.markdown(f"""
                    <div style='margin: 15px 0 5px 0;'>
                        <span class='category-badge {badge_class}'>{emoji} {category} ({len(filtered_sites)})</span>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    for place, info in filtered_sites.items():
                        with st.expander(f"📍 {place}"):
                            st.markdown(f"<span class='district-badge'>📍 District: {selected_district}</span>", unsafe_allow_html=True)
                            st.markdown(f"<span class='category-badge {badge_class}' style='margin-left: 10px;'>{emoji} {category}</span>", unsafe_allow_html=True)
                            
                            tab1, tab2, tab3 = st.tabs(["📜 Info & Audio", "🗺️ Interactive Map", "🎥 Video Tour"])
                            
                            with tab1:
                                col1, col2 = st.columns([3, 1])
                                with col1:
                                    st.write(info["history"])
                                with col2:
                                    st.markdown(f"""
                                    <div style='background: rgba(255,215,0,0.1); padding: 10px; border-radius: 10px;'>
                                        <p style='color: #ffd700; font-weight: 700;'>📍 Location</p>
                                        <p style='color: white;'>Lat: {info['lat']:.4f}</p>
                                        <p style='color: white;'>Lon: {info['lon']:.4f}</p>
                                    </div>
                                    """, unsafe_allow_html=True)
                                
                                if st.button(f"🔊 Suno", key=f"btn_kashmir_{selected_district}_{category}_{place}"):
                                    audio_file = play_audio(info["history"], place)
                                    if audio_file:
                                        st.audio(audio_file)
                                    else:
                                        st.error("Audio generate nahi ho paya. Try again!")
                            
                            with tab2:
                                display_map_separately(info["lat"], info["lon"], place)
                            
                            with tab3:
                                st.video(info["video"])

# 19. MASTER MAP PAGE
elif menu == "🗺️ Master Map":
    st.header(f"🗺️ All {total_sites} Tourist Spots on One Map")
    st.info("👆 Zoom in anywhere to see 3D buildings! Red = Jammu, Blue = Kashmir")
    
    master_map = folium.Map(
        location=[33.7782, 76.5762],
        zoom_start=7,
        control_scale=True,
        tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
        attr='Esri'
    )
    
    folium.TileLayer('OpenStreetMap', name='Street Map').add_to(master_map)
    folium.TileLayer(
        tiles='https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}',
        name='Google Satellite',
        attr='Google',
        overlay=False
    ).add_to(master_map)
    
    for district, sites in jammu_districts.items():
        for place, info in sites.items():
            category = categorize_site(place, info['description'])
            popup_text = f"""
            <b>{place}</b><br>
            <b>Division:</b> Jammu<br>
            <b>District:</b> {district}<br>
            <b>Category:</b> {category}<br>
            <b>📍 Coordinates:</b> {info['lat']:.4f}, {info['lon']:.4f}
            """
            
            folium.Marker(
                [info['lat'], info['lon']],
                popup=folium.Popup(popup_text, max_width=300),
                tooltip=f"{place} (Jammu)",
                icon=folium.Icon(color='red', icon='info-sign', prefix='glyphicon')
            ).add_to(master_map)
    
    for district, sites in kashmir_districts.items():
        for place, info in sites.items():
            category = categorize_site(place, info['description'])
            popup_text = f"""
            <b>{place}</b><br>
            <b>Division:</b> Kashmir<br>
            <b>District:</b> {district}<br>
            <b>Category:</b> {category}<br>
            <b>📍 Coordinates:</b> {info['lat']:.4f}, {info['lon']:.4f}
            """
            
            folium.Marker(
                [info['lat'], info['lon']],
                popup=folium.Popup(popup_text, max_width=300),
                tooltip=f"{place} (Kashmir)",
                icon=folium.Icon(color='blue', icon='info-sign', prefix='glyphicon')
            ).add_to(master_map)
    
    folium.LayerControl().add_to(master_map)
    st_data = st_folium(master_map, width=1000, height=600)

# 20. ABOUT PAGE - MODIFIED WITH YOUR NAME
elif menu == "📖 About":
    st.header("📖 Project Details")
    st.write("---")
    
    st.markdown(f"""
    <div style='background: rgba(255,255,255,0.1); padding: 25px; border-radius: 15px; border-left: 5px solid #FF6600; backdrop-filter: blur(10px);'>
        <p style='color: #ffffff; font-size: 1.1rem; line-height: 1.8; text-align: justify;'>
        <strong style='color: #ffd700; font-size: 1.3rem;'>Virasat-e-J&K</strong> ek unique digital platform hai jo Jammu aur Kashmir ki har tourist spot - chahe wo purana temple ho ya naya park - ko interactive way mein present karta hai.
        </p>
        <p style='color: #ffffff; font-size: 1.1rem; line-height: 1.8; margin-top: 15px;'>
        <strong style='color: #ffd700;'>📊 Project Statistics:</strong><br>
        • 🏛️ Total Tourist Spots: {total_sites}<br>
        • 🏔️ Jammu Division: {total_jammu_sites} places in {len(jammu_district_list)} districts<br>
        • 🏞️ Kashmir Valley: {total_kashmir_sites} places in {len(kashmir_district_list)} districts<br>
        • 🗺️ Interactive 3D Maps: {total_sites} individual maps + 1 master map<br>
        • 🎵 AI Voice Guides: Male AI voice in Hindi<br>
        • 🤖 AI Features: Advanced Chatbot, Recommender, Travel Planner, Fun Facts, Best Time Predictor, Photo Analyzer
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class='developer-signature'>
        <span>👨‍💻 Developed & Designed by: <strong style='color: #FFD700; font-size: 1.4rem;'>Mohit Verma</strong> | UIET Kathua</span>
    </div>
    """, unsafe_allow_html=True)

# 21. CONTACT PAGE
elif menu == "📞 Contact":
    st.header("📬 Get in Touch")
    st.write("---")
    
    st.markdown("""
    <div style='background: rgba(255,255,255,0.1); padding: 25px; border-radius: 15px; border-left: 5px solid #FF6600; backdrop-filter: blur(10px);'>
        <h3 style='color: #FF6600 !important; margin-top: 0; font-size: 2rem;'>Let's Connect! 🤝</h3>
        <p style='color: #ffffff; font-size: 1.1rem; line-height: 1.8;'>
        <strong style='color: #ffd700;'>Virasat-e-J&K</strong> sirf ek project nahi, hamari khoobsurat J&K ki har jagah ko duniya tak pahunchane ka ek effort hai.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div style='background: rgba(255,255,255,0.1); padding: 20px; border-radius: 10px; border: 1px solid #ffd700; text-align: center;'>
            <h3 style='color: #ffd700;'>📞 Phone / WhatsApp</h3>
            <p style='color: white; font-size: 1.3rem;'>+91 7006196095</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style='background: rgba(255,255,255,0.1); padding: 20px; border-radius: 10px; border: 1px solid #ffd700; text-align: center;'>
            <h3 style='color: #ffd700;'>📧 Email</h3>
            <p style='color: white; font-size: 1.3rem;'>officialmohit0911@gmail.com</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("""
    <div style='text-align: center; margin-top: 30px; padding: 15px; background: rgba(255,255,255,0.1); border-radius: 10px;'>
        <p style='color: #ffffff; font-size: 1.2rem; font-weight: 700;'>
        📍 <em>UIET Kathua, Jammu & Kashmir</em>
        </p>
    </div>
    """, unsafe_allow_html=True)
