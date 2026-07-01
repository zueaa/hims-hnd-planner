import streamlit as st
import sqlite3
import datetime

# --- DATABASE SETUP ---
def init_db():
    conn = sqlite3.connect('hims_planner.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS campus_status 
                      (id INTEGER PRIMARY KEY, library_booked INT, power_outage INT)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS reservations 
                      (id INTEGER PRIMARY KEY AUTOINCREMENT, student_name TEXT, room TEXT, time TEXT)''')
    cursor.execute("SELECT COUNT(*) FROM campus_status")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO campus_status (id, library_booked, power_outage) VALUES (1, 0, 0)")
    conn.commit()
    conn.close()

init_db()

# --- MODERN INTERFACE THEME ---
st.set_page_config(page_title="HIMS HND Smart Planner", layout="wide")

st.markdown("""
    <style>
    .metric-card {
        background-color: #1E293B;
        padding: 20px;
        border-radius: 12px;
        border-left: 5px solid #3B82F6;
        margin-bottom: 15px;
    }
    .status-online {
        background-color: #065F46;
        color: #34D399;
        padding: 10px 15px;
        border-radius: 8px;
        font-weight: bold;
    }
    .status-offline {
        background-color: #7F1D1D;
        color: #F87171;
        padding: 10px 15px;
        border-radius: 8px;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)

# --- SIDEBAR NAVIGATION ---
st.sidebar.markdown("### 🔐 HIMS ACCESS PORTAL")
user_role = st.sidebar.radio("Switch System Environment:", ["HND Student Dashboard", "HIMS Admin Panel"])

# --- ADMIN PANEL ---
if user_role == "HIMS Admin Panel":
    st.title("🎛️ HIMS Infrastructure Control Panel")
    st.markdown("Simulate campus utility states to evaluate the real-time scheduling adaptation engine.")
    
    conn = sqlite3.connect('hims_planner.db')
    cursor = conn.cursor()
    cursor.execute("SELECT library_booked, power_outage FROM campus_status WHERE id=1")
    lib, pwr = cursor.fetchone()
    
    col_a, col_b = st.columns(2)
    with col_a:
        new_lib = st.checkbox("Mark Campus Library as FULLY BOOKED", value=bool(lib))
    with col_b:
        new_pwr = st.checkbox("Trigger Active Campus POWER / WI-FI OUTAGE", value=bool(pwr))
        
    if st.button("Broadcast Infrastructure Updates", type="primary"):
        cursor.execute("UPDATE campus_status SET library_booked=?, power_outage=? WHERE id=1", (int(new_lib), int(new_pwr)))
        conn.commit()
        st.success("🔄 Infrastructure states broadcasted to campus network!")
        
    st.divider()
    st.subheader("📥 Active Room Reservations")
    cursor.execute("SELECT * FROM reservations")
    res_data = cursor.fetchall()
    if res_data:
        for r in res_data:
            st.markdown(f"**Reservation #{r[0]}** | Student: `{r[1]}` | Allocated Workspace: `{r[2]}` | Time: *{r[3]}*")
    else:
        st.info("No active facility reservations recorded today.")
    conn.close()

# --- STUDENT DASHBOARD ---
else:
    st.title("🎓 HND Resource-Aware Study Planner")
    st.markdown("##### Personalized Curriculum Scheduling to Minimize Student Time-Waste")
    st.divider()
    
    # Fetch current database status
    conn = sqlite3.connect('hims_planner.db')
    cursor = conn.cursor()
    cursor.execute("SELECT library_booked, power_outage FROM campus_status WHERE id=1")
    library_booked, power_outage = cursor.fetchone()
    
    # HND Curriculum Mapping Structure
    # Format: "Course Name": (Recommended Hours, "Focus Type")
    curriculum = {
        "Software Engineering": {
            "System Analysis and Design": (2.0, "System Architecture & Flowchart Review"),
            "Database Management Systems": (2.0, "SQL Query Writing & Schema Normalization"),
            "Object-Oriented Programming (Java)": (3.0, "Active Lab Coding & Debugging"),
            "Entrepreneurship & Law": (1.0, "Theory Reading & Case Review")
        },
        "Accountancy": {
            "Corporate Financial Accounting": (2.5, "Balance Sheet Consolidation Calculations"),
            "Cost & Management Accounting": (2.0, "Variance Analysis & Budgeting Problems"),
            "Taxation Systems": (1.5, "Tax Code Framework Revision"),
            "Business Communication": (1.0, "Report Writing Formats")
        },
        "Business Management": {
            "Strategic Management": (2.0, "Case Study Analysis & Matrix Mapping"),
            "Human Resource Management": (1.5, "Labor Policies & Talent Metrics Review"),
            "Microeconomics": (2.0, "Market Curve Graph Calculations"),
            "Commercial Law": (1.0, "Legal Statutes Reference Reading")
        }
    }
    
    # KPI Analytics Block Row
    st.markdown("### 📊 Live Performance Metrics")
    kpi1, kpi2, kpi3 = st.columns(3)
    with kpi1:
        st.markdown('<div class="metric-card"><p style="margin:0;color:#94A3B8;">HND Target Mode</p><h2 style="margin:0;color:#3B82F6;">National Exam Prep</h2></div>', unsafe_allow_html=True)
    with kpi2:
        st.markdown('<div class="metric-card"><p style="margin:0;color:#94A3B8;">Optimized Hours Tracked</p><h2 style="margin:0;color:#10B981;">Custom Curated Block</h2></div>', unsafe_allow_html=True)
    with kpi3:
        status_html = '<div class="status-offline">🛑 OFF-GRID CRITICAL</div>' if power_outage else '<div class="status-online">✅ ONLINE & OPTIMAL</div>'
        st.markdown(f'<div class="metric-card"><p style="margin:0;color:#94A3B8;">HIMS Campus State</p><div style="margin-top:8px;">{status_html}</div></div>', unsafe_allow_html=True)

    st.divider()
    
    col1, col2 = st.columns([1, 1.5])
    
    with col1:
        st.markdown("### 📝 HND Academic Profile")
        student_id = st.text_input("HND Student Registration ID", "HND-SWE-2026-004")
        
        # Step 1: Department Selection
        department = st.selectbox("Select Your HND Department", list(curriculum.keys()))
        
        # Step 2: Course Selection (Filters dynamically based on chosen department)
        available_courses = list(curriculum[department].keys())
        course_name = st.selectbox("Select Target Subject for Study", available_courses)
        
        # Get custom parameters from the curriculum library dictionary
        allocated_hours, core_focus = curriculum[department][course_name]
        
        st.info(f"📋 **Curriculum Rule:** National standards state *{course_name}* requires a minimum block of **{allocated_hours} Hours** for master-level retention.")
        
        generate_btn = st.button("✨ Generate Curriculum Schedule", type="primary", use_container_width=True)
        
    with col2:
        st.markdown("### 🗓️ Curated Scheduling Engine Output")
        
        if generate_btn:
            st.markdown(f"#### 📅 Custom Study Roadmap for {student_id}")
            st.markdown(f"**Target Objective:** Mastery of *{course_name}* (*{core_focus}*)")
            
            # Application of Resource Constraints to the HND Curriculum Blocks
            if power_outage:
                st.warning("⚠️ **Grid Warning Intercept:** Blackout/Network outage detected on campus. Shifting to physical, data-lite task tracks.")
                
                # Dynamic Bar Chart Output
                chart_data = {"Textbook / Printed Guide Analysis": allocated_hours * 0.75, "Manual Execution / Mock Prompts": allocated_hours * 0.25}
                st.bar_chart(chart_data)
                
                st.markdown(f"**⏱️ 0.0h - {allocated_hours * 0.75:.2f}h:** Read offline course literature and physical hand-outs focusing strictly on *{core_focus}*.")
                st.markdown(f"**⏱️ {allocated_hours * 0.75:.2f}h - {allocated_hours:.2f}h:** Complete past national HND exam free-hand questions without digital tools.")
                
            elif library_booked:
                st.warning("⚠️ **Facility Warning Intercept:** HIMS Study Labs are currently full. Rerouting to a quiet, home-based workspace to maintain timeline.")
                
                chart_data = {"Local Storage Media Playback": allocated_hours * 0.40, "Individual Summary Mapping": allocated_hours * 0.60}
                st.bar_chart(chart_data)
                
                st.markdown(f"**⏱️ 0.0h - {allocated_hours * 0.40:.2f}h:** Review localized electronic materials or desktop video tutorials on your device.")
                st.markdown(f"**⏱️ {allocated_hours * 0.40:.2f}h - {allocated_hours:.2f}h:** Build your custom synthesis sheet tracking key principles of *{course_name}*.")
                
            else:
                st.success("✅ **Optimal Campus Parameters:** Core institutional facilities are available.")
                
                chart_data = {"Focused Lab / Cubicle Session": allocated_hours * 0.60, "Cloud Database Repository Review": allocated_hours * 0.40}
                st.bar_chart(chart_data)
                
                st.markdown(f"**⏱️ 0.0h - {allocated_hours * 0.60:.2f}h:** Set up at a campus desk and perform isolated deep focus practice on *{core_focus}*.")
                st.markdown(f"**⏱️ {allocated_hours * 0.60:.2f}h - {allocated_hours:.2f}h:** Connect to the high-speed campus network to cross-reference academic digital libraries.")
                
                st.markdown("---")
                st.markdown("##### 🏛️ Automated Asset Reservation")
                if st.button("Confirm Allocation & Pre-Book Workstation", use_container_width=True):
                    cursor.execute("INSERT INTO reservations (student_name, room, time) VALUES (?, ?, ?)", 
                                   (student_id, f"Lab Desk for {department}", "Next Open Slot"))
                    conn.commit()
                    st.success(f"🎟️ Workspace reservation confirmed for {student_id}! Database records updated.")
        else:
            st.info("Please complete your department selection parameters and execute the schedule generator.")
            
    conn.close()