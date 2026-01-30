import streamlit as st
import pandas as pd
import base64
import io
import matplotlib.pyplot as plt

def apply_custom_css():
    """Apply custom CSS styling to the Streamlit app."""
    st.markdown("""
        <style>
        .main-header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 2rem;
            border-radius: 10px;
            margin-bottom: 2rem;
            color: white;
        }
        .header-container {
            text-align: center;
        }
        .logo-container {
            margin: 0 auto;
        }
        .card {
            background: white;
            padding: 1.5rem;
            border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            margin: 1rem 0;
        }
        .stButton>button {
            width: 100%;
            border-radius: 5px;
        }
        h1, h2, h3 {
            color: #333;
        }
        </style>
    """, unsafe_allow_html=True)

def setup_page():
    """Apply custom CSS and setup page (without setting page config)."""
    # Apply custom CSS only
    apply_custom_css()

    # Add local logo handling via javascript
    st.markdown("""
        <script>
            document.addEventListener("DOMContentLoaded", function() {
                // Try to add the logo, if it fails, show fallback text
                var logoImg = document.querySelector('.logo-image');
                if (logoImg){
                    logoImg.onerror = function() {
                        var logoContainer = document.querySelector('.logo-container');
                        if (logoContainer) {
                            logoContainer.innerHTML = '<div style="font-size:40px; font-weight:bold; color:#333;">Recruitment AI Agent</div>';
                        }
                    };
                }
            });
        </script>
        """, unsafe_allow_html=True)

def display_header():
    """Display the main header with logo."""
    try:
        with open("logo.png", "rb") as image_file:
            logo_base64 = base64.b64encode(image_file.read()).decode()
            logo_html = f'<img src="data:image/png;base64,{logo_base64}" alt="Logo" class="logo-image" style="max-height:100px; max-width:100%;">'
    except FileNotFoundError:
        logo_html = '<div style="font-size:50px; font-weight:bold; color:#333;">Recruitment AI Agent</div>'

    st.markdown(f"""
        <div class="main-header">
            <div class="header-container">
                <div class="logo-container" style="text-align: center;">
                    <h1>Perceptron Recruitment AI Agent</h1>
                    <p>Smart Resume Analysis and Interview Preparation System</p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
def setup_sidebar():
    """Setup the sidebar with configuration options."""
    with st.sidebar:
        st.header("Configuration")

        st.subheader("API Keys")
        openai_api_key = st.text_input("OpenAI API Key", type="password")

        st.markdown("---")
        st.subheader("Theme")
        theme_color = st.color_picker("Pick a theme color", "#4CAF50")
        st.markdown(f"""
            <style>
            .stButton button, .mainheader, .stTabs [aria-selected="true"] {{
                background-color: {theme_color} !important;
                border-color: {theme_color} !important;
            }}
            </style>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        st.markdown("""
            <div style="text-align: center; margin-top: 20px;">
                <p>Perceptron Recruitment Agent</p>
                <p style="font-size:0.8rem; color:#666;">v1.0.0</p>
            </div>
            """, unsafe_allow_html=True)
        
        return {
            "openai_api_key": openai_api_key,
            "theme_color": theme_color
        }

def create_tabs():
    """Create tabs for different functionalities."""
    return st.tabs([
        "Resume Analysis",
        "Resume Q&A",
        "Interview Questions",
        "Resume Improvement",
        "Improved Resume"
    ])

def role_selection_section(role_requirements):
    """Display role selection section."""
    st.markdown('<div class="card">', unsafe_allow_html=True)
    col1, col2 = st.columns([2, 1])
    with col1:
        role = st.selectbox("Select the role you are applying for", list(role_requirements.keys()))

    with col2:
        upload_jd = st.checkbox("Upload custom job description instead")

    custom_jd = None
    if upload_jd:
        custom_jd_file = st.file_uploader("Upload job description (PDF or TXT)", type=["pdf", "txt"])
        if custom_jd_file:
            st.success("Custom job description uploaded")
            custom_jd = custom_jd_file
    if not upload_jd:
        st.info(f"Required skills: {', '.join(role_requirements[role])}")
        st.markdown(f"<p>Cutoff Score for selection: <b>75%</b></p>", unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    return role, custom_jd

def resume_upload_section():
    """Display resume upload section."""
    st.markdown("""
    <div class="card">
        <h3>Upload Your Resume</h3>
        <p>Supported format: PDF</p>
    </div>
    """, unsafe_allow_html=True)
    upload_resume = st.file_uploader("Upload your resume here", type=["pdf"], label_visibility="collapsed")
    return upload_resume

def create_score_pie_chart(score):
    """Create a professional score pie chart for score visualization."""
    fig, ax = plt.subplots(figsize=(4, 4), facecolor='#111111')

    sizes = [score, 100 - score]
    labels = ['', '']
    colors = ['#4CAF50' if score >= 75 else '#d32f2f', '#333333']
    explode = (0.05, 0)

    wedges, texts = ax.pie(
        sizes,
        explode=explode,
        labels=labels,
        colors=colors,
        startangle=90,
        wedgeprops={'width': 0.5, 'edgecolor': 'black', 'linewidth': 1}
    )
    
    # Add center circle for donut chart effect
    centre_circle = plt.Circle((0, 0), 0.23, fc='#111111')
    ax.add_artist(centre_circle)

    # Add score text in the center
    ax.text(0, 0, f"{score}%", ha='center', va='center', fontsize=24, color='white', fontweight='bold') 
    
    status = 'Pass' if score >= 75 else 'Fail'
    status_color = '#4CAF50' if score >= 75 else '#d32f2f'
    ax.text(0, -0.15, status, ha='center', va='center', fontsize=16, color=status_color, fontweight='bold')
    ax.set_facecolor('#111111')

    return fig

def display_analysis_result(analysis_result):
    """Display the analysis results."""
    if not analysis_result:
        return 

    overall_score = analysis_result.get('overall_score', 0)
    selected = analysis_result.get('selected', False)
    skill_scores = analysis_result.get('skill_scores', {})
    detailed_weakness = analysis_result.get('detailed_weakness', [])
    strengths = analysis_result.get('strengths', [])
    missing_skills = analysis_result.get('missing_skills', [])

    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown(
        '<div style="text-align: right; font-size:0.9rem; color:#888; margin-bottom:10px;">Powered by Perceptron</div>',
        unsafe_allow_html=True
    )
    
    col1, col2 = st.columns([1, 2])
    with col1:
        st.metric("Overall Score", f"{overall_score}/100")
        fig = create_score_pie_chart(overall_score)
        st.pyplot(fig)

    with col2:
        if selected:
            st.markdown('<h2 style="color:#4CAF50;">Congratulations! You have been selected for the next round.</h2>', unsafe_allow_html=True)
        else:
            st.markdown('<h2 style="color:#d32f2f;">You did not meet the cutoff score.</h2>', unsafe_allow_html=True)
        
        st.markdown("### Skill Scores")
        if skill_scores:
            score_df = pd.DataFrame({
                'Skill': list(skill_scores.keys()),
                'Score': list(skill_scores.values())
            })
            score_df['Score'] = score_df['Score'].apply(lambda x: f"{x}/10")
            st.dataframe(score_df, use_container_width=True, hide_index=True)
        
        if strengths:
            st.markdown("### Strengths")
            for strength in strengths:
                st.success(f"✓ {strength}")
        
        if missing_skills:
            st.markdown("### Missing Skills")
            for skill in missing_skills:
                st.warning(f"⚠ {skill}")
        
        if detailed_weakness:
            st.markdown("### Detailed Weakness Analysis")
            for weakness in detailed_weakness:
                with st.expander(f"🔍 {weakness.get('skill', 'Unknown Skill')} (Score: {weakness.get('score', 0)}/10)"):
                    st.write(f"**Weakness:** {weakness.get('weakness', 'No details provided')}")
                    if weakness.get('suggestions'):
                        st.write("**Suggestions:**")
                        for suggestion in weakness['suggestions']:
                            st.write(f"- {suggestion}")
                    if weakness.get('example'):
                        st.write(f"**Example Addition:** {weakness['example']}")
    
    st.markdown('</div>', unsafe_allow_html=True)

def resume_qa_section(has_resume=False, ask_question_func=None):
    """Display resume Q&A section."""
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown("### Resume Q&A")
    st.markdown("Ask questions about your resume and get AI-powered answers.")
    
    if not has_resume or not ask_question_func:
        st.warning("Please upload and analyze a resume first.")
        st.markdown('</div>', unsafe_allow_html=True)
        return
    
    # Initialize chat history
    if "qa_messages" not in st.session_state:
        st.session_state.qa_messages = []
    
    # Display chat history
    for message in st.session_state.qa_messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])
    
    # Chat input
    if question := st.chat_input("Ask a question about your resume..."):
        # Add user message
        st.session_state.qa_messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.write(question)
        
        # Get AI response
        response = ask_question_func(question)
        
        # Add assistant message
        st.session_state.qa_messages.append({"role": "assistant", "content": response})
        with st.chat_message("assistant"):
            st.write(response)
    
    # Clear chat button
    if st.button("Clear Chat"):
        st.session_state.qa_messages = []
        st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)

def interview_questions_section(has_resume=False, generate_questions_func=None):
    """Display interview questions generation section."""
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown("### Generate Interview Questions")
    st.markdown("Get personalized interview questions based on your resume.")
    
    if not has_resume or not generate_questions_func:
        st.warning("Please upload and analyze a resume first.")
        st.markdown('</div>', unsafe_allow_html=True)
        return
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        question_types = st.multiselect(
            "Question Types",
            ["Technical", "Behavioral", "System Design", "Coding", "General"],
            default=["Technical", "Behavioral"]
        )
    
    with col2:
        difficulty = st.selectbox(
            "Difficulty Level",
            ["Easy", "Medium", "Hard"]
        )
    
    with col3:
        num_questions = st.number_input("Number of Questions", min_value=1, max_value=20, value=5)
    
    if st.button("Generate Questions", type="primary"):
        if not question_types:
            st.error("Please select at least one question type.")
        else:
            with st.spinner("Generating personalized interview questions..."):
                questions = generate_questions_func(question_types, difficulty, num_questions)
                
                if questions:
                    st.markdown("### Generated Questions")
                    for i, (q_type, question) in enumerate(questions, 1):
                        with st.expander(f"Question {i} - {q_type}"):
                            st.write(question)
                else:
                    st.error("Failed to generate questions. Please try again.")
    
    st.markdown('</div>', unsafe_allow_html=True)

def resume_improvement_section(has_resume=False, improve_resume_func=None):
    """Display resume improvement suggestions section."""
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown("### Resume Improvement Suggestions")
    st.markdown("Get detailed suggestions to improve your resume.")
    
    if not has_resume or not improve_resume_func:
        st.warning("Please upload and analyze a resume first.")
        st.markdown('</div>', unsafe_allow_html=True)
        return
    
    improvement_areas = st.multiselect(
        "Select Areas to Improve",
        [
            "Skills Highlighting",
            "Experience Description",
            "Achievements & Metrics",
            "Education Section",
            "Summary/Objective",
            "Formatting & Structure"
        ],
        default=["Skills Highlighting", "Experience Description"]
    )
    
    target_role = st.text_input("Target Role (Optional)", placeholder="e.g., Senior Software Engineer")
    
    if st.button("Generate Improvement Suggestions", type="primary"):
        if not improvement_areas:
            st.error("Please select at least one improvement area.")
        else:
            with st.spinner("Analyzing and generating improvements..."):
                improvements = improve_resume_func(improvement_areas, target_role)
                
                if improvements:
                    st.markdown("### Improvement Suggestions")
                    for area, details in improvements.items():
                        with st.expander(f"📝 {area}"):
                            if isinstance(details, dict):
                                if "description" in details:
                                    st.write(f"**Description:** {details['description']}")
                                if "specific" in details:
                                    st.write("**Specific Suggestions:**")
                                    for suggestion in details['specific']:
                                        st.write(f"- {suggestion}")
                                if "before_after" in details:
                                    col1, col2 = st.columns(2)
                                    with col1:
                                        st.write("**Before:**")
                                        st.text_area("", details['before_after'].get('before', ''), height=100, key=f"before_{area}", disabled=True)
                                    with col2:
                                        st.write("**After:**")
                                        st.text_area("", details['before_after'].get('after', ''), height=100, key=f"after_{area}", disabled=True)
                            else:
                                st.write(details)
                else:
                    st.error("Failed to generate improvements. Please try again.")
    
    st.markdown('</div>', unsafe_allow_html=True)

def improved_resume_section(has_resume=False, get_improved_resume_func=None):
    """Display improved resume section."""
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown("### Improved Resume")
    st.markdown("Get an optimized version of your resume tailored for a specific role.")
    
    if not has_resume or not get_improved_resume_func:
        st.warning("Please upload and analyze a resume first.")
        st.markdown('</div>', unsafe_allow_html=True)
        return
    
    target_role = st.text_input("Target Role", placeholder="e.g., Senior Software Engineer")
    
    highlight_skills = st.text_area(
        "Skills to Highlight (comma-separated or paste job description)",
        placeholder="e.g., Python, Machine Learning, AWS\nOr paste the full job description here..."
    )
    
    if st.button("Generate Improved Resume", type="primary"):
        if not target_role and not highlight_skills:
            st.error("Please provide either a target role or skills to highlight.")
        else:
            with st.spinner("Creating improved resume..."):
                improved_resume = get_improved_resume_func(target_role, highlight_skills)
                
                if improved_resume and not improved_resume.startswith("Error"):
                    st.markdown("### Your Improved Resume")
                    st.text_area("", improved_resume, height=400, key="improved_resume")
                    
                    # Download button
                    st.download_button(
                        label="Download Improved Resume",
                        data=improved_resume,
                        file_name="improved_resume.txt",
                        mime="text/plain"
                    )
                else:
                    st.error(improved_resume if improved_resume else "Failed to generate improved resume. Please try again.")
    
    st.markdown('</div>', unsafe_allow_html=True)
