# How to Run the Recruitment AI Agent Project

## Prerequisites

- Python 3.8 or higher
- OpenAI API key (get one from https://platform.openai.com/api-keys)

## Step-by-Step Setup Instructions

### 1. Install Python Dependencies

Open your terminal/command prompt in the project directory and run:

```bash
pip install -r requirements.txt
```

This will install all required packages:
- streamlit
- langchain
- langchain-openai
- langchain-community
- openai
- pypdf2
- faiss-cpu
- pandas
- matplotlib

### 2. Get Your OpenAI API Key

1. Go to https://platform.openai.com/
2. Sign up or log in
3. Navigate to API Keys section
4. Create a new API key
5. Copy the key (you'll need it when running the app)

### 3. Run the Application

In your terminal, navigate to the project directory and run:

```bash
streamlit run app.py
```

The application will start and automatically open in your default web browser at:
```
http://localhost:8501
```

If it doesn't open automatically, you can manually navigate to the URL shown in the terminal.

## Using the Application

### Initial Setup

1. **Enter API Key**: In the sidebar, enter your OpenAI API key in the "OpenAI API Key" field
2. **Choose Theme** (Optional): Pick a theme color for the UI

### Tab 1: Resume Analysis

1. Select a role from the dropdown (e.g., "AI/ML Engineer", "Backend Engineer", etc.)
2. Optionally upload a custom job description (PDF or TXT)
3. Upload your resume (PDF format)
4. Click "Analyze Resume" button
5. View your analysis results including:
   - Overall score (out of 100)
   - Skill scores for each required skill
   - Strengths and weaknesses
   - Detailed improvement suggestions

### Tab 2: Resume Q&A

1. After analyzing your resume, go to this tab
2. Ask questions about your resume in the chat interface
3. Get AI-powered answers based on your resume content

### Tab 3: Interview Questions

1. After analyzing your resume, go to this tab
2. Select question types (Technical, Behavioral, System Design, etc.)
3. Choose difficulty level (Easy, Medium, Hard)
4. Set number of questions
5. Click "Generate Questions" to get personalized interview questions

### Tab 4: Resume Improvement

1. After analyzing your resume, go to this tab
2. Select areas you want to improve
3. Optionally enter a target role
4. Click "Generate Improvement Suggestions" to get detailed recommendations

### Tab 5: Improved Resume

1. After analyzing your resume, go to this tab
2. Enter target role (optional)
3. Enter skills to highlight or paste job description
4. Click "Generate Improved Resume" to get an optimized version
5. Download the improved resume as a text file

## Troubleshooting

### Common Issues

1. **"Please enter your OpenAI API key" error**
   - Make sure you've entered your API key in the sidebar
   - Check that the API key is valid and has credits

2. **Import errors**
   - Make sure all dependencies are installed: `pip install -r requirements.txt`
   - Check that you're using Python 3.8+

3. **PDF reading errors**
   - Ensure your PDF is not password protected
   - Try a different PDF file if one doesn't work

4. **Port already in use**
   - If port 8501 is busy, Streamlit will try the next available port
   - Check the terminal output for the actual URL

5. **Module not found errors**
   - Make sure you're running from the project directory
   - Verify all Python files (app.py, ui.py, agents.py) are in the same directory

### Stopping the Application

Press `Ctrl+C` in the terminal to stop the Streamlit server.

## Project Structure

```
Recruitement-AI-Agent/
├── app.py              # Main Streamlit application
├── ui.py               # UI components and layouts
├── agents.py           # Resume analysis agent logic
├── requirements.txt    # Python dependencies
└── README.md           # Project documentation
```

## Notes

- The first analysis may take a minute or two as it processes your resume
- Make sure you have sufficient OpenAI API credits
- The app uses GPT-4o model for analysis (check your API plan)
- Resume files are processed temporarily and not stored permanently

## Support

If you encounter any issues, check:
1. Python version: `python --version` (should be 3.8+)
2. All packages installed: `pip list`
3. OpenAI API key is valid and has credits
4. All files are in the correct directory
