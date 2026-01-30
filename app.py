import streamlit as st

# this must be the first stramlit command
st.set_page_config(
    page_title="Percptron Recruitement Agent",
    page_icon="P",
    layout="wide"
)

import ui
from agents import ResumeAnalysisAgent
import atexit

# Role rewuirements dictionary
ROLE_REQUIREMENTS = {
    "AI/ML Engineer": [
        "python", "pytorch", "Tensorflow", "machine learning", "Deep Learning",
        "MLOps", "Scikit-Learn", "NLP", "Computer vision", "Renforcement Learning",
        "Hugging Face", "Data Engineering", "Feature Enginering", "AutoML"
    ],
    "Backend Engineer": [
  "Python", "Java", "Node.js", "Go",
  "REST APIs", "GraphQL",
  "Spring Boot", "Django", "Express.js",
  "Databases (PostgreSQL, MySQL, MongoDB)",
  "Caching (Redis)", "Message Queues (Kafka, RabbitMQ)",
  "Authentication & Authorization",
  "System Design", "Scalability"
],
"Frontend Engineer": [
  "HTML", "CSS", "JavaScript", "TypeScript",
  "React", "Next.js", "Vue",
  "State Management (Redux, Zustand)",
  "Responsive Design",
  "Web Performance Optimization",
  "Accessibility (a11y)",
  "Testing (Jest, Cypress)"
],
"Full Stack Engineer": [
  "JavaScript", "TypeScript",
  "React", "Next.js",
  "Node.js", "Express",
  "REST APIs",
  "Databases (SQL & NoSQL)",
  "Authentication",
  "Docker",
  "CI/CD"
],
"Cloud Engineer": [
  "AWS", "GCP", "Azure",
  "Virtualization",
  "Networking (VPC, Load Balancers)",
  "IAM",
  "Docker", "Kubernetes",
  "Terraform",
  "Monitoring & Logging",
  "Cost Optimization"
],
"DevOps Engineer": [
  "Linux",
  "CI/CD (GitHub Actions, Jenkins)",
  "Docker", "Kubernetes",
  "Infrastructure as Code (Terraform)",
  "Cloud Platforms",
  "Monitoring (Prometheus, Grafana)",
  "Logging (ELK Stack)",
  "Security Best Practices"
],
"Data Engineer": [
  "Python", "SQL",
  "ETL Pipelines",
  "Apache Spark",
  "Kafka",
  "Airflow",
  "Data Warehousing",
  "BigQuery / Redshift",
  "Schema Design",
  "Data Quality"
],
"Machine Learning Engineer": [
  "Python",
  "Scikit-Learn",
  "PyTorch", "TensorFlow",
  "Feature Engineering",
  "Model Deployment",
  "MLOps",
  "Data Pipelines",
  "Experiment Tracking",
  "Model Monitoring"
],
"AI Research Engineer": [
  "Linear Algebra",
  "Probability & Statistics",
  "Optimization",
  "PyTorch",
  "Deep Learning",
  "Transformers",
  "Reading Research Papers",
  "Reproducible Research",
  "Benchmarking"
],
"Cybersecurity Engineer": [
  "Networking",
  "Linux",
  "Cryptography Basics",
  "Web Security",
  "Threat Modeling",
  "Penetration Testing",
  "SIEM",
  "Incident Response",
  "Cloud Security"
],
"Blockchain Engineer": [
  "Solidity",
  "Ethereum",
  "Smart Contracts",
  "Web3.js / Ethers.js",
  "Cryptography",
  "Consensus Mechanisms",
  "DeFi Protocols",
  "Security Auditing"
],
"Mobile App Developer": [
  "Flutter / React Native",
  "Android (Kotlin)",
  "iOS (Swift)",
  "REST APIs",
  "State Management",
  "App Performance",
  "UI/UX Principles",
  "App Store Deployment"
]}

# Initialize session state variables
if 'resume_agent' not in st.session_state:
    st.session_state.resume_agent = None

if 'resume_analyzed' not in st.session_state:
    st.session_state.resume_analyzed = False

if 'analysis_result' not in st.session_state:
    st.session_state.analysis_result = None

# Ipmortant part to check

def setup_agent(config):
    """set up the resume agaent with the privided configuration"""

    if not config["openai_api_key"]:
        st.error("Please enter your OpenAI API key in the sidebar.")
        return None
    
    # Initialize or update the agent with API key
    if st.session_state.resume_agent is None:
        st.session_state.resume_agent = ResumeAnalysisAgent(api_key = config["openai_api_key"])
    else:
        st.session_state.resume_agent.api_key = config["openai_api_key"]

    return st.session_state.resume_agent

def analyze_resume(agent, resume_file, role, custom_jd):
    """Analyze the resume with the agent"""
    if not resume_file:
        st.error("Please upload a resume.")
        return None
    
    try:
        with st.spinner("Analyzing resume... This may take a minute."):
            if custom_jd:
                result = agent.analyze_resume(resume_file, custom_jd = custom_jd)
            else:
                result = agent.analyze_resume(resume_file, role_requirements = ROLE_REQUIREMENTS[role])
            st.session_state.resume_analyzed = True
            st.session_state.analysis_result = result
            return result
    except Exception as e:
        st.error(f" Error analyzing the resume: {e}")
        return None
    

def ask_question(agent,question):
    """Ask a question about the resume."""
    try:
        with st.spinner("Generating response"):
            response = agent.ask_question(question)
            return response
    except Exception as e:
        return f"Error: {e}"
    
def generate_interview_questions(agent, question_types,difficulty, num_questions):
    """Generate Interview questions based on the resume."""
    try:
        with st.spinner("generating personalized interview questions."):
            questions = agent.generate_interview_questions(question_types, difficulty, num_questions )
            return questions
    except Exception as e:
        st.error(f"Error Genrating questions: {e}")
        return []
    
def improve_resume(agent, improvement_areas, target_role):
    """Generate resume improvement suggetions"""
    try:
        with st.spinner("Analyzing and generating improvments..."):
            return agent.improve_resume(improvement_areas,target_role)
    except Exception as e:
        st.error(f"Error generating improvements:{e}")

def get_improved_resume(agent,target_role, highlight_skills):
    """Get an improved version of the resume."""
    try:
        with st.spinner("Creating improved resume..."):
            return agent.get_improved_resume(target_role, highlight_skills)
    except Exception as e:
        st.error(f"Error creating improved resume: {e}")
        return "Error generating improved resume."
    
def cleanup():
    """Cleanup resources when the app exits."""
    if st.session_state.resume_agent:
        st.session_state.resume_agent.cleanup()

# Register cleanup function
atexit.register(cleanup)

def main():
    #setup page UI
    ui.setup_page()
    ui.display_header()

    #Setup sidebar and get configuration
    config = ui.setup_sidebar()

    #setup the agent
    agent = setup_agent(config)

    #create tabs for different functionalities
    tabs = ui.create_tabs()

    # Tab 1: Resume analysis
    with tabs[0]:
        role, custom_jd = ui.role_selection_section(ROLE_REQUIREMENTS)
        upload_resume = ui.resume_upload_section()

        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            if st.button("Analyze Resume", type="primary"):
                if agent and upload_resume:
                    #Just store the reslut, don't display it here
                    analyze_resume(agent, upload_resume, role, custom_jd )
        
        #Display analysis reslut (only once)
        if st.session_state.analysis_result:
            ui.display_analysis_result(st.session_state.analysis_result)

    #Tab2: Resume Q&A
    with tabs[1]:
        #we need to ensure the agent and resume are available
        if st.session_state.resume_analyzed and st.session_state.resume_agent:
            ui.resume_qa_section(
                has_resume=True,  # Explicitly set to True coz we checked above
                ask_question_func=lambda q: ask_question(st.session_state.resume_agent, q)

            )
        else:
            st.warning("Please upload and analyze a resume first in the 'Resume Analysis' tab.")

    #Tab 3: Interview Questions
    with tabs[2]:
        #we need to ensure the agent and resume are available
        if st.session_state.resume_analyzed and st.session_state.resume_agent:
            ui.interview_questions_section(
                has_resume=True,
                generate_questions_func=lambda types, diff, num:
                generate_interview_questions(st.session_state.resume_agent, types, diff, num)
            )
        else:
            st.warning("Please upload and analyze a resume first in the 'Resume Analysis' tab.")


    # Tab 4: Resume Improvement
    with tabs[3]:
        if st.session_state.resume_analyzed and st.session_state.resume_agent:
            ui.resume_improvement_section(
                has_resume=True,
                improve_resume_func= lambda areas, role: improve_resume(
                    st.session_state.resume_agent, areas, role)
            )
            
        else:
            st.warning("Please upload and analyze a resume first in the ' Resume Analysis' tab.")

    #Tab 5: #improved Resume

    with tabs[4]:
        if st.session_state.resume_analyzed and st.session_state.resume_agent:
            ui.improved_resume_section(
                has_resume=True,
                get_improved_resume_func = lambda role, skills: get_improved_resume(
                    st.session_state.resume_agent, role, skills)
    
            )
        else:
            st.warning("Please upload and analyze a resume first in the 'Resume Analysis' tab.")

if __name__ == "__main__":
    main()

















    
    






