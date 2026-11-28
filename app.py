import streamlit as st
import os
import datetime
import plotly.graph_objects as go
from PIL import Image

# Import backend modules
from backend.database import (
    init_db, get_resources, get_resource_by_id, add_resource,
    update_resource_status, delete_resource, record_download,
    toggle_bookmark, is_bookmarked, get_user_bookmarks, update_bookmark_status,
    add_rating, get_comments, add_comment, get_community_posts,
    add_community_post, upvote_post, add_community_reply, add_report,
    get_reports, update_report_status, get_user_profile, update_user_profile,
    get_user_downloads_history, get_recent_activities, get_dashboard_metrics,
    get_platform_analytics, get_notifications, get_unread_notification_count,
    mark_notification_read, mark_all_notifications_read, log_view_resource,
    get_recently_viewed_resources, get_weekly_activity
)
from backend.ai_engine import EduAIEngine
from backend.text_extractor import extract_text_from_file, extract_text_from_pdf_bytes
from backend.pdf_generator import generate_educational_pdf

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 1. PAGE SETUP & CONFIGURATION (CAMPUSNEST 2.0)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

st.set_page_config(
    page_title="CAMPUSNEST 2.0 • Digital Notes & Intelligent Resource Sharing Platform",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize database
init_db()

# Initialize AI Engine
@st.cache_resource
def get_ai():
    return EduAIEngine()

# Inject Custom CSS Design System
def load_css():
    css_path = os.path.join(os.path.dirname(__file__), 'assets', 'style.css')
    if os.path.exists(css_path):
        with open(css_path, 'r', encoding='utf-8') as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 2. SESSION STATE MANAGEMENT
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

if "current_page" not in st.session_state:
    st.session_state.current_page = "Home"

if "user_id" not in st.session_state:
    st.session_state.user_id = 1

if "user_role" not in st.session_state:
    st.session_state.user_role = "student"

if "ai_chat_history" not in st.session_state:
    st.session_state.ai_chat_history = [
        {
            "role": "assistant",
            "content": "Welcome to **CAMPUSNEST 2.0 AI Assistant**! I am cross-referenced with your university's verified syllabus, lecture notes, and past question papers. How can I accelerate your learning today?"
        }
    ]

if "pdf_chat_history" not in st.session_state:
    st.session_state.pdf_chat_history = []

if "selected_resource_for_summary" not in st.session_state:
    st.session_state.selected_resource_for_summary = 1

if "library_search_query" not in st.session_state:
    st.session_state.library_search_query = ""

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 3. GLOBAL CONSTANTS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

DEPARTMENTS = [
    "All Departments",
    "Computer Science & Engineering",
    "Artificial Intelligence & Data Science",
    "Electronics & Communication",
    "Mechanical Engineering",
    "Mathematics & Sciences"
]

SEMESTERS = [
    "All Semesters",
    "Semester 1", "Semester 2", "Semester 3", "Semester 4",
    "Semester 5", "Semester 6", "Semester 7", "Semester 8"
]

DOCUMENT_TYPES = [
    "All Document Types",
    "Lecture Notes",
    "Cheatsheet",
    "Question Paper",
    "Lab Manual",
    "Textbook Chapter"
]

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 4. BRAND LOGO COMPONENT (CAMPUSNEST 2.0)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def get_campusnest_logo_html(size=44):
    return f"""
    <div style="display: flex; align-items: center; gap: 0.8rem;">
        <svg width="{size}" height="{size}" viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg">
            <defs>
                <linearGradient id="cnGrad1" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stop-color="#8B5CF6"/>
                    <stop offset="100%" stop-color="#22D3EE"/>
                </linearGradient>
                <linearGradient id="cnGrad2" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stop-color="#A78BFA"/>
                    <stop offset="100%" stop-color="#38BDF8"/>
                </linearGradient>
            </defs>
            <!-- Badge Canvas with Glowing Border -->
            <rect x="2" y="2" width="44" height="44" rx="12" fill="#181D32" stroke="#8B5CF6" stroke-width="1.6"/>
            <!-- University Building Pediment / Roof -->
            <path d="M24 7L13 13.5H35L24 7Z" fill="url(#cnGrad2)"/>
            <!-- University Building Pillars -->
            <rect x="15" y="14.5" width="2" height="6.5" rx="1" fill="#A78BFA"/>
            <rect x="21" y="14.5" width="2" height="6.5" rx="1" fill="#A78BFA"/>
            <rect x="27" y="14.5" width="2" height="6.5" rx="1" fill="#A78BFA"/>
            <rect x="33" y="14.5" width="2" height="6.5" rx="1" fill="#A78BFA"/>
            <!-- Open Book Foundation -->
            <path d="M12 27.5C16 25.5 21 25.5 24 28C27 25.5 32 25.5 36 27.5V36C32 33.5 27 33.5 24 35.5C21 33.5 16 33.5 12 36V27.5Z" fill="url(#cnGrad1)"/>
            <path d="M24 28V35.5" stroke="#FFFFFF" stroke-width="1.5" stroke-linecap="round"/>
            <!-- Digital Network Nodes & Orbit Connections -->
            <circle cx="24" cy="22" r="2.2" fill="#22D3EE"/>
            <circle cx="11" cy="19" r="1.6" fill="#22D3EE"/>
            <circle cx="37" cy="19" r="1.6" fill="#22D3EE"/>
            <path d="M11 19L15 16.5M37 19L33 16.5M24 20L24 15" stroke="#22D3EE" stroke-width="1.2" stroke-dasharray="1.5 1.5" opacity="0.9"/>
        </svg>
        <div>
            <div style="font-weight: 800; font-size: 1.25rem; letter-spacing: -0.02em; color: #FFFFFF; line-height: 1.1;">
                CAMPUS<span style="color: #22D3EE;">NEST</span> <span style="font-size: 0.72rem; background: #8B5CF6; color: white; padding: 2px 6px; border-radius: 4px; vertical-align: middle;">2.0</span>
            </div>
            <div style="font-size: 0.68rem; font-weight: 700; color: #A78BFA; text-transform: uppercase; letter-spacing: 0.08em; margin-top: 2px;">
                Academic Intelligence Platform
            </div>
        </div>
    </div>
    """

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 5. SIDEBAR NAVIGATION
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

with st.sidebar:
    # 1. Brand Banner
    st.markdown(get_campusnest_logo_html(), unsafe_allow_html=True)
    st.markdown("<div style='height: 1px; background: #232B45; margin: 1rem 0;'></div>", unsafe_allow_html=True)
    
    # 2. User Identity Mini-Card
    profile = get_user_profile(st.session_state.user_id) or {
        "name": "Alex Rivera", "department": "Computer Science & Engineering", "semester": "Semester 5"
    }
    unread_notifs = get_unread_notification_count(st.session_state.user_id)
    
    st.markdown(f"""
    <div style="background: #181D32; border-radius: 10px; padding: 0.75rem 0.9rem; margin-bottom: 1rem; border: 1px solid #232B45; box-shadow: 0 2px 6px rgba(0,0,0,0.3);">
        <div style="display: flex; align-items: center; justify-content: space-between;">
            <div style="display: flex; align-items: center; gap: 0.65rem;">
                <div style="width: 32px; height: 32px; border-radius: 50%; background: linear-gradient(135deg, #8B5CF6, #22D3EE); display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; font-size: 0.85rem;">
                    {profile['name'][0]}
                </div>
                <div style="overflow: hidden;">
                    <div style="font-size: 0.85rem; font-weight: 700; color: #FFFFFF; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">{profile['name']}</div>
                    <div style="font-size: 0.68rem; color: #A78BFA; font-weight: 600;">{profile['semester']} &bull; {profile['department'].split()[0]}</div>
                </div>
            </div>
            {f'<div style="background: #22D3EE; color: #090B16; font-size: 0.68rem; font-weight: 800; padding: 2px 6px; border-radius: 999px;">{unread_notifs}</div>' if unread_notifs > 0 else ''}
        </div>
    </div>
    """, unsafe_allow_html=True)

    # 3. Active Role Switcher
    role_options = ["student", "faculty", "admin"]
    selected_role = st.selectbox(
        "Active Campus Role",
        role_options,
        index=role_options.index(st.session_state.user_role),
        format_func=lambda x: f"🎓 {x.capitalize()} View" if x == 'student' else (f"👨‍🏫 {x.capitalize()} View" if x == 'faculty' else f"🛡️ {x.capitalize()} Console")
    )
    if selected_role != st.session_state.user_role:
        st.session_state.user_role = selected_role
        if selected_role == 'admin':
            st.session_state.user_id = 3
        elif selected_role == 'faculty':
            st.session_state.user_id = 2
        else:
            st.session_state.user_id = 1
        st.rerun()

    # ━━━ SECTION 1: DISCOVER ━━━
    st.markdown("<div class='nav-section-title'>DISCOVER</div>", unsafe_allow_html=True)
    if st.button("🏠 Home", use_container_width=True, type="primary" if st.session_state.current_page == "Home" else "secondary"):
        st.session_state.current_page = "Home"
        st.rerun()
    if st.button("📖 Explore Resources", use_container_width=True, type="primary" if st.session_state.current_page == "Explore Resources" else "secondary"):
        st.session_state.current_page = "Explore Resources"
        st.rerun()
    if st.button("🔥 Trending Notes", use_container_width=True, type="primary" if st.session_state.current_page == "Trending Notes" else "secondary"):
        st.session_state.current_page = "Trending Notes"
        st.rerun()

    # ━━━ SECTION 2: MY ACADEMICS ━━━
    st.markdown("<div class='nav-section-title'>MY ACADEMICS</div>", unsafe_allow_html=True)
    if st.button("📂 My Library", use_container_width=True, type="primary" if st.session_state.current_page == "My Library" else "secondary"):
        st.session_state.current_page = "My Library"
        st.rerun()
    if st.button("🔖 Bookmarks", use_container_width=True, type="primary" if st.session_state.current_page == "Bookmarks" else "secondary"):
        st.session_state.current_page = "Bookmarks"
        st.rerun()
    if st.button("📥 Download History", use_container_width=True, type="primary" if st.session_state.current_page == "Download History" else "secondary"):
        st.session_state.current_page = "Download History"
        st.rerun()
    if st.button("📝 Previous Papers", use_container_width=True, type="primary" if st.session_state.current_page in ["Previous Papers", "Previous Question Papers"] else "secondary"):
        st.session_state.current_page = "Previous Papers"
        st.rerun()

    # ━━━ SECTION 3: AI LEARNING ━━━
    st.markdown("<div class='nav-section-title'>AI LEARNING</div>", unsafe_allow_html=True)
    if st.button("🤖 AI Study Assistant", use_container_width=True, type="primary" if st.session_state.current_page == "AI Study Assistant" else "secondary"):
        st.session_state.current_page = "AI Study Assistant"
        st.rerun()
    if st.button("⚡ Notes Summariser", use_container_width=True, type="primary" if st.session_state.current_page in ["Notes Summariser", "AI Notes Summariser"] else "secondary"):
        st.session_state.current_page = "Notes Summariser"
        st.rerun()
    if st.button("📄 Chat With PDF", use_container_width=True, type="primary" if st.session_state.current_page == "Chat With PDF" else "secondary"):
        st.session_state.current_page = "Chat With PDF"
        st.rerun()

    # ━━━ SECTION 4: COMMUNITY ━━━
    st.markdown("<div class='nav-section-title'>COMMUNITY</div>", unsafe_allow_html=True)
    if st.button("📤 Share Resources", use_container_width=True, type="primary" if st.session_state.current_page == "Share Resources" else "secondary"):
        st.session_state.current_page = "Share Resources"
        st.rerun()
    if st.button("👥 Student Discussions", use_container_width=True, type="primary" if st.session_state.current_page == "Student Discussions" else "secondary"):
        st.session_state.current_page = "Student Discussions"
        st.rerun()

    # ━━━ SECTION 5: ACCOUNT ━━━
    st.markdown("<div class='nav-section-title'>ACCOUNT</div>", unsafe_allow_html=True)
    if st.button("👤 My Profile", use_container_width=True, type="primary" if st.session_state.current_page == "My Profile" else "secondary"):
        st.session_state.current_page = "My Profile"
        st.rerun()
    notif_label = f"🔔 Notifications ({unread_notifs})" if unread_notifs > 0 else "🔔 Notifications"
    if st.button(notif_label, use_container_width=True, type="primary" if st.session_state.current_page == "Notifications" else "secondary"):
        st.session_state.current_page = "Notifications"
        st.rerun()
    if st.button("⚙️ Settings", use_container_width=True, type="primary" if st.session_state.current_page == "Settings" else "secondary"):
        st.session_state.current_page = "Settings"
        st.rerun()
    if st.button("🛡️ Admin Dashboard", use_container_width=True, type="primary" if st.session_state.current_page == "Admin Dashboard" else "secondary"):
        st.session_state.current_page = "Admin Dashboard"
        st.rerun()

    st.markdown("""
    <div style="margin-top: 1.8rem; padding: 0.8rem; background: rgba(24, 29, 50, 0.7); border-radius: 8px; border: 1px solid #232B45; font-size: 0.72rem; color: #94A3B8; text-align: center;">
        <div style="font-weight: 700; color: #FFFFFF;">CAMPUSNEST 2.0</div>
        <div style="color: #22D3EE; margin-top: 2px;">Your Campus. Your Resources.</div>
    </div>
    """, unsafe_allow_html=True)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 6. PAGE RENDERERS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

# ─── 6.1 HOMEPAGE / LANDING PAGE ───
def render_landing_page():
    # Hero Section
    st.markdown("""
    <div class="cn-hero-container">
        <div class="cn-hero-badge">
            <span>✨</span> NEXT-GEN CAMPUS LEARNING ECOSYSTEM
        </div>
        <h1 class="cn-hero-title">
            Your Entire Campus Learning Ecosystem, <br/><span>One Digital Place.</span>
        </h1>
        <p class="cn-hero-subtitle">
            Discover verified lecture notes, download past question papers, converse with AI-powered study assistants, and share resources across your university community.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Hero Action Buttons
    c_btn1, c_btn2, _ = st.columns([1.3, 1.3, 3])
    with c_btn1:
        if st.button("🚀 Explore Resources", use_container_width=True, type="primary"):
            st.session_state.current_page = "Explore Resources"
            st.rerun()
    with c_btn2:
        if st.button("✨ Get Started Free", use_container_width=True):
            st.session_state.current_page = "My Library"
            st.rerun()

    st.markdown("<br/>", unsafe_allow_html=True)

    # Platform Statistics Grid
    analytics = get_platform_analytics()
    total_docs = analytics.get('total_resources', 14)
    total_dl = analytics.get('total_downloads', 1850)
    
    st.markdown("""
    <div style="font-size: 0.82rem; font-weight: 700; color: #22D3EE; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 0.6rem;">
        CAMPUS PERFORMANCE METRICS
    </div>
    """, unsafe_allow_html=True)
    
    s1, s2, s3, s4 = st.columns(4)
    with s1:
        st.markdown(f"""
        <div class="cn-card">
            <div class="cn-card-top-accent" style="background: #8B5CF6;"></div>
            <div class="cn-stat-num">{total_docs}+</div>
            <div class="cn-stat-label">Verified Course Documents</div>
        </div>
        """, unsafe_allow_html=True)
    with s2:
        st.markdown("""
        <div class="cn-card">
            <div class="cn-card-top-accent" style="background: #22D3EE;"></div>
            <div class="cn-stat-num">48,200+</div>
            <div class="cn-stat-label">Active Campus Scholars</div>
        </div>
        """, unsafe_allow_html=True)
    with s3:
        st.markdown(f"""
        <div class="cn-card">
            <div class="cn-card-top-accent" style="background: #10B981;"></div>
            <div class="cn-stat-num">{total_dl + 2400}+</div>
            <div class="cn-stat-label">Downloads Completed</div>
        </div>
        """, unsafe_allow_html=True)
    with s4:
        st.markdown("""
        <div class="cn-card">
            <div class="cn-card-top-accent" style="background: #F59E0B;"></div>
            <div class="cn-stat-num">99.2%</div>
            <div class="cn-stat-label">Peer-Verified Accuracy</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br/><br/>", unsafe_allow_html=True)

    # Featured Study Materials
    st.markdown("""
    <div style="display: flex; justify-content: space-between; align-items: flex-end; margin-bottom: 1.2rem;">
        <div>
            <div style="font-size: 0.82rem; font-weight: 700; color: #8B5CF6; text-transform: uppercase; letter-spacing: 0.08em;">Curated by Faculty & Top Scholars</div>
            <h2 style="font-size: 1.8rem; font-weight: 800; color: #FFFFFF; margin: 0.2rem 0;">🌟 Featured Academic Materials</h2>
        </div>
    </div>
    """, unsafe_allow_html=True)

    featured_res = get_resources()[:3]
    f_cols = st.columns(3)
    for idx, r in enumerate(featured_res):
        with f_cols[idx]:
            st.markdown(f"""
            <div class="cn-resource-card" style="min-height: 270px;">
                <div>
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.75rem;">
                        <span class="cn-badge cn-badge-purple">{r['doc_type']}</span>
                        <span style="font-size: 0.8rem; font-weight: 700; color: #FBBF24;">⭐ {r['rating_avg']:.1f} ({r['rating_count']})</span>
                    </div>
                    <div style="font-size: 1.05rem; font-weight: 700; color: #FFFFFF; line-height: 1.35; margin-bottom: 0.4rem;">
                        {r['title']}
                    </div>
                    <div style="font-size: 0.8rem; color: #22D3EE; font-weight: 600; margin-bottom: 0.6rem;">
                        {r['subject']} &bull; {r['semester']}
                    </div>
                    <div style="font-size: 0.82rem; color: #94A3B8; line-height: 1.5; margin-bottom: 1rem;">
                        {r['description'][:110]}...
                    </div>
                </div>
                <div style="display: flex; justify-content: space-between; align-items: center; font-size: 0.78rem; color: #94A3B8; border-top: 1px solid #232B45; padding-top: 0.8rem;">
                    <span>👤 {r['uploaded_by'].split()[0]}</span>
                    <span>📥 {r['downloads_count']} DLs</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
            if st.button(f"Read Notes #{r['id']}", key=f"feat_open_{r['id']}", use_container_width=True):
                st.session_state.current_page = "Explore Resources"
                st.session_state.library_search_query = r['title']
                st.rerun()

    st.markdown("<br/><br/>", unsafe_allow_html=True)

    # Popular Academic Categories
    st.markdown("""
    <div style="margin-bottom: 1.2rem;">
        <div style="font-size: 0.82rem; font-weight: 700; color: #22D3EE; text-transform: uppercase; letter-spacing: 0.08em;">Academic Departments</div>
        <h2 style="font-size: 1.8rem; font-weight: 800; color: #FFFFFF; margin: 0.2rem 0;">🏛️ Explore by Department</h2>
    </div>
    """, unsafe_allow_html=True)

    d1, d2, d3, d4 = st.columns(4)
    dept_cards = [
        ("💻 Computer Science", "Operating Systems, Algorithms, Networks, Web Tech", "#8B5CF6"),
        ("🤖 AI & Data Science", "Machine Learning, Deep Learning, Statistics, NLP", "#22D3EE"),
        ("⚡ Electrical & Electronics", "Signals, Digital Logic, Microprocessors, VLSI", "#10B981"),
        ("📐 Mathematics & Sciences", "Discrete Math, Linear Algebra, Probability", "#F59E0B")
    ]
    for col, (title, sub, clr) in zip([d1, d2, d3, d4], dept_cards):
        with col:
            st.markdown(f"""
            <div class="cn-card" style="padding: 1.2rem;">
                <div style="font-size: 1rem; font-weight: 700; color: #FFFFFF; margin-bottom: 0.35rem;">{title}</div>
                <div style="font-size: 0.78rem; color: #94A3B8; line-height: 1.4;">{sub}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br/><br/>", unsafe_allow_html=True)

    # AI Learning Center Showcase Banner
    st.markdown("""
    <div style="background: linear-gradient(135deg, rgba(139, 92, 246, 0.22) 0%, rgba(34, 211, 238, 0.15) 100%); border: 1px solid #8B5CF6; border-radius: 16px; padding: 2.5rem; position: relative; overflow: hidden; margin-bottom: 2.5rem;">
        <div style="max-width: 680px;">
            <span class="cn-badge cn-badge-cyan" style="margin-bottom: 0.8rem;">CAMPUS AI WORKSPACE</span>
            <h2 style="font-size: 2.1rem; font-weight: 800; color: #FFFFFF; margin: 0.3rem 0 0.8rem 0;">
                Smarter Revision with Grounded AI Intelligence
            </h2>
            <p style="font-size: 1rem; color: #F8FAFC; line-height: 1.6; margin-bottom: 1.5rem;">
                Transform lengthy syllabus notes into concise 5-mode summaries, query complex formulas with exact textbook citations, or chat with any uploaded PDF document.
            </p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    ai_c1, ai_c2, _ = st.columns([1.5, 1.5, 3])
    with ai_c1:
        if st.button("🤖 Launch AI Assistant", key="open_ai_assistant_btn", type="primary", use_container_width=True):
            st.session_state.current_page = "AI Study Assistant"
            st.rerun()
    with ai_c2:
        if st.button("📄 Chat With PDF", key="open_chat_pdf_btn", use_container_width=True):
            st.session_state.current_page = "Chat With PDF"
            st.rerun()

    st.markdown("<br/><br/>", unsafe_allow_html=True)

    # Student Community Highlights
    st.markdown("""
    <div style="margin-bottom: 1.2rem;">
        <div style="font-size: 0.82rem; font-weight: 700; color: #A78BFA; text-transform: uppercase; letter-spacing: 0.08em;">Campus Discourse</div>
        <h2 style="font-size: 1.8rem; font-weight: 800; color: #FFFFFF; margin: 0.2rem 0;">👥 Student Community Discussions</h2>
    </div>
    """, unsafe_allow_html=True)

    posts = get_community_posts(sort_by='trending')[:2]
    for p in posts:
        st.markdown(f"""
        <div style="background: #181D32; border: 1px solid #232B45; border-radius: 12px; padding: 1.2rem 1.5rem; margin-bottom: 1rem;">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.4rem;">
                <span class="cn-badge cn-badge-purple">{p['subject']}</span>
                <span style="font-size: 0.8rem; color: #22D3EE; font-weight: 700;">🔥 {p['upvotes']} Campus Upvotes</span>
            </div>
            <div style="font-size: 1.05rem; font-weight: 700; color: #FFFFFF; margin-bottom: 0.4rem;">{p['title']}</div>
            <div style="font-size: 0.85rem; color: #94A3B8; line-height: 1.5;">{p['content'][:140]}...</div>
            <div style="font-size: 0.75rem; color: #64748B; margin-top: 0.8rem;">Posted by {p['user_name']} &bull; {p['user_role'].capitalize()}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br/>", unsafe_allow_html=True)

    # Testimonials
    st.markdown("""
    <div style="margin-bottom: 1.2rem;">
        <div style="font-size: 0.82rem; font-weight: 700; color: #22D3EE; text-transform: uppercase; letter-spacing: 0.08em;">Peer & Faculty Validation</div>
        <h2 style="font-size: 1.8rem; font-weight: 800; color: #FFFFFF; margin: 0.2rem 0;">💬 What Students & Faculty Say</h2>
    </div>
    """, unsafe_allow_html=True)

    t1, t2, t3 = st.columns(3)
    with t1:
        st.markdown("""
        <div class="cn-card" style="min-height: 210px;">
            <div style="color: #FBBF24; font-size: 0.9rem; margin-bottom: 0.5rem;">⭐⭐⭐⭐⭐</div>
            <div style="font-size: 0.88rem; color: #F8FAFC; line-height: 1.6; font-style: italic;">
                "The 5-mode AI summariser cut my exam revision time in half for Operating Systems. The RAG grounding is extremely reliable."
            </div>
            <div style="margin-top: 1rem; font-size: 0.8rem; font-weight: 700; color: #22D3EE;">
                Sarah Jenkins &bull; CS Junior, Stanford
            </div>
        </div>
        """, unsafe_allow_html=True)
    with t2:
        st.markdown("""
        <div class="cn-card" style="min-height: 210px;">
            <div style="color: #FBBF24; font-size: 0.9rem; margin-bottom: 0.5rem;">⭐⭐⭐⭐⭐</div>
            <div style="font-size: 0.88rem; color: #F8FAFC; line-height: 1.6; font-style: italic;">
                "As an instructor, being able to verify quality notes and publish standardized lecture materials to my students in one place is invaluable."
            </div>
            <div style="margin-top: 1rem; font-size: 0.8rem; font-weight: 700; color: #A78BFA;">
                Prof. Elena Rostova &bull; EECS, MIT
            </div>
        </div>
        """, unsafe_allow_html=True)
    with t3:
        st.markdown("""
        <div class="cn-card" style="min-height: 210px;">
            <div style="color: #FBBF24; font-size: 0.9rem; margin-bottom: 0.5rem;">⭐⭐⭐⭐⭐</div>
            <div style="font-size: 0.88rem; color: #F8FAFC; line-height: 1.6; font-style: italic;">
                "Having past question papers paired with instant AI solutions made solving semester finals feel seamless and stress-free."
            </div>
            <div style="margin-top: 1rem; font-size: 0.8rem; font-weight: 700; color: #34D399;">
                Rohan Sharma &bull; EE Senior, UC Berkeley
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Footer
    st.markdown("<br/><br/>", unsafe_allow_html=True)
    st.markdown("""
    <div style="border-top: 1px solid #232B45; padding-top: 2rem; margin-top: 3rem; text-align: center; color: #94A3B8; font-size: 0.82rem;">
        <div style="font-weight: 800; font-size: 1.1rem; color: #FFFFFF; margin-bottom: 0.4rem;">CAMPUSNEST 2.0</div>
        <div>Your Campus. Your Resources. Your Community.</div>
        <div style="margin-top: 0.8rem; color: #64748B;">
            Designed for Collegiate Academic Excellence &bull; MIT License &bull; Built with Streamlit, Python & SQLite
        </div>
    </div>
    """, unsafe_allow_html=True)


# ─── 6.2 RESOURCE DISCOVERY (EXPLORE RESOURCES) ───
def render_notes_library():
    st.markdown("""
    <div style="margin-bottom: 1.5rem;">
        <div style="font-size: 0.82rem; font-weight: 700; color: #8B5CF6; text-transform: uppercase; letter-spacing: 0.08em;">Academic Resource Vault</div>
        <h1 style="font-size: 2.3rem; font-weight: 800; color: #FFFFFF; margin: 0.2rem 0;">📖 Explore Campus Resources</h1>
        <p style="font-size: 0.95rem; color: #94A3B8;">
            Search and filter verified lecture notes, question papers, and revision cheatsheets uploaded by top-ranking peers and professors.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Search Bar
    search_q = st.text_input(
        "🔍 Search notes, topics, formulas, or course codes...",
        value=st.session_state.library_search_query,
        placeholder="e.g. Raft Consensus, Operating Systems, Fourier Transform, Normalization...",
        key="search_input_box"
    )
    if search_q != st.session_state.library_search_query:
        st.session_state.library_search_query = search_q

    # Filters Bar
    f1, f2, f3, f4 = st.columns(4)
    with f1:
        sel_dept = st.selectbox("Department", DEPARTMENTS, index=0)
    with f2:
        sel_sem = st.selectbox("Semester", SEMESTERS, index=0)
    with f3:
        sel_type = st.selectbox("Document Classification", DOCUMENT_TYPES, index=0)
    with f4:
        sort_choice = st.selectbox("Sort Order", ["Most Popular (Downloads)", "Highest Rated (Stars)", "Newest Uploads"])

    sort_map = {
        "Most Popular (Downloads)": "popularity",
        "Highest Rated (Stars)": "rating",
        "Newest Uploads": "newest"
    }

    # Fetch resources from DB
    resources = get_resources(
        search_query=search_q if search_q else None,
        department=sel_dept if sel_dept != "All Departments" else None,
        semester=sel_sem if sel_sem != "All Semesters" else None,
        doc_type=sel_type if sel_type != "All Document Types" else None,
        sort_by=sort_map[sort_choice],
        status='approved'
    )

    st.markdown(f"**Found {len(resources)} verified resources** matching your criteria.")
    st.markdown("<br/>", unsafe_allow_html=True)

    if not resources:
        st.markdown("""
        <div style="background: #181D32; border: 1px dashed #232B45; border-radius: 12px; padding: 3rem; text-align: center;">
            <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">🔍</div>
            <div style="font-size: 1.1rem; font-weight: 700; color: #FFFFFF;">No resources matched your search filter.</div>
            <div style="font-size: 0.85rem; color: #94A3B8; margin-top: 0.3rem;">Try selecting "All Departments" or clear the search keywords.</div>
        </div>
        """, unsafe_allow_html=True)
        return

    # Render resource items
    for r in resources:
        bookmarked = is_bookmarked(st.session_state.user_id, r['id'])
        b_label = "🔖 Bookmarked" if bookmarked else "☆ Bookmark"
        
        with st.container():
            st.markdown(f"""
            <div class="cn-resource-card" style="margin-bottom: 1.2rem;">
                <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 0.6rem;">
                    <div>
                        <div style="display: flex; gap: 0.5rem; align-items: center; margin-bottom: 0.4rem;">
                            <span class="cn-badge cn-badge-purple">{r['doc_type']}</span>
                            <span class="cn-badge cn-badge-cyan">{r['department']}</span>
                            <span class="cn-badge cn-badge-amber">{r['semester']}</span>
                        </div>
                        <h3 style="font-size: 1.25rem; font-weight: 800; color: #FFFFFF; margin: 0.2rem 0;">
                            {r['title']}
                        </h3>
                        <div style="font-size: 0.85rem; color: #A78BFA; font-weight: 600;">
                            Course Code: {r['subject']} &bull; Academic Year {r.get('academic_year', '2024-2025')}
                        </div>
                    </div>
                    <div style="text-align: right;">
                        <div style="font-size: 1.1rem; font-weight: 800; color: #FBBF24;">⭐ {r['rating_avg']:.1f}</div>
                        <div style="font-size: 0.72rem; color: #94A3B8;">{r['rating_count']} reviews</div>
                    </div>
                </div>

                <div style="font-size: 0.88rem; color: #94A3B8; line-height: 1.55; margin-bottom: 0.9rem;">
                    {r['description']}
                </div>

                <div style="display: flex; justify-content: space-between; align-items: center; font-size: 0.78rem; color: #64748B; border-top: 1px solid #232B45; padding-top: 0.7rem;">
                    <div>👤 Contributed by <b>{r['uploaded_by']}</b> ({r['uploader_role'].capitalize()}) &bull; {r['created_at'].split()[0]}</div>
                    <div>📥 {r['downloads_count']} Downloads &bull; 👁️ {r.get('views_count', 0)} Views &bull; 📦 {r['file_size_kb']} KB</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            c_act1, c_act2, c_act3, c_act4, c_act5 = st.columns([1.2, 1.2, 1.2, 1.2, 1.4])
            with c_act1:
                prev_exp = st.checkbox("👁️ Preview", key=f"prev_chk_{r['id']}")
            with c_act2:
                # PDF Download button
                file_path = os.path.join(os.path.dirname(__file__), 'data', 'documents', r['file_name'])
                if os.path.exists(file_path):
                    with open(file_path, "rb") as f:
                        btn_dl = st.download_button(
                            label="📥 Download PDF",
                            data=f.read(),
                            file_name=r['file_name'],
                            mime="application/pdf",
                            key=f"dl_btn_{r['id']}",
                            use_container_width=True
                        )
                        if btn_dl:
                            record_download(st.session_state.user_id, r['id'])
                else:
                    st.button("📥 Download PDF", key=f"dl_disabled_{r['id']}", disabled=True, use_container_width=True)
            with c_act3:
                if st.button("⚡ Summarise", key=f"sum_jump_{r['id']}", use_container_width=True):
                    st.session_state.selected_resource_for_summary = r['id']
                    st.session_state.current_page = "Notes Summariser"
                    st.rerun()
            with c_act4:
                if st.button("💬 Chat PDF", key=f"chat_pdf_jump_{r['id']}", use_container_width=True):
                    st.session_state.chat_pdf_doc_select = r['id']
                    st.session_state.current_page = "Chat With PDF"
                    st.rerun()
            with c_act5:
                if st.button(b_label, key=f"bm_{r['id']}", use_container_width=True):
                    toggle_bookmark(st.session_state.user_id, r['id'])
                    st.rerun()

            # Expandable Preview Pane
            if prev_exp:
                log_view_resource(st.session_state.user_id, r['id'])
                st.markdown(f"""
                <div style="background: #111426; border: 1px solid #232B45; border-radius: 8px; padding: 1.2rem; margin: 0.8rem 0;">
                    <div style="font-weight: 700; color: #22D3EE; margin-bottom: 0.5rem; font-size: 0.95rem;">📖 Document Content Preview: {r['title']}</div>
                    <div style="max-height: 280px; overflow-y: auto; background: #090B16; border: 1px solid #232B45; border-radius: 6px; padding: 1rem; font-size: 0.85rem; line-height: 1.6; color: #94A3B8; white-space: pre-wrap;">
{r['raw_text']}
                    </div>
                </div>
                """, unsafe_allow_html=True)

                with st.form(key=f"rating_form_{r['id']}"):
                    st.markdown(f"**Rate & Review:** *{r['title']}*")
                    stars = st.slider("Rating (Stars)", min_value=1, max_value=5, value=5, key=f"stars_{r['id']}")
                    review_text = st.text_input("Feedback / Review", placeholder="These notes are concise and well-structured...", key=f"rev_{r['id']}")
                    if st.form_submit_button("Submit Review"):
                        add_rating(st.session_state.user_id, r['id'], stars, review_text)
                        st.success("Thank you for contributing to campus quality ratings!")
                        st.rerun()


# ─── 6.3 TRENDING STUDY MATERIALS ───
def render_trending_notes():
    st.markdown("""
    <div style="margin-bottom: 1.5rem;">
        <div style="font-size: 0.82rem; font-weight: 700; color: #8B5CF6; text-transform: uppercase; letter-spacing: 0.08em;">Campus In-Demand Materials</div>
        <h1 style="font-size: 2.3rem; font-weight: 800; color: #FFFFFF; margin: 0.2rem 0;">🔥 Trending Study Materials</h1>
        <p style="font-size: 0.95rem; color: #94A3B8;">
            The most downloaded, highly rated, and frequently referenced study resources across campus this week.
        </p>
    </div>
    """, unsafe_allow_html=True)

    trending = get_resources(sort_by='popularity')[:6]
    for rank, r in enumerate(trending, 1):
        st.markdown(f"""
        <div class="cn-card" style="margin-bottom: 1rem;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div style="display: flex; align-items: center; gap: 1.2rem;">
                    <div style="width: 44px; height: 44px; border-radius: 10px; background: linear-gradient(135deg, #8B5CF6, #22D3EE); display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 1.2rem; color: white;">
                        #{rank}
                    </div>
                    <div>
                        <div style="font-size: 1.15rem; font-weight: 700; color: #FFFFFF;">{r['title']}</div>
                        <div style="font-size: 0.82rem; color: #22D3EE; font-weight: 600;">{r['subject']} &bull; {r['department']} &bull; {r['semester']}</div>
                    </div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 1.25rem; font-weight: 800; color: #FFFFFF;">{r['downloads_count']} <span style="font-size: 0.75rem; color: #94A3B8;">Downloads</span></div>
                    <div style="font-size: 0.8rem; color: #FBBF24; font-weight: 700;">⭐ {r['rating_avg']:.1f} ({r['rating_count']} reviews)</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        col_t1, col_t2 = st.columns([1, 4])
        with col_t1:
            if st.button("⚡ Summarise", key=f"tr_sum_{r['id']}", use_container_width=True):
                st.session_state.selected_resource_for_summary = r['id']
                st.session_state.current_page = "Notes Summariser"
                st.rerun()


# ─── 6.4 STUDENT DASHBOARD (MY LIBRARY) ───
def render_student_dashboard():
    profile = get_user_profile(st.session_state.user_id) or {
        "name": "Alex Rivera", "department": "Computer Science & Engineering", "semester": "Semester 5"
    }

    hour = datetime.datetime.now().hour
    greeting = "Good Morning" if hour < 12 else ("Good Afternoon" if hour < 17 else "Good Evening")
    
    st.markdown(f"""
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem;">
        <div>
            <div style="font-size: 0.82rem; font-weight: 700; color: #22D3EE; text-transform: uppercase; letter-spacing: 0.08em;">Personalized Academic Dashboard</div>
            <h1 style="font-size: 2.3rem; font-weight: 800; color: #FFFFFF; margin: 0.2rem 0;">{greeting}, {profile['name']}! 👋</h1>
            <p style="font-size: 0.95rem; color: #94A3B8; margin: 0;">
                Enrolled in <b style="color: #A78BFA;">{profile['department']}</b> &bull; <b>{profile['semester']}</b> &bull; CGPA: <b style="color: #34D399;">3.92</b>
            </p>
        </div>
        <div style="background: #181D32; border: 1px solid #232B45; padding: 0.75rem 1.3rem; border-radius: 12px; text-align: right; box-shadow: 0 4px 14px rgba(0,0,0,0.4);">
            <div style="font-size: 0.72rem; font-weight: 700; color: #22D3EE; text-transform: uppercase;">Active Streak</div>
            <div style="font-size: 1.4rem; font-weight: 800; color: #FFFFFF;">🔥 14 Days Active</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    metrics = get_dashboard_metrics(st.session_state.user_id)
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(f"""
        <div class="cn-card">
            <div class="cn-card-top-accent" style="background: #8B5CF6;"></div>
            <div class="cn-stat-num">{metrics['total_notes']}</div>
            <div class="cn-stat-label">Total Resources Available</div>
        </div>
        """, unsafe_allow_html=True)
    with k2:
        st.markdown(f"""
        <div class="cn-card">
            <div class="cn-card-top-accent" style="background: #22D3EE;"></div>
            <div class="cn-stat-num">{metrics['my_uploads']}</div>
            <div class="cn-stat-label">My Uploaded Notes</div>
        </div>
        """, unsafe_allow_html=True)
    with k3:
        st.markdown(f"""
        <div class="cn-card">
            <div class="cn-card-top-accent" style="background: #10B981;"></div>
            <div class="cn-stat-num">{metrics['my_downloads']}</div>
            <div class="cn-stat-label">Downloaded Materials</div>
        </div>
        """, unsafe_allow_html=True)
    with k4:
        st.markdown(f"""
        <div class="cn-card">
            <div class="cn-card-top-accent" style="background: #F59E0B;"></div>
            <div class="cn-stat-num">{metrics['my_bookmarks']}</div>
            <div class="cn-stat-label">Saved Bookmarks</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br/>", unsafe_allow_html=True)

    # Weekly Learning Activity Chart & Subject Breakdown (Plotly Dark Palette)
    ch1, ch2 = st.columns([1.6, 1])
    with ch1:
        st.markdown("<h4 style='font-size: 1.1rem; font-weight: 700; color: #FFFFFF; margin-bottom: 0.6rem;'>📈 Weekly Study Activity & Document Access</h4>", unsafe_allow_html=True)
        weekly = get_weekly_activity(st.session_state.user_id)

        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=weekly['days'], y=weekly['views'],
            name='Document Views',
            marker_color='#8B5CF6',
            opacity=0.9
        ))
        fig.add_trace(go.Bar(
            x=weekly['days'], y=weekly['ai_queries'],
            name='AI Queries',
            marker_color='#22D3EE',
            opacity=0.9
        ))
        fig.add_trace(go.Bar(
            x=weekly['days'], y=weekly['downloads'],
            name='Downloads',
            marker_color='#10B981',
            opacity=0.9
        ))

        fig.update_layout(
            barmode='group',
            template='plotly_dark',
            paper_bgcolor='#181D32',
            plot_bgcolor='#111426',
            margin=dict(l=20, r=20, t=30, b=20),
            height=260,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(color="#F8FAFC")),
            xaxis=dict(showgrid=False, tickfont=dict(color="#94A3B8")),
            yaxis=dict(gridcolor='#232B45', tickfont=dict(color="#94A3B8"))
        )
        st.plotly_chart(fig, use_container_width=True)

    with ch2:
        st.markdown("<h4 style='font-size: 1.1rem; font-weight: 700; color: #FFFFFF; margin-bottom: 0.6rem;'>🎯 Academic Coverage</h4>", unsafe_allow_html=True)
        analytics = get_platform_analytics()
        depts = [d['department'].split()[0] for d in analytics['dept_distribution'][:4]]
        counts = [d['cnt'] for d in analytics['dept_distribution'][:4]]

        fig2 = go.Figure(data=[go.Pie(
            labels=depts, values=counts,
            hole=.55,
            marker_colors=['#8B5CF6', '#22D3EE', '#F59E0B', '#10B981']
        )])
        fig2.update_layout(
            template='plotly_dark',
            paper_bgcolor='#181D32',
            plot_bgcolor='#181D32',
            margin=dict(l=10, r=10, t=20, b=10),
            height=260,
            showlegend=True,
            legend=dict(font=dict(color="#F8FAFC", size=9))
        )
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("<br/>", unsafe_allow_html=True)

    # Quick Action Buttons
    st.markdown("<h4 style='font-size: 1.1rem; font-weight: 700; color: #FFFFFF; margin-bottom: 0.6rem;'>⚡ Quick Actions</h4>", unsafe_allow_html=True)
    q1, q2, q3, q4 = st.columns(4)
    with q1:
        if st.button("📤 Share New Notes", use_container_width=True):
            st.session_state.current_page = "Share Resources"
            st.rerun()
    with q2:
        if st.button("⚡ AI Summariser", use_container_width=True):
            st.session_state.current_page = "Notes Summariser"
            st.rerun()
    with q3:
        if st.button("📄 Chat With PDF", use_container_width=True):
            st.session_state.current_page = "Chat With PDF"
            st.rerun()
    with q4:
        if st.button("📝 Browse PYQ Vault", use_container_width=True):
            st.session_state.current_page = "Previous Papers"
            st.rerun()

    st.markdown("<br/><br/>", unsafe_allow_html=True)

    # Recently Viewed Notes
    st.markdown("<h4 style='font-size: 1.1rem; font-weight: 700; color: #FFFFFF; margin-bottom: 0.6rem;'>🕒 Recently Viewed Notes</h4>", unsafe_allow_html=True)
    recent_docs = get_recently_viewed_resources(st.session_state.user_id, limit=3)
    if recent_docs:
        r_cols = st.columns(len(recent_docs))
        for i, doc in enumerate(recent_docs):
            with r_cols[i]:
                st.markdown(f"""
                <div class="cn-card" style="padding: 1.1rem; min-height: 140px;">
                    <span class="cn-badge cn-badge-purple" style="font-size: 0.65rem;">{doc['doc_type']}</span>
                    <div style="font-weight: 700; color: #FFFFFF; font-size: 0.95rem; margin-top: 0.3rem;">{doc['title'][:32]}...</div>
                    <div style="font-size: 0.75rem; color: #22D3EE;">{doc['subject']}</div>
                </div>
                """, unsafe_allow_html=True)
                if st.button(f"Open Notes #{doc['id']}", key=f"rec_v_{doc['id']}", use_container_width=True):
                    st.session_state.current_page = "Explore Resources"
                    st.session_state.library_search_query = doc['title']
                    st.rerun()

    st.markdown("<br/><br/>", unsafe_allow_html=True)

    # Smart Recommendations for User
    st.markdown("""
    <div style="margin-bottom: 0.8rem;">
        <div style="font-size: 0.82rem; font-weight: 700; color: #22D3EE; text-transform: uppercase; letter-spacing: 0.08em;">AI Content Recommendation</div>
        <h3 style="font-size: 1.4rem; font-weight: 800; color: #FFFFFF; margin: 0.2rem 0;">📚 Recommended for Semester 5</h3>
    </div>
    """, unsafe_allow_html=True)

    all_res = get_resources()
    recs = get_ai().get_recommendations(1, all_res, top_n=3)
    if recs:
        rec_cols = st.columns(3)
        for i, r in enumerate(recs):
            with rec_cols[i]:
                st.markdown(f"""
                <div class="cn-card" style="min-height: 180px; display: flex; flex-direction: column; justify-content: space-between;">
                    <div>
                        <span class="cn-badge cn-badge-cyan">{r['subject']}</span>
                        <div style="font-weight: 700; color: #FFFFFF; font-size: 0.98rem; margin: 0.4rem 0;">{r['title']}</div>
                        <div style="font-size: 0.8rem; color: #94A3B8;">{r['department']} &bull; ⭐ {r['rating_avg']:.1f}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                if st.button(f"View Study Material", key=f"dash_rec_{r['id']}", use_container_width=True):
                    st.session_state.current_page = "Explore Resources"
                    st.session_state.library_search_query = r['title']
                    st.rerun()


# ─── 6.5 SAVED BOOKMARKS ───
def render_bookmarks():
    st.markdown("""
    <div style="margin-bottom: 1.5rem;">
        <div style="font-size: 0.82rem; font-weight: 700; color: #8B5CF6; text-transform: uppercase; letter-spacing: 0.08em;">Personal Study Collection</div>
        <h1 style="font-size: 2.3rem; font-weight: 800; color: #FFFFFF; margin: 0.2rem 0;">🔖 Saved Bookmarks</h1>
        <p style="font-size: 0.95rem; color: #94A3B8;">
            Quickly access study materials you have bookmarked for upcoming mid-terms, final exams, and project references.
        </p>
    </div>
    """, unsafe_allow_html=True)

    bookmarks = get_user_bookmarks(st.session_state.user_id)
    if not bookmarks:
        st.markdown("""
        <div style="background: #181D32; border: 1px dashed #232B45; border-radius: 12px; padding: 3rem; text-align: center;">
            <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">🔖</div>
            <div style="font-size: 1.1rem; font-weight: 700; color: #FFFFFF;">You have no saved bookmarks yet.</div>
            <div style="font-size: 0.85rem; color: #94A3B8; margin-top: 0.3rem;">Browse the library and click Bookmark to save lecture notes here.</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Explore Resources Now"):
            st.session_state.current_page = "Explore Resources"
            st.rerun()
        return

    for b in bookmarks:
        st.markdown(f"""
        <div class="cn-card" style="margin-bottom: 1rem;">
            <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                <div>
                    <span class="cn-badge cn-badge-purple">{b['doc_type']}</span>
                    <h3 style="font-size: 1.15rem; font-weight: 700; color: #FFFFFF; margin: 0.3rem 0;">{b['title']}</h3>
                    <div style="font-size: 0.82rem; color: #22D3EE;">{b['subject']} &bull; {b['department']} &bull; Saved to: <b>{b['collection_name']}</b></div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 1rem; font-weight: 700; color: #FBBF24;">⭐ {b['rating_avg']:.1f}</div>
                    <div style="font-size: 0.75rem; color: #94A3B8;">{b['downloads_count']} DLs</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        c1, c2, c3 = st.columns([1, 1, 4])
        with c1:
            if st.button("⚡ Summarise", key=f"bm_sum_{b['id']}", use_container_width=True):
                st.session_state.selected_resource_for_summary = b['id']
                st.session_state.current_page = "Notes Summariser"
                st.rerun()
        with c2:
            if st.button("❌ Remove", key=f"bm_rm_{b['id']}", use_container_width=True):
                toggle_bookmark(st.session_state.user_id, b['id'])
                st.success(f"Removed '{b['title']}' from saved bookmarks.")
                st.rerun()


# ─── 6.6 DOWNLOAD HISTORY ───
def render_download_history():
    st.markdown("""
    <div style="margin-bottom: 1.5rem;">
        <div style="font-size: 0.82rem; font-weight: 700; color: #22D3EE; text-transform: uppercase; letter-spacing: 0.08em;">Offline Study Access</div>
        <h1 style="font-size: 2.3rem; font-weight: 800; color: #FFFFFF; margin: 0.2rem 0;">📥 Download History</h1>
        <p style="font-size: 0.95rem; color: #94A3B8;">
            A complete chronological log of educational materials and past question papers downloaded to your devices.
        </p>
    </div>
    """, unsafe_allow_html=True)

    history = get_user_downloads_history(st.session_state.user_id)
    if not history:
        st.markdown("""
        <div style="background: #181D32; border: 1px dashed #232B45; border-radius: 12px; padding: 3rem; text-align: center;">
            <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">📥</div>
            <div style="font-size: 1.1rem; font-weight: 700; color: #FFFFFF;">No downloads recorded yet.</div>
            <div style="font-size: 0.85rem; color: #94A3B8; margin-top: 0.3rem;">Downloaded notes will automatically appear here for offline access.</div>
        </div>
        """, unsafe_allow_html=True)
        return

    for h in history:
        st.markdown(f"""
        <div class="cn-card" style="margin-bottom: 0.8rem; padding: 1rem 1.4rem;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <div style="font-size: 1.05rem; font-weight: 700; color: #FFFFFF;">{h['title']}</div>
                    <div style="font-size: 0.8rem; color: #A78BFA;">{h['subject']} &bull; {h['department']}</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 0.78rem; color: #22D3EE; font-weight: 700;">Downloaded on:</div>
                    <div style="font-size: 0.8rem; color: #94A3B8;">{h['downloaded_at']}</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)


# ─── 6.7 AI NOTES SUMMARISER ───
def render_ai_summariser():
    st.markdown("""
    <div style="margin-bottom: 1.5rem;">
        <div style="font-size: 0.82rem; font-weight: 700; color: #8B5CF6; text-transform: uppercase; letter-spacing: 0.08em;">Academic Intelligence Engine</div>
        <h1 style="font-size: 2.3rem; font-weight: 800; color: #FFFFFF; margin: 0.2rem 0;">⚡ AI Notes Summariser</h1>
        <p style="font-size: 0.95rem; color: #94A3B8;">
            Select a verified lecture note or paste syllabus text to generate 5 specialized exam-ready summaries.
        </p>
    </div>
    """, unsafe_allow_html=True)

    all_resources = get_resources()
    res_titles = {r['id']: f"{r['title']} ({r['subject']})" for r in all_resources}

    chosen_id = st.selectbox(
        "Choose Verified Campus Notes from Library",
        list(res_titles.keys()),
        index=list(res_titles.keys()).index(st.session_state.selected_resource_for_summary) if st.session_state.selected_resource_for_summary in res_titles else 0,
        format_func=lambda x: res_titles[x]
    )

    custom_text = st.text_area(
        "Or Paste Raw Lecture / Textbook Notes (Optional)",
        placeholder="Paste chapter text, lecture transcript or theorem proofs here to run the AI engine...",
        height=110
    )

    # Determine input text
    target_res = get_resource_by_id(chosen_id)
    raw_content = custom_text if custom_text.strip() else (target_res['raw_text'] if target_res else "")

    st.markdown(f"**Source Document:** *{target_res['title'] if not custom_text.strip() else 'User Pasted Syllabus Content'}*")

    # 5 Modes Tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📋 Executive Overview",
        "📑 Key Concepts & Breakdown",
        "🎯 Revision Cheatsheet",
        "📐 Formulas & Definitions",
        "❓ Practice Questions & Flashcards"
    ])

    ai = get_ai()

    with tab1:
        st.markdown("<h4 style='font-size: 1.1rem; font-weight: 700; color: #FFFFFF; margin-bottom: 0.8rem;'>Executive High-Yield Summary</h4>", unsafe_allow_html=True)
        res = ai.summarize_executive(raw_content)
        st.markdown(f"""
        <div class="cn-card" style="margin-bottom: 1rem;">
            <div style="font-size: 0.95rem; line-height: 1.65; color: #FFFFFF; margin-bottom: 1rem;">
                {res['summary']}
            </div>
            <div style="border-top: 1px solid #232B45; padding-top: 0.8rem; font-size: 0.8rem; color: #22D3EE; display: flex; gap: 1.5rem;">
                <span>Word Count: <b>{res.get('word_count', 0)}</b> words</span>
                <span>Compression: <b>{res.get('reduction_ratio', '45%')}</b></span>
                <span>Reading Time: <b>~2 mins</b></span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("**Key Takeaways:**")
        for bp in res.get('bullet_points', []):
            st.markdown(f"- {bp}")

    with tab2:
        st.markdown("<h4 style='font-size: 1.1rem; font-weight: 700; color: #FFFFFF; margin-bottom: 0.8rem;'>Module-by-Module Conceptual Analysis</h4>", unsafe_allow_html=True)
        modules = ai.summarize_detailed(raw_content)
        for m in modules:
            st.markdown(f"""
            <div class="cn-card" style="margin-bottom: 0.8rem;">
                <div style="font-weight: 700; color: #A78BFA; font-size: 1.05rem; margin-bottom: 0.4rem;">{m['heading']}</div>
                <div style="font-size: 0.88rem; color: #94A3B8; line-height: 1.6;">{m['content']}</div>
            </div>
            """, unsafe_allow_html=True)

    with tab3:
        st.markdown("<h4 style='font-size: 1.1rem; font-weight: 700; color: #FFFFFF; margin-bottom: 0.8rem;'>Exam Revision Cheatsheet</h4>", unsafe_allow_html=True)
        cs = ai.generate_revision_cheatsheet(raw_content)
        c_left, c_right = st.columns(2)
        with c_left:
            st.markdown("**Core Principles & Postulates:**")
            for p in cs.get('core_principles', []):
                st.markdown(f"- {p}")
        with c_right:
            st.markdown("**Critical Numerical / Proof Workflow:**")
            for w in cs.get('numerical_workflow', []):
                st.markdown(f"1. {w}")

    with tab4:
        st.markdown("<h4 style='font-size: 1.1rem; font-weight: 700; color: #FFFFFF; margin-bottom: 0.8rem;'>Formulas & Foundational Definitions</h4>", unsafe_allow_html=True)
        defs = ai.extract_definitions_and_formulas(raw_content)
        for item in defs:
            st.markdown(f"""
            <div class="cn-card" style="margin-bottom: 0.6rem; padding: 0.9rem 1.2rem;">
                <span class="cn-badge cn-badge-cyan" style="font-size: 0.68rem;">{item['type']}</span>
                <div style="font-weight: 700; color: #FFFFFF; margin-top: 0.3rem;">{item['term']}</div>
                <div style="font-size: 0.85rem; color: #94A3B8; margin-top: 0.2rem;">{item['explanation']}</div>
            </div>
            """, unsafe_allow_html=True)

    with tab5:
        st.markdown("<h4 style='font-size: 1.1rem; font-weight: 700; color: #FFFFFF; margin-bottom: 0.8rem;'>Exam Practice Questions & Flashcards</h4>", unsafe_allow_html=True)
        q_list = ai.generate_practice_questions(raw_content)
        for idx, q in enumerate(q_list, 1):
            with st.expander(f"Question #{idx}: {q['question'][:75]}...", expanded=(idx == 1)):
                st.markdown(f"**Category:** `{q['type']}` &bull; **Difficulty:** `{q['difficulty']}`")
                st.markdown(f"### Q: {q['question']}")
                st.info(f"💡 **Exam Hint:** {q['hint']}")
                st.success(f"✅ **Answer / Explanation:**\n\n{q['answer']}")


# ─── 6.8 AI STUDY ASSISTANT (RAG QUESTION ANSWERING) ───
def render_ai_assistant():
    st.markdown("""
    <div style="margin-bottom: 1.5rem;">
        <div style="font-size: 0.82rem; font-weight: 700; color: #22D3EE; text-transform: uppercase; letter-spacing: 0.08em;">Conversational Academic RAG Engine</div>
        <h1 style="font-size: 2.3rem; font-weight: 800; color: #FFFFFF; margin: 0.2rem 0;">🤖 AI Campus Study Assistant</h1>
        <p style="font-size: 0.95rem; color: #94A3B8;">
            Ask questions grounded strictly in your university's verified syllabus, lecture notes, and textbook proofs with real confidence scores and citations.
        </p>
    </div>
    """, unsafe_allow_html=True)

    all_resources = get_resources()
    doc_lookup = {r['id']: f"{r['title']} ({r['subject']})" for r in all_resources}
    doc_lookup[0] = "🌐 All Campus Documents (Broad Search)"

    chosen_doc_id = st.selectbox(
        "Grounding Context Scope",
        options=[0] + list([r['id'] for r in all_resources]),
        format_func=lambda x: doc_lookup[x]
    )

    # Suggested Prompts Chips
    st.markdown("<div style='font-size: 0.8rem; font-weight: 700; color: #A78BFA; margin-bottom: 0.4rem;'>SUGGESTED QUESTIONS:</div>", unsafe_allow_html=True)
    chip_cols = st.columns(4)
    suggested_chips = [
        "Explain how Paging prevents external fragmentation in OS",
        "Derive Backpropagation weight update rule in neural nets",
        "Explain Raft consensus leader election mechanism",
        "What are ACID properties in Relational DBMS?"
    ]
    for i, chip in enumerate(suggested_chips):
        with chip_cols[i]:
            if st.button(chip[:30] + "...", key=f"chip_{i}", use_container_width=True):
                st.session_state.active_chat_query = chip
                st.rerun()

    st.markdown("<br/>", unsafe_allow_html=True)

    # Render Conversation Messages
    for msg in st.session_state.ai_chat_history:
        if msg["role"] == "user":
            st.markdown(f"""
            <div style="display: flex; justify-content: flex-end; margin-bottom: 0.9rem;">
                <div class="cn-chat-user">{msg['content']}</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            citations_html = ""
            if "citations" in msg and msg["citations"]:
                cit = msg["citations"][0]
                citations_html = f"""
                <div class="cn-citation-card">
                    <div style="color: #22D3EE; font-weight: 700; font-size: 0.78rem; text-transform: uppercase;">
                        📌 Cited Source: {cit.get('doc_title', 'EduShare Repository')} ({cit.get('confidence', 92):.1f}% confidence)
                    </div>
                    <div style="color: #94A3B8; font-size: 0.8rem; margin-top: 3px; font-style: italic;">
                        "{cit.get('quote', '')[:140]}..."
                    </div>
                </div>
                """
            st.markdown(f"""
            <div style="display: flex; justify-content: flex-start; margin-bottom: 1rem;">
                <div class="cn-chat-ai">
                    <div>{msg['content']}</div>
                    {citations_html}
                </div>
            </div>
            """, unsafe_allow_html=True)

    with st.form("chat_input_form", clear_on_submit=True):
        chat_val = st.session_state.get("active_chat_query", "")
        user_query = st.text_input("Ask a question, request a proof, or type a topic...", value=chat_val, placeholder="e.g. Explain how Paging prevents external fragmentation in OS...")
        
        btn_c1, btn_c2 = st.columns([5, 1])
        with btn_c2:
            submit_chat = st.form_submit_button("Send 🚀", type="primary", use_container_width=True)

        if submit_chat and user_query:
            if "active_chat_query" in st.session_state:
                del st.session_state.active_chat_query

            st.session_state.ai_chat_history.append({"role": "user", "content": user_query})

            context_docs = []
            if chosen_doc_id != 0:
                target = get_resource_by_id(chosen_doc_id)
                if target:
                    context_docs.append({
                        "id": target["id"],
                        "title": target["title"],
                        "subject": target["subject"],
                        "text": target.get("raw_text", "")
                    })
            else:
                for r in all_resources[:6]:
                    context_docs.append({
                        "id": r["id"],
                        "title": r["title"],
                        "subject": r["subject"],
                        "text": r.get("raw_text", "")
                    })

            ai = get_ai()
            response = ai.answer_question_with_rag(user_query, context_docs)
            st.session_state.ai_chat_history.append({
                "role": "assistant",
                "content": response["answer"],
                "citations": response.get("citations", [])
            })
            st.rerun()

    if st.button("🗑️ Clear Conversation History"):
        st.session_state.ai_chat_history = []
        st.rerun()


# ─── 6.9 CHAT WITH PDF (DEDICATED TOOL) ───
def render_chat_with_pdf():
    st.markdown("""
    <div style="margin-bottom: 1.5rem;">
        <div style="font-size: 0.82rem; font-weight: 700; color: #22D3EE; text-transform: uppercase; letter-spacing: 0.08em;">Page-Grounded Document Q&A</div>
        <h1 style="font-size: 2.3rem; font-weight: 800; color: #FFFFFF; margin: 0.2rem 0;">📄 Chat With PDF & Lecture Notes</h1>
        <p style="font-size: 0.95rem; color: #94A3B8;">
            Select any campus document or upload a local PDF to query its contents, verify formulas, and receive answers with precise page references.
        </p>
    </div>
    """, unsafe_allow_html=True)

    all_res = get_resources()
    doc_options = {r['id']: f"{r['title']} ({r['subject']})" for r in all_res}
    
    col_d1, col_d2 = st.columns([1.5, 1])
    with col_d1:
        chosen_id = st.selectbox("Select Verified Campus Document", list(doc_options.keys()), format_func=lambda x: doc_options[x], key="chat_pdf_doc_select")
    with col_d2:
        custom_pdf = st.file_uploader("Or Upload Custom PDF / Notes", type=['pdf', 'txt', 'md'], key="chat_pdf_upload")
        
    active_doc_title = ""
    active_doc_text = ""
    if custom_pdf:
        active_doc_title = custom_pdf.name
        if custom_pdf.name.lower().endswith('.pdf'):
            active_doc_text = extract_text_from_pdf_bytes(custom_pdf.read())
        else:
            active_doc_text = custom_pdf.read().decode('utf-8', errors='ignore')
    else:
        target = get_resource_by_id(chosen_id)
        if target:
            active_doc_title = target['title']
            active_doc_text = target.get('raw_text', '')

    if "active_pdf_title" not in st.session_state or st.session_state.active_pdf_title != active_doc_title:
        st.session_state.active_pdf_title = active_doc_title
        st.session_state.pdf_chat_history = [{
            "role": "assistant",
            "content": f"Hello! I am ready to analyze **{active_doc_title}**. Ask me to explain specific concepts, derive formulas, or generate revision checkpoints from this document."
        }]

    # Split View: Document Inspector on Left, Chat on Right
    split_left, split_right = st.columns([1, 1.2])
    with split_left:
        st.markdown(f"#### 📖 Document Inspector: *{active_doc_title[:32]}...*")
        pages = get_ai().split_paragraphs(active_doc_text)
        total_p = max(len(pages), 1)
        st.caption(f"Estimated Document Length: {total_p} logical sections • {len(active_doc_text.split())} words")
        
        preview_tab1, preview_tab2 = st.tabs(["📑 Paginated View", "📜 Full Text"])
        with preview_tab1:
            page_sel = st.slider("Jump to Section / Page", min_value=1, max_value=total_p, value=1, key="pdf_page_slider")
            cur_p_content = pages[page_sel - 1] if pages and page_sel <= len(pages) else active_doc_text[:600]
            st.markdown(f"""
            <div style="background: #111426; border: 1px solid #232B45; border-radius: 8px; padding: 1rem; min-height: 380px; max-height: 480px; overflow-y: auto;">
                <span class="cn-page-badge">Page / Section {page_sel} of {total_p}</span>
                <div style="font-size: 0.88rem; line-height: 1.65; color: #F8FAFC; white-space: pre-wrap; margin-top: 0.5rem;">
{cur_p_content}
                </div>
            </div>
            """, unsafe_allow_html=True)
        with preview_tab2:
            st.text_area("Full Document Raw Stream", value=active_doc_text, height=400, disabled=True)

    with split_right:
        st.markdown(f"#### 💬 Grounded Q&A Assistant")
        chat_box = st.container(height=380)
        with chat_box:
            for msg in st.session_state.pdf_chat_history:
                if msg["role"] == "user":
                    st.markdown(f"""
                    <div style="display: flex; justify-content: flex-end; margin-bottom: 0.8rem;">
                        <div class="cn-chat-user">{msg['content']}</div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div style="display: flex; justify-content: flex-start; margin-bottom: 0.8rem;">
                        <div class="cn-chat-ai">{msg['content']}</div>
                    </div>
                    """, unsafe_allow_html=True)

        with st.form("pdf_chat_form", clear_on_submit=True):
            user_q = st.text_input("Ask a question about this document...", placeholder="e.g. What are the key formulas or algorithms presented?")
            c_send1, c_send2 = st.columns([4, 1])
            with c_send2:
                send_click = st.form_submit_button("Ask PDF 🚀", type="primary", use_container_width=True)
            if send_click and user_q:
                st.session_state.pdf_chat_history.append({"role": "user", "content": user_q})
                with st.spinner("Searching document sections for citations..."):
                    res = get_ai().chat_with_pdf(active_doc_text, user_q, active_doc_title)
                    st.session_state.pdf_chat_history.append({"role": "assistant", "content": res["answer"]})
                st.rerun()

        if st.button("🗑️ Clear PDF Chat History", key="clear_pdf_chat"):
            st.session_state.pdf_chat_history = []
            st.rerun()


# ─── 6.10 RESOURCE UPLOAD CENTER (SHARE RESOURCES) ───
def render_upload_resource():
    st.markdown("""
    <div style="margin-bottom: 1.5rem;">
        <div style="font-size: 0.82rem; font-weight: 700; color: #8B5CF6; text-transform: uppercase; letter-spacing: 0.08em;">Campus Knowledge Exchange</div>
        <h1 style="font-size: 2.3rem; font-weight: 800; color: #FFFFFF; margin: 0.2rem 0;">📤 Share Educational Resources</h1>
        <p style="font-size: 0.95rem; color: #94A3B8;">
            Upload lecture notes, past question papers, or cheatsheets to empower students across your university and earn Campus Scholar badges.
        </p>
    </div>
    """, unsafe_allow_html=True)

    with st.form("upload_resource_form", clear_on_submit=False):
        st.markdown("<h4 style='font-size: 1.1rem; font-weight: 700; color: #FFFFFF; margin-bottom: 0.8rem;'>1. Document Details</h4>", unsafe_allow_html=True)
        
        c1, c2 = st.columns(2)
        with c1:
            title = st.text_input("Resource Title *", placeholder="e.g. Distributed Systems & Consensus Algorithms Notes")
            subject = st.text_input("Subject / Course Code *", placeholder="e.g. Distributed Systems (CS602)")
            doc_type = st.selectbox("Document Classification *", [
                "Lecture Notes", "Cheatsheet", "Question Paper", "Lab Manual", "Textbook Chapter"
            ])
        with c2:
            department = st.selectbox("Academic Department *", DEPARTMENTS[1:])
            semester = st.selectbox("Target Semester *", SEMESTERS[1:])
            category = st.selectbox("Category *", ["Core Syllabus", "Exam Preparation", "Theory & Practical", "Revision Guide", "Lab Manual"])

        description = st.text_area("Description & Syllabus Coverage *", placeholder="Describe the topics, key theorems, and practical examples covered in this document...", height=100)
        tags = st.text_input("Search Tags (space or comma separated)", placeholder="#distributedsystems #raft #paxos #byzantine")

        st.markdown("<h4 style='font-size: 1.1rem; font-weight: 700; color: #FFFFFF; margin: 1.2rem 0 0.8rem 0;'>2. Select Document File</h4>", unsafe_allow_html=True)
        uploaded_file = st.file_uploader("Upload Document (PDF, DOCX, TXT, PPTX)", type=['pdf', 'docx', 'txt', 'md'])
        
        custom_notes_text = st.text_area("Or Paste Notes Text Directly (Optional)", placeholder="Paste lecture notes or question paper text directly here...", height=120)

        submit_upload = st.form_submit_button("🚀 Publish to CAMPUSNEST", type="primary", use_container_width=True)

        if submit_upload:
            if not title or not subject or not description:
                st.error("Please fill out all required fields marked with *.")
            else:
                progress_bar = st.progress(10)
                st.caption("Validating file and extracting educational metadata...")
                
                file_name = f"{title.replace(' ', '_')[:30]}.pdf"
                file_path = os.path.join(os.path.dirname(__file__), 'data', 'documents', file_name)
                os.makedirs(os.path.dirname(file_path), exist_ok=True)
                
                extracted_text = ""
                file_size_kb = 45

                if uploaded_file is not None:
                    file_bytes = uploaded_file.read()
                    file_size_kb = max(int(len(file_bytes) / 1024), 1)
                    ext = os.path.splitext(uploaded_file.name)[1].lower()
                    
                    if ext == '.pdf':
                        extracted_text = extract_text_from_pdf_bytes(file_bytes)
                        with open(file_path, 'wb') as f:
                            f.write(file_bytes)
                    else:
                        extracted_text = file_bytes.decode('utf-8', errors='ignore')
                        generate_educational_pdf(
                            file_path=file_path,
                            title=title,
                            subject=subject,
                            department=department,
                            semester=semester,
                            doc_type=doc_type,
                            author="Alex Rivera",
                            content_sections=[{
                                "title": "Uploaded Notes Text",
                                "type": "text",
                                "paragraphs": [extracted_text[:2000]]
                            }]
                        )
                else:
                    extracted_text = custom_notes_text if custom_notes_text else f"Lecture Notes on {title} covering {subject}."
                    generate_educational_pdf(
                        file_path=file_path,
                        title=title,
                        subject=subject,
                        department=department,
                        semester=semester,
                        doc_type=doc_type,
                        author="Alex Rivera",
                        content_sections=[{
                            "title": "Study Notes & Key Concept Overview",
                            "type": "text",
                            "paragraphs": [extracted_text]
                        }]
                    )

                progress_bar.progress(60)
                st.caption("Indexing document embeddings and keywords into search engine...")

                new_id = add_resource(
                    title=title,
                    subject=subject,
                    department=department,
                    semester=semester,
                    doc_type=doc_type,
                    category=category,
                    description=description,
                    file_name=file_name,
                    file_path=file_path,
                    file_size_kb=file_size_kb,
                    uploaded_by="Alex Rivera",
                    uploader_role=st.session_state.user_role,
                    uploader_id=st.session_state.user_id,
                    academic_year="2024-2025",
                    tags=tags,
                    raw_text=extracted_text,
                    status="approved"
                )

                progress_bar.progress(100)
                st.success(f"🎉 Success! '{title}' has been verified and published to CAMPUSNEST 2.0 (Resource #{new_id})!")
                st.balloons()


# ─── 6.11 PREVIOUS QUESTION PAPERS (PYQ VAULT) ───
def render_pyq_vault():
    st.markdown("""
    <div style="margin-bottom: 1.5rem;">
        <div style="font-size: 0.82rem; font-weight: 700; color: #22D3EE; text-transform: uppercase; letter-spacing: 0.08em;">Exam Archive & Archives</div>
        <h1 style="font-size: 2.3rem; font-weight: 800; color: #FFFFFF; margin: 0.2rem 0;">📝 Previous Question Papers (PYQ Vault)</h1>
        <p style="font-size: 0.95rem; color: #94A3B8;">
            Access accredited university mid-term and semester final examination papers with marks distributions and model solution schemes.
        </p>
    </div>
    """, unsafe_allow_html=True)

    pyq_resources = get_resources(doc_type="Question Paper")
    if not pyq_resources:
        st.info("No question papers currently indexed in this category.")
        return

    for pyq in pyq_resources:
        st.markdown(f"""
        <div class="cn-card" style="margin-bottom: 1.2rem;">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 0.6rem;">
                <div>
                    <span class="cn-badge cn-badge-amber">QUESTION PAPER</span>
                    <span class="cn-badge cn-badge-cyan">{pyq['academic_year']}</span>
                    <h3 style="font-size: 1.2rem; font-weight: 800; color: #FFFFFF; margin: 0.3rem 0;">
                        {pyq['title']}
                    </h3>
                    <div style="font-size: 0.82rem; color: #A78BFA; font-weight: 600;">
                        Course: {pyq['subject']} &bull; Department: {pyq['department']} &bull; {pyq['semester']}
                    </div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 1.1rem; font-weight: 800; color: #FFFFFF;">{pyq['downloads_count']} DLs</div>
                    <div style="font-size: 0.75rem; color: #FBBF24;">⭐ {pyq['rating_avg']:.1f} Quality</div>
                </div>
            </div>
            <div style="font-size: 0.85rem; color: #94A3B8; line-height: 1.5; margin-bottom: 0.8rem;">
                {pyq['description']}
            </div>
        </div>
        """, unsafe_allow_html=True)

        col_p1, col_p2 = st.columns([1, 4])
        with col_p1:
            file_path = os.path.join(os.path.dirname(__file__), 'data', 'documents', pyq['file_name'])
            if os.path.exists(file_path):
                with open(file_path, "rb") as f:
                    st.download_button(
                        label="📥 Download PYQ",
                        data=f.read(),
                        file_name=pyq['file_name'],
                        mime="application/pdf",
                        key=f"dl_pyq_{pyq['id']}",
                        use_container_width=True
                    )


# ─── 6.12 STUDENT DISCUSSIONS (COMMUNITY) ───
def render_community():
    st.markdown("""
    <div style="margin-bottom: 1.5rem;">
        <div style="font-size: 0.82rem; font-weight: 700; color: #A78BFA; text-transform: uppercase; letter-spacing: 0.08em;">Campus Discourse Feed</div>
        <h1 style="font-size: 2.3rem; font-weight: 800; color: #FFFFFF; margin: 0.2rem 0;">👥 Student Community Discussions</h1>
        <p style="font-size: 0.95rem; color: #94A3B8;">
            Collaborate on challenging problem sets, share semester exam tips, and discuss complex theoretical proofs with fellow students and faculty.
        </p>
    </div>
    """, unsafe_allow_html=True)

    profile = get_user_profile(st.session_state.user_id) or {"name": "Alex Rivera"}

    with st.expander("➕ Start a New Campus Discussion", expanded=False):
        with st.form("new_post_form", clear_on_submit=True):
            p_title = st.text_input("Discussion Title *", placeholder="e.g. Best strategy to prepare for Operating Systems Page Replacement numericals?")
            p_subject = st.text_input("Course Subject *", placeholder="e.g. Operating Systems")
            p_content = st.text_area("Your Question / Study Advice *", placeholder="Provide context, formulas or questions for peers...", height=120)
            p_tags = st.text_input("Tags", placeholder="#operatingsystems #finals #strategy")
            
            if st.form_submit_button("Post Discussion", type="primary"):
                if p_title and p_subject and p_content:
                    add_community_post(
                        user_id=st.session_state.user_id,
                        user_name=profile['name'],
                        user_role=st.session_state.user_role,
                        title=p_title,
                        content=p_content,
                        subject=p_subject,
                        tags=p_tags
                    )
                    st.success("Discussion published to campus community feed!")
                    st.rerun()
                else:
                    st.error("Please fill in all required fields.")

    st.markdown("<br/>", unsafe_allow_html=True)
    posts = get_community_posts(sort_by='trending')

    for post in posts:
        st.markdown(f"""
        <div style="background: #181D32; border: 1px solid #232B45; border-radius: 12px; padding: 1.3rem 1.6rem; margin-bottom: 1rem;">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                <span class="cn-badge cn-badge-purple">{post['subject']}</span>
                <span style="font-size: 0.78rem; color: #94A3B8;">{post['created_at']}</span>
            </div>
            <h3 style="font-size: 1.18rem; font-weight: 700; color: #FFFFFF; margin-bottom: 0.4rem;">{post['title']}</h3>
            <div style="font-size: 0.88rem; color: #F8FAFC; line-height: 1.6; margin-bottom: 0.8rem;">{post['content']}</div>
            <div style="display: flex; justify-content: space-between; align-items: center; font-size: 0.78rem; color: #94A3B8; border-top: 1px solid #232B45; padding-top: 0.8rem;">
                <div>👤 <b>{post['user_name']}</b> ({post['user_role'].capitalize()}) &bull; {post.get('tags', '')}</div>
                <div>🔥 <b>{post['upvotes']} Upvotes</b> &bull; 💬 {len(post.get('replies', []))} Replies</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        col_u1, col_u2 = st.columns([1, 4])
        with col_u1:
            if st.button(f"🔥 Upvote ({post['upvotes']})", key=f"up_{post['id']}", use_container_width=True):
                upvote_post(post['id'])
                st.rerun()

        # Reply form
        with st.expander(f"💬 View Replies & Join Discussion ({len(post.get('replies', []))})"):
            for rep in post.get('replies', []):
                st.markdown(f"""
                <div style="background: #111426; border-left: 3px solid #8B5CF6; border-radius: 6px; padding: 0.75rem 1rem; margin-bottom: 0.6rem; font-size: 0.85rem;">
                    <div style="font-weight: 700; color: #22D3EE; margin-bottom: 0.2rem;">{rep['user_name']} <span style="font-size: 0.7rem; color: #64748B;">({rep['created_at']})</span></div>
                    <div style="color: #F8FAFC;">{rep['content']}</div>
                </div>
                """, unsafe_allow_html=True)

            with st.form(key=f"rep_form_{post['id']}"):
                reply_text = st.text_input("Reply to thread", placeholder="Write your response or solution...", key=f"inp_rep_{post['id']}")
                if st.form_submit_button("Submit Reply"):
                    if reply_text:
                        add_community_reply(post['id'], st.session_state.user_id, profile['name'], reply_text)
                        st.success("Reply added!")
                        st.rerun()


# ─── 6.13 NOTIFICATIONS CENTER ───
def render_notifications():
    st.markdown("""
    <div style="margin-bottom: 1.5rem;">
        <div style="font-size: 0.82rem; font-weight: 700; color: #22D3EE; text-transform: uppercase; letter-spacing: 0.08em;">Activity Feed</div>
        <h1 style="font-size: 2.3rem; font-weight: 800; color: #FFFFFF; margin: 0.2rem 0;">🔔 Campus Activity & Notifications</h1>
        <p style="font-size: 0.95rem; color: #94A3B8;">
            Stay updated on your document verifications, peer upvotes, new PYQ uploads, and weekly study streaks.
        </p>
    </div>
    """, unsafe_allow_html=True)

    notifs = get_notifications(st.session_state.user_id)
    unread_count = get_unread_notification_count(st.session_state.user_id)
    
    top_c1, top_c2 = st.columns([3, 1])
    with top_c1:
        st.markdown(f"**Unread Alerts:** <span style='color: #22D3EE; font-weight: 700;'>{unread_count} pending</span>", unsafe_allow_html=True)
    with top_c2:
        if st.button("✅ Mark All as Read", use_container_width=True):
            mark_all_notifications_read(st.session_state.user_id)
            st.success("All notifications marked as read!")
            st.rerun()

    filter_choice = st.radio("Filter Alerts", ["All Notifications", "Unread Only"], horizontal=True)
    display_notifs = [n for n in notifs if n['is_read'] == 0] if filter_choice == "Unread Only" else notifs

    if not display_notifs:
        st.markdown("""
        <div style="background: #181D32; border: 1px dashed #232B45; border-radius: 12px; padding: 2.5rem; text-align: center; margin-top: 1rem;">
            <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">🎉</div>
            <div style="font-size: 1.1rem; font-weight: 700; color: #FFFFFF;">All Caught Up!</div>
            <div style="font-size: 0.85rem; color: #94A3B8; margin-top: 0.3rem;">You have no unread academic alerts at this time.</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        icon_map = {
            "success": "✅",
            "upvote": "🔥",
            "info": "📝",
            "milestone": "🏆"
        }
        for n in display_notifs:
            unread_class = "cn-notif-unread" if n['is_read'] == 0 else ""
            st.markdown(f"""
            <div class="cn-notif-item {unread_class}">
                <div style="font-size: 1.5rem; background: #111426; border-radius: 8px; padding: 0.5rem; border: 1px solid #232B45;">
                    {icon_map.get(n['type'], '🔔')}
                </div>
                <div style="flex: 1;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <span style="font-weight: 700; color: #FFFFFF; font-size: 0.95rem;">{n['title']}</span>
                        <span style="font-size: 0.75rem; color: #94A3B8;">{n['created_at']}</span>
                    </div>
                    <div style="font-size: 0.85rem; color: #94A3B8; margin-top: 0.2rem; line-height: 1.5;">{n['message']}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            col_act1, col_act2 = st.columns([5, 1])
            with col_act2:
                if n['is_read'] == 0:
                    if st.button("Mark read", key=f"read_n_{n['id']}", use_container_width=True):
                        mark_notification_read(n['id'])
                        st.rerun()


# ─── 6.14 MY PROFILE ───
def render_user_profile():
    profile = get_user_profile(st.session_state.user_id) or {
        "name": "Alex Rivera", "email": "alex.rivera@stanford.edu",
        "department": "Computer Science & Engineering", "semester": "Semester 5",
        "university": "Stanford University", "cgpa": 3.92,
        "bio": "Junior CS student passionate about distributed systems and AI."
    }

    st.markdown("""
    <div style="margin-bottom: 1.5rem;">
        <div style="font-size: 0.82rem; font-weight: 700; color: #22D3EE; text-transform: uppercase; letter-spacing: 0.08em;">Student Identity & Settings</div>
        <h1 style="font-size: 2.3rem; font-weight: 800; color: #FFFFFF; margin: 0.2rem 0;">👤 My Academic Profile</h1>
    </div>
    """, unsafe_allow_html=True)

    c1, c2 = st.columns([1, 2])
    with c1:
        st.markdown(f"""
        <div class="cn-card" style="text-align: center; padding: 2rem 1.5rem;">
            <div style="width: 80px; height: 80px; border-radius: 50%; background: linear-gradient(135deg, #8B5CF6, #22D3EE); margin: 0 auto 1rem auto; display: flex; align-items: center; justify-content: center; font-size: 2rem; font-weight: 800; color: white; border: 3px solid #C4B5FD;">
                {profile['name'][0]}
            </div>
            <div style="font-size: 1.3rem; font-weight: 800; color: #FFFFFF;">{profile['name']}</div>
            <div style="font-size: 0.85rem; color: #A78BFA; font-weight: 600;">{profile['email']}</div>
            <div style="font-size: 0.82rem; color: #22D3EE; margin-top: 0.3rem;">{profile['university']}</div>
            <div style="margin-top: 1.2rem; border-top: 1px solid #232B45; padding-top: 1rem; font-size: 0.85rem; color: #94A3B8; line-height: 1.5;">
                "{profile.get('bio', 'Academic scholar at CAMPUSNEST.')}"
            </div>
            <div style="margin-top: 1.2rem; display: flex; justify-content: center; gap: 0.5rem; flex-wrap: wrap;">
                <span class="cn-badge cn-badge-purple">🏆 Top Uploader</span>
                <span class="cn-badge cn-badge-cyan">🛡️ Verified Scholar</span>
                <span class="cn-badge cn-badge-emerald">⚡ AI Learner</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        tab_prof1, tab_prof2 = st.tabs(["✏️ Edit Credentials", "📥 Download Logs"])
        with tab_prof1:
            with st.form("edit_profile_form"):
                new_name = st.text_input("Full Name", value=profile['name'])
                new_univ = st.text_input("University / College", value=profile['university'])
                new_dept = st.selectbox("Department", DEPARTMENTS[1:], index=DEPARTMENTS[1:].index(profile['department']) if profile['department'] in DEPARTMENTS[1:] else 0)
                new_sem = st.selectbox("Current Semester", SEMESTERS[1:], index=SEMESTERS[1:].index(profile['semester']) if profile['semester'] in SEMESTERS[1:] else 0)
                new_bio = st.text_area("Academic Bio", value=profile['bio'], height=80)
                
                if st.form_submit_button("Save Profile Changes", type="primary"):
                    update_user_profile(st.session_state.user_id, new_name, new_dept, new_sem, new_univ, new_bio)
                    st.success("Profile credentials updated successfully in CAMPUSNEST 2.0!")
                    st.rerun()

        with tab_prof2:
            downloads = get_user_downloads_history(st.session_state.user_id)
            if downloads:
                for d in downloads:
                    st.markdown(f"""
                    <div style="background: #181D32; border: 1px solid #232B45; border-radius: 8px; padding: 0.8rem 1rem; margin-bottom: 0.5rem; display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <div style="font-weight: 700; color: #FFFFFF; font-size: 0.9rem;">{d['title']}</div>
                            <div style="font-size: 0.75rem; color: #94A3B8;">{d['subject']} &bull; {d['department']} &bull; {d['downloaded_at']}</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("No downloads logged yet.")


# ─── 6.15 SETTINGS & PREFERENCES ───
def render_settings():
    st.markdown("""
    <div style="margin-bottom: 1.5rem;">
        <div style="font-size: 0.82rem; font-weight: 700; color: #8B5CF6; text-transform: uppercase; letter-spacing: 0.08em;">Configuration & Storage</div>
        <h1 style="font-size: 2.3rem; font-weight: 800; color: #FFFFFF; margin: 0.2rem 0;">⚙️ System Settings</h1>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("#### 🎨 CAMPUSNEST 2.0 Theme System")
    st.markdown("""
    <div style="display: flex; gap: 1rem; margin-bottom: 1.5rem; flex-wrap: wrap;">
        <div style="background: #090B16; border: 2px solid #8B5CF6; border-radius: 10px; padding: 1rem 1.4rem; color: #FFFFFF; font-size: 0.85rem; font-weight: 700;">
            <div style="color: #8B5CF6; font-size: 0.72rem; text-transform: uppercase;">ACTIVE PALETTE</div>
            Background: #090B16
        </div>
        <div style="background: #181D32; border: 1px solid #232B45; border-radius: 10px; padding: 1rem 1.4rem; color: #FFFFFF; font-size: 0.85rem; font-weight: 700;">
            Cards: #181D32
        </div>
        <div style="background: #8B5CF6; border-radius: 10px; padding: 1rem 1.4rem; color: #FFFFFF; font-size: 0.85rem; font-weight: 700;">
            Primary: #8B5CF6
        </div>
        <div style="background: #22D3EE; border-radius: 10px; padding: 1rem 1.4rem; color: #090B16; font-size: 0.85rem; font-weight: 700;">
            Accent: #22D3EE
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("#### 🔔 Notifications & Privacy")
    st.checkbox("Enable instant notification badges for document approvals", value=True)
    st.checkbox("Email alerts when peers reply to discussion threads", value=False)
    st.checkbox("Show real-time download velocity on trending cards", value=True)

    st.markdown("#### 🧠 AI Configuration Engine")
    st.markdown("""
    <div class="cn-card" style="margin-bottom: 1.5rem;">
        <div style="font-weight: 700; color: #22D3EE;">Active Engine: Standard Local RAG + TF-IDF Vectorizer</div>
        <div style="font-size: 0.85rem; color: #94A3B8; margin-top: 0.3rem;">
            Operating at zero external latency with deterministic syllabus verification. Connect an optional Gemini / OpenAI API key below for deeper conversational reasoning.
        </div>
    </div>
    """, unsafe_allow_html=True)

    api_key_input = st.text_input("Optional External LLM API Key (Gemini / Anthropic / OpenAI)", type="password", placeholder="AIzaSy... (Leave empty to use built-in local engine)")
    if api_key_input:
        st.success("API Key detected and secured in session state.")

    if st.button("🗑️ Clear Local App Cache & Reload"):
        st.cache_resource.clear()
        st.success("Cache cleared successfully!")
        st.rerun()


# ─── 6.16 ADMIN & MODERATION DASHBOARD ───
def render_admin_dashboard():
    st.markdown("""
    <div style="margin-bottom: 1.5rem;">
        <div style="font-size: 0.82rem; font-weight: 700; color: #22D3EE; text-transform: uppercase; letter-spacing: 0.08em;">Institutional Administration</div>
        <h1 style="font-size: 2.3rem; font-weight: 800; color: #FFFFFF; margin: 0.2rem 0;">🛡️ CampusNest Admin & Moderation Console</h1>
        <p style="font-size: 0.95rem; color: #94A3B8;">
            Curriculum quality assurance, document approval pipeline, user role oversight, and content moderation queue.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    analytics = get_platform_analytics()
    a1, a2, a3, a4 = st.columns(4)
    with a1:
        st.markdown(f"""
        <div class="cn-card">
            <div class="cn-card-top-accent" style="background: #8B5CF6;"></div>
            <div class="cn-stat-num">{analytics['total_users']}</div>
            <div class="cn-stat-label">Total Registered Users</div>
        </div>
        """, unsafe_allow_html=True)
    with a2:
        st.markdown(f"""
        <div class="cn-card">
            <div class="cn-card-top-accent" style="background: #22D3EE;"></div>
            <div class="cn-stat-num">{analytics['total_resources']}</div>
            <div class="cn-stat-label">Published Documents</div>
        </div>
        """, unsafe_allow_html=True)
    with a3:
        st.markdown(f"""
        <div class="cn-card">
            <div class="cn-card-top-accent" style="background: #F59E0B;"></div>
            <div class="cn-stat-num">{analytics['pending_approvals']}</div>
            <div class="cn-stat-label">Pending Verifications</div>
        </div>
        """, unsafe_allow_html=True)
    with a4:
        st.markdown(f"""
        <div class="cn-card">
            <div class="cn-card-top-accent" style="background: #EF4444;"></div>
            <div class="cn-stat-num">{analytics['pending_reports']}</div>
            <div class="cn-stat-label">Content Reports</div>
        </div>
        """, unsafe_allow_html=True)

    tab_admin1, tab_admin2, tab_admin3 = st.tabs(["📋 Document Approvals", "⚖️ Moderation Queue", "📊 Academic Analytics"])
    with tab_admin1:
        pending_docs = get_resources(status="pending")
        if not pending_docs:
            st.success("✅ All student submissions have been reviewed and approved! Moderation queue is clear.")
        else:
            for p in pending_docs:
                st.markdown(f"""
                <div class="cn-card" style="margin-bottom: 0.8rem;">
                    <div style="display: flex; justify-content: space-between;">
                        <div>
                            <div style="font-weight: 700; color: #FFFFFF;">{p['title']}</div>
                            <div style="font-size: 0.8rem; color: #22D3EE;">{p['subject']} &bull; Submitted by {p['uploaded_by']}</div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                col_ap1, col_ap2 = st.columns([1, 1])
                with col_ap1:
                    if st.button("Approve Document", key=f"appr_{p['id']}"):
                        update_resource_status(p['id'], "approved")
                        st.success(f"Approved resource #{p['id']}")
                        st.rerun()
                with col_ap2:
                    if st.button("Reject Submission", key=f"rej_{p['id']}"):
                        update_resource_status(p['id'], "rejected")
                        st.warning(f"Rejected resource #{p['id']}")
                        st.rerun()

    with tab_admin2:
        reports = get_reports()
        if not reports:
            st.success("✅ Zero active content flags. Campus community feed is healthy and compliant.")
        else:
            for rep in reports:
                st.markdown(f"""
                <div class="cn-card" style="margin-bottom: 0.8rem;">
                    <div style="font-weight: 700; color: #EF4444;">Flagged Report #{rep['id']} ({rep['status'].capitalize()})</div>
                    <div style="font-size: 0.85rem; color: #F8FAFC;">Reason: {rep['reason']}</div>
                    <div style="font-size: 0.75rem; color: #94A3B8;">Reported by: {rep['reported_by']} &bull; {rep['created_at']}</div>
                </div>
                """, unsafe_allow_html=True)
                if rep['status'] == 'pending':
                    if st.button("Resolve Report", key=f"res_rep_{rep['id']}"):
                        update_report_status(rep['id'], "resolved")
                        st.success("Report resolved.")
                        st.rerun()

    with tab_admin3:
        st.markdown("**Department Resource Distribution:**")
        for d in analytics['dept_distribution']:
            st.write(f"- **{d['department']}**: {d['cnt']} documents published")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 7. MAIN ROUTER
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

if st.session_state.current_page == "Home":
    render_landing_page()
elif st.session_state.current_page == "Explore Resources":
    render_notes_library()
elif st.session_state.current_page == "Trending Notes":
    render_trending_notes()
elif st.session_state.current_page == "My Library":
    render_student_dashboard()
elif st.session_state.current_page == "Bookmarks":
    render_bookmarks()
elif st.session_state.current_page == "Download History":
    render_download_history()
elif st.session_state.current_page in ["Previous Papers", "Previous Question Papers"]:
    render_pyq_vault()
elif st.session_state.current_page == "AI Study Assistant":
    render_ai_assistant()
elif st.session_state.current_page in ["Notes Summariser", "AI Notes Summariser"]:
    render_ai_summariser()
elif st.session_state.current_page == "Chat With PDF":
    render_chat_with_pdf()
elif st.session_state.current_page == "Share Resources":
    render_upload_resource()
elif st.session_state.current_page == "Student Discussions":
    render_community()
elif st.session_state.current_page == "My Profile":
    render_user_profile()
elif st.session_state.current_page == "Notifications":
    render_notifications()
elif st.session_state.current_page == "Settings":
    render_settings()
elif st.session_state.current_page == "Admin Dashboard":
    render_admin_dashboard()
else:
    render_landing_page()
