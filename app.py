import streamlit as st
import json
import os
from datetime import datetime, time, timedelta
from pymongo import MongoClient

st.set_page_config(page_title="Career Compass", page_icon="🧭", layout="wide")

# ---------------------------------------------------------
# 🖥️ LOCAL MONGODB COMPASS CONNECTION
# ---------------------------------------------------------
MONGO_URI = "mongodb://localhost:27017/"

@st.cache_resource
def get_mongo_client():
    try:
        client = MongoClient(MONGO_URI)
        client.admin.command('ping')
        return client
    except Exception as e:
        return f"Connection Error: {e}"

client = get_mongo_client()

def save_submission_to_mongodb(profile, interests, quiz_answers, final_career):
    if not client or isinstance(client, str):
        return f"❌ Database client offline. Info: {client}"
    try:
        db = client["career_compass"]
        collection = db["user_submissions"]
        
        # FIX: Convert integer keys to string keys so MongoDB can accept the dictionary
        string_keyed_quiz = {str(key): value for key, value in quiz_answers.items()}
        
        document = {
            "timestamp": datetime.now(),
            "name": profile.get("name"),
            "email": profile.get("email"),
            "qualification": profile.get("qualification"),
            "interests_selected": interests,
            "quiz_mapped_responses": string_keyed_quiz,
            "final_locked_career": final_career
        }
        
        result = collection.insert_one(document)
        return f"✅ SUCCESS: Saved to 'career_compass' database! ID: {result.inserted_id}"
    except Exception as e:
        return f"❌ MONGODB WRITE ERROR: {e}"

def load_data():
    if os.path.exists("data.json"):
        with open("data.json", "r") as f:
            return json.load(f)
    return {}

data = load_data()

# ---------------------------------------------------------
# INITIALIZE STATE VARIABLES
# ---------------------------------------------------------
if "funnel_stage" not in st.session_state:
    st.session_state.funnel_stage = "Welcome"
if "user_profile" not in st.session_state:
    st.session_state.user_profile = {}
if "interest_answers" not in st.session_state:
    st.session_state.interest_answers = []
if "quiz_answers" not in st.session_state:
    st.session_state.quiz_answers = {}
if "top_matched_careers" not in st.session_state:
    st.session_state.top_matched_careers = []
if "final_chosen_career" not in st.session_state:
    st.session_state.final_chosen_career = None
if "db_log" not in st.session_state:
    st.session_state.db_log = "Not attempted yet"

# Persistent milestone tick marks state variables
if "phase_1_done" not in st.session_state:
    st.session_state.phase_1_done = False
if "phase_2_done" not in st.session_state:
    st.session_state.phase_2_done = False
if "phase_3_done" not in st.session_state:
    st.session_state.phase_3_done = False

# ---------------------------------------------------------
# GLOBAL RESTART LOGIC FUNCTION
# ---------------------------------------------------------
def restart_assessment():
    st.session_state.funnel_stage = "Welcome"
    st.session_state.user_profile = {}
    st.session_state.interest_answers = []
    st.session_state.quiz_answers = {}
    st.session_state.top_matched_careers = []
    st.session_state.final_chosen_career = None
    st.session_state.db_log = "Not attempted yet"
    st.session_state.phase_1_done = False
    st.session_state.phase_2_done = False
    st.session_state.phase_3_done = False
    st.rerun()

# ---------------------------------------------------------
# SLIDE 1: WELCOME LANDING PAGE
# ---------------------------------------------------------
if st.session_state.funnel_stage == "Welcome":
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(
        """
        <div style="
            background: linear-gradient(135deg, #1f4068 0%, #162447 50%, #0f1a1c 100%);
            padding: 50px 20px;
            border-radius: 16px;
            text-align: center;
            box-shadow: 0px 8px 24px rgba(0,0,0,0.15);
            margin-bottom: 35px;
        ">
            <h1 style="color: #FFFFFF; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; font-size: 3.6rem; font-weight: 800; margin-bottom: 5px; letter-spacing: -1px;">
                🧭 CAREER COMPASS
            </h1>
            <div style="width: 80px; height: 4px; background-color: #e43f5a; margin: 0 auto 20px auto; border-radius: 2px;"></div>
            <p style="color: #cbd5e1; font-size: 1.4rem; font-weight: 400; max-width: 800px; margin: 0 auto; line-height: 1.6;">
                An intelligent human capital architecture designed to transform personal passions into strategic, data-driven career paths.
            </p>
        </div>
        """, 
        unsafe_allow_html=True
    )
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown('<div style="background-color: #f8fafc; padding: 25px; border-radius: 12px; border-top: 4px solid #1f4068; height: 230px;"><h4>🎨 1. Intrinsic Interest Mapping</h4><p style="color: #64748b; font-size: 0.95rem;">We evaluate your organic hobbies and lifestyle choices to capture true motivational drivers.</p></div>', unsafe_allow_html=True)
    with col2:
        st.markdown('<div style="background-color: #f8fafc; padding: 25px; border-radius: 12px; border-top: 4px solid #e43f5a; height: 230px;"><h4>🧠 2. Psychometric Analysis</h4><p style="color: #64748b; font-size: 0.95rem;">Answer situational behavioral questions mapped directly onto corporate role requirements.</p></div>', unsafe_allow_html=True)
    with col3:
        st.markdown('<div style="background-color: #f8fafc; padding: 25px; border-radius: 12px; border-top: 4px solid #43b02a; height: 230px;"><h4>📅 3. Dynamic Optimization</h4><p style="color: #64748b; font-size: 0.95rem;">Lock in your final target profile to automatically generate a localized, commuter-friendly learning timeline.</p></div>', unsafe_allow_html=True)
        
    st.markdown("<br><br>", unsafe_allow_html=True)
    b_col1, b_col2, b_col3 = st.columns([1.5, 1, 1.5])
    with b_col2:
        if st.button("🚀 Begin Discovery Portal", use_container_width=True):
            st.session_state.funnel_stage = "Registration"
            st.rerun()

# ---------------------------------------------------------
# SLIDE 2: REGISTRATION FORM
# ---------------------------------------------------------
elif st.session_state.funnel_stage == "Registration":
    st.header("📋 Slide 2: Profile Registration")
    st.markdown("---")
    user_name = st.text_input("Full Name:", value=st.session_state.user_profile.get("name", ""))
    user_email = st.text_input("Email Address:", value=st.session_state.user_profile.get("email", ""))
    user_qualification = st.selectbox("Current Academic Status:", ["Class 12 Student", "Undergraduate Student", "Postgraduate Student"])
    
    st.markdown("<br>", unsafe_allow_html=True)
    col_prev, col_next = st.columns([1, 5])
    with col_prev:
        if st.button("⬅️ Back"):
            st.session_state.funnel_stage = "Welcome"
            st.rerun()
    with col_next:
        if st.button("Proceed to Interests Hub ➡️"):
            if user_name.strip() and user_email.strip():
                st.session_state.user_profile = {"name": user_name, "email": user_email, "qualification": user_qualification}
                st.session_state.funnel_stage = "Interests"
                st.rerun()
            else:
                st.error("Please fill in your fields.")

# ---------------------------------------------------------
# SLIDE 3: INTERESTS & HOBBIES ASSESSMENT (5 QUESTIONS)
# ---------------------------------------------------------
elif st.session_state.funnel_stage == "Interests":
    st.header("🎨 Slide 3: Personal Interests Profiling")
    st.write("Please review these 5 lifestyle scenarios to establish your core intrinsic preferences:")
    st.markdown("---")
    
    int_opt_1 = st.radio("💡 Q1: On a completely free Sunday afternoon with no obligations, you naturally tend to:", [
        "Explore digital spaces, experiment with new PC applications, tweak phone settings, or work on web designs.",
        "Read up on historical cases, check global breaking news streams, or catch up on crime and law documentaries.",
        "Deconstruct business case studies, read finance blogs, organize your budget planners, or review stock trends.",
        "Sketch fashion styling sheets, experiment with cooking/nutrition recipes, or research architectural layout graphics."
    ], key="int_q1")
    
    st.markdown("---")
    
    int_opt_2 = st.radio("👥 Q2: When interacting casually within your social or college circles, you naturally step into the role of:", [
        "The analytical troubleshooter who fixes friends' tech glitches or scripts logical math layouts.",
        "The empathetic advisor who loves mediating group arguments and counseling friends through stressful weeks.",
        "The hyper-organized manager who tracks split expenses, schedules trips, and delegates sub-tasks.",
        "The creative visionary who sketches logos, suggests design ideas, or arranges room aesthetics."
    ], key="int_q2")
    
    st.markdown("---")
    
    int_opt_3 = st.radio("📚 Q3: If you received a voucher to pick up an unread book or magazine, which genre would you choose?", [
        "Tech & Programming (e.g., Coding Manuals, AI Framework Design, Systems Architecture).",
        "Public Policy & Administration (e.g., Biographies of Civil Administrators, International Law, Social Justice).",
        "Business Optimization (e.g., Corporate Strategies, Stock Analytics, Financial Growth Frameworks).",
        "Human Behavior & Wellness (e.g., Mental Health Dynamics, Creative Expression, Psychological Studies)."
    ], key="int_q3")
    
    st.markdown("---")
    
    int_opt_4 = st.radio("🛠️ Q4: If you were tasked with helping organize a major college festival, which department would you run?", [
        "Web Operations & Technical Setup: Designing the registration engine and coordinating live sound/light equipment.",
        "Public Relations & Conflict Resolution: Addressing student grievances, coordinating with judges, and managing security.",
        "Finance & Sponsorship Auditing: Managing the budget allocations, securing sponsors, and generating expense tracking ledgers.",
        "Creative Design & Media Production: Crafting promotional videos, designing main banners, and curating stage layouts."
    ], key="int_q4")
    
    st.markdown("---")
    
    int_opt_5 = st.radio("📈 Q5: Which type of problems or puzzles do you find most satisfying to solve?", [
        "Logical or technical puzzles, like debugging broken code blocks or configuring a home router network.",
        "Interpersonal challenges, like helping two arguing team members come to a mutual understanding.",
        "Resource management issues, like rewriting an inefficient schedule to save time and money.",
        "Visual design problems, like correcting a messy slide presentation layout to make it clean and attractive."
    ], key="int_q5")
    
    st.markdown("<br>", unsafe_allow_html=True)
    col_prev, col_next = st.columns([1, 5])
    with col_prev:
        if st.button("⬅️ Back"):
            st.session_state.funnel_stage = "Registration"
            st.rerun()
    with col_next:
        if st.button("Lock Interests & Open Diagnostic Quiz ➡️"):
            st.session_state.interest_answers = [int_opt_1, int_opt_2, int_opt_3, int_opt_4, int_opt_5]
            st.session_state.funnel_stage = "Quiz"
            st.rerun()

# ---------------------------------------------------------
# SLIDE 4: 10-QUESTION CORE ASSESSMENT
# ---------------------------------------------------------
elif st.session_state.funnel_stage == "Quiz":
    st.header("🧠 Slide 4: Behavioral Assessment Quiz")
    st.markdown("---")
    questions = data.get("quiz_questions", [])
    
    for q in questions:
        st.subheader(f"Question {q['id']}: {q['question']}")
        options_list = list(q["options"].values())
        choice = st.radio("Choose option:", options_list, key=f"q_{q['id']}")
        for key, val in q["options"].items():
            if val == choice:
                st.session_state.quiz_answers[q['id']] = q["mapping"][key]
        st.markdown("---")
        
    col_prev, col_next = st.columns([1, 5])
    with col_prev:
        if st.button("⬅️ Back"):
            st.session_state.funnel_stage = "Interests"
            st.rerun()
    with col_next:
        if st.button("Calculate My Matches 📊"):
            scores = {}
            for career in st.session_state.quiz_answers.values():
                scores[career] = scores.get(career, 0) + 1
            sorted_careers = sorted(scores, key=scores.get, reverse=True)
            all_available = list(data.get("careers", {}).keys())
            for fallback in all_available:
                if fallback not in sorted_careers:
                    sorted_careers.append(fallback)
            st.session_state.top_matched_careers = sorted_careers[:4]
            st.session_state.funnel_stage = "TopMatches"
            st.balloons()
            st.rerun()

# ---------------------------------------------------------
# SLIDE 5: TOP MATCHES COMPARISON GRID
# ---------------------------------------------------------
elif st.session_state.funnel_stage == "TopMatches":
    st.header("🎯 Slide 5: Curated Profiles Recommendations")
    st.markdown("---")
    cols = st.columns(4)
    for index, career_name in enumerate(st.session_state.top_matched_careers):
        with cols[index]:
            st.markdown(f"### **{career_name}**")
            career_details = data["careers"].get(career_name, {"overview": "Details pending", "skills": ["Skill 1", "Skill 2"]})
            st.caption(career_details["overview"])
            for sk in career_details["skills"][:4]:
                st.markdown(f"- ✔️ {sk}")
                
    st.markdown("---")
    chosen_path = st.selectbox("Select your main targeted career track:", st.session_state.top_matched_careers)
    
    col_prev, col_next = st.columns([1, 5])
    with col_prev:
        if st.button("⬅️ Retake Quiz"):
            st.session_state.funnel_stage = "Quiz"
            st.rerun()
    with col_next:
        if st.button("Lock Track & Generate Plan 🗓️"):
            st.session_state.final_chosen_career = chosen_path
            
            log_result = save_submission_to_mongodb(
                st.session_state.user_profile, 
                st.session_state.interest_answers, 
                st.session_state.quiz_answers, 
                chosen_path
            )
            st.session_state.db_log = log_result
            
            st.session_state.funnel_stage = "FinalDashboard"
            st.rerun()

# ---------------------------------------------------------
# SLIDE 6: PERFORMANCE DASHBOARD & SCHEDULER
# ---------------------------------------------------------
elif st.session_state.funnel_stage == "FinalDashboard":
    career_name = st.session_state.final_chosen_career
    career_info = data["careers"].get(career_name, {})
    
    st.sidebar.header("🧭 Navigation")
    app_view = st.sidebar.radio("View Module:", ["🏠 Tracker Dashboard", "📅 Custom College Time Planner"])
    
    st.sidebar.markdown("---")
    if st.sidebar.button("🔄 Restart New Assessment", use_container_width=True, type="primary"):
        restart_assessment()

    if st.sidebar.button("⬅️ Back to Matches", use_container_width=True):
        st.session_state.funnel_stage = "TopMatches"
        st.rerun()

    if app_view == "🏠 Tracker Dashboard":
        st.header(f"🎯 Target Profile: {career_name}")
        st.markdown("---")
        
        # Database Logger Feedback Banner
        if "✅ SUCCESS" in st.session_state.db_log:
            st.success(st.session_state.db_log)
        else:
            st.error(st.session_state.db_log)
            
        st.markdown("---")
        
        # 🏁 RESTORED: ROADMAP MILESTONES WITH TICK BOX CHECKBOXES
        st.subheader("🏁 Preparation Roadmap Progress Tracker")
        c1, c2, c3 = st.columns(3)
        with c1:
            st.session_state.phase_1_done = st.checkbox(
                "Mark Phase One Completed", 
                value=st.session_state.phase_1_done,
                key="p1_check"
            )
            if st.session_state.phase_1_done:
                st.markdown(
                    """
                    <div style="background-color: #f0fdf4; padding: 15px; border-radius: 8px; border-left: 5px solid #22c55e;">
                        <span style="color: #14532d; font-weight: bold;">✅ Phase One Completed</span><br>
                        <span style="color: #166534; font-size: 0.85rem;">Intrinsic Discovery parameters logged successfully.</span>
                    </div>
                    """, unsafe_allow_html=True
                )
            else:
                st.info("Phase One pending evaluation.")
                
        with c2:
            st.session_state.phase_2_done = st.checkbox(
                "Mark Phase Two Completed", 
                value=st.session_state.phase_2_done,
                key="p2_check"
            )
            if st.session_state.phase_2_done:
                st.markdown(
                    """
                    <div style="background-color: #f0fdf4; padding: 15px; border-radius: 8px; border-left: 5px solid #22c55e;">
                        <span style="color: #14532d; font-weight: bold;">✅ Phase Two Completed</span><br>
                        <span style="color: #166534; font-size: 0.85rem;">Comparative Diagnostic scoring locked in.</span>
                    </div>
                    """, unsafe_allow_html=True
                )
            else:
                st.info("Phase Two pending evaluation.")

        with c3:
            st.session_state.phase_3_done = st.checkbox(
                "Mark Phase Three Completed", 
                value=st.session_state.phase_3_done,
                key="p3_check"
            )
            if st.session_state.phase_3_done:
                st.markdown(
                    """
                    <div style="background-color: #f0fdf4; padding: 15px; border-radius: 8px; border-left: 5px solid #22c55e;">
                        <span style="color: #14532d; font-weight: bold;">✅ Phase Three Completed</span><br>
                        <span style="color: #166534; font-size: 0.85rem;">Smart Scheduling map generated.</span>
                    </div>
                    """, unsafe_allow_html=True
                )
            else:
                st.info("Phase Three pending evaluation.")
        
        st.markdown("<br><br>", unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("📌 Required Competencies")
            for sk in career_info.get("skills", [])[:4]:
                st.info(f"🛠️ Competency: **{sk}**")
        with col2:
            st.subheader("🎓 Qualifications")
            st.write(career_info.get("qualifications"))

    elif app_view == "📅 Custom College Time Planner":
        st.header("📅 Commuter Smart Study Planner")
        st.write("Optimize your day by inputting your basic academic timing layout below:")
        st.markdown("---")
        
        col_left, col_right = st.columns(2)
        with col_left:
            start_college_bound = st.time_input("When do you leave home for college?", time(8, 0))
        with col_right:
            end_college = st.time_input("When do you reach back home?", time(18, 0))
            
        break_duration = st.slider("Select your evening break duration (Minutes):", 30, 120, 60)
        
        home_datetime = datetime.combine(datetime.today(), end_college)
        study_start = home_datetime + timedelta(minutes=break_duration)
        study_end = study_start + timedelta(minutes=180)
        
        st.markdown("### 🗓️ Your Optimized Daily Blueprint")
        st.warning(f"🚍 {start_college_bound.strftime('%I:%M %p')} - {end_college.strftime('%I:%M %p')}: Full Academic & Commute Journey")
        st.error(f"☕ {end_college.strftime('%I:%M %p')} - {study_start.strftime('%I:%M %p')}: Decompression & Rest Break")
        st.success(f"⚡ {study_start.strftime('%I:%M %p')} - {study_end.strftime('%I:%M %p')}: High-Focus Study Window (3 Hours for {career_name} prep)")