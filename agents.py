import re
import io
import PyPDF2
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts import ChatPromptTemplate
from concurrent.futures import ThreadPoolExecutor
import tempfile
import os
import json

class ResumeAnalysisAgent:
    def __init__(self,api_key, cutoff_score=75):
        self.api_key = api_key
        self.cutoff_score = cutoff_score
        self.resume_text = None
        self.rag_vector_store = None
        self.analysis_results = None
        self.jd_text = None
        self.extracted_skills = None
        self.resume_weaknesses = []
        self.resume_strengths = []
        self.improvement_suggestions = {}

    def extract_text_from_pdf(self, pdf_file):
        """Extract text from a PDF file."""
        try:
            if hasattr(pdf_file, 'getvalue'):
                pdf_data = pdf_file.getvalue()
                pdf_file_like = io.BytesIO(pdf_data)
                reader = PyPDF2.PdfReader(pdf_file_like)
            else:
                reader = PyPDF2.PdfReader(pdf_file)
            
            text = ""
            for page in reader.pages:
                text += page.extract_text()
            
            return text
        except Exception as e:
            print(f"Error extracting text from PDF: {e}")
            return ""
        
    def extract_text_from_txt(self, txt_file):
        """Extract text from a TXT file."""
        try:
            if hasattr(txt_file, 'getvalue'):
                return txt_file.getvalue().decode('utf-8')
            else:
                with open(txt_file, 'r', encoding='utf-8') as f:
                    return f.read()
            
        except Exception as e:
            print(f"Error extracting text from text file.: {e}")
            return ""
    
    def extract_text_from_file(self, file):
        """Extract text from a file based on its type."""
        if hasattr(file, 'name'):
            file_extention = file.name.split('.')[-1].lower()
        else:
            file_extention = file.split('.')[-1].lower()

        if file_extention == 'pdf':
            return self.extract_text_from_pdf(file)
        elif file_extention == 'txt':
            return self.extract_text_from_txt(file)
        else:
            print(f"Unsupported file format: {file_extention}")
            return ""

    def create_rag_vector_store(self, text):
        """ Create a vector store for rag"""
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )
        chunks = text_splitter.split_text(text)

        embeddings = OpenAIEmbeddings(api_key=self.api_key)
        vectorstore = FAISS.from_texts(chunks, embedding=embeddings)

        return vectorstore
    
    def create_vectorstore(self, text):
        """ Create a simple vector store for skill analysis"""
        embeddings = OpenAIEmbeddings(api_key=self.api_key)
        vectorstore = FAISS.from_texts([text], embeddings)
        return vectorstore
    
    def analyze_skill(self, retriever, llm, skill):
        """ Analyze a skill in the resume."""
        query = f"On a scale of 0-10, how clearly does the candidate mention proficiency in {skill}? Provide a numeric rating first, followed by a reasoning."
        
        # Get relevant documents
        docs = retriever.get_relevant_documents(query)
        context = "\n\n".join([doc.page_content for doc in docs])
        
        # Create prompt
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are analyzing a resume. Answer based on the provided context."),
            ("human", "Context: {context}\n\nQuestion: {question}")
        ])
        
        # Get response
        chain = prompt | llm
        response = chain.invoke({"context": context, "question": query})
        response_text = response.content if hasattr(response, 'content') else str(response)
        
        match = re.match(r'(\d{1,2})', response_text)
        score = int(match.group(1)) if match else 0

        reasoning = response_text.split('.',1)[1].strip() if '.' in response_text and len(response_text.split('.')) > 1 else ''

        return skill, min(score, 10), reasoning

    def analyze_resume_weakness(self):
        """ Analyze resume weaknesses in the resume based on the missing skills."""
        if not self.resume_text or not self.extracted_skills or not self.analysis_results:
            return []
        weaknesses = []
        for skill in self.analysis_results.get('missing_skills', []):
            llm = ChatOpenAI(model="gpt-4o", api_key=self.api_key)
            prompt = f""" Analyze why the resume is weak in desmonstrating fropfiency in "{skill}".

        for your analysis consider:
        1. what's missing in the resume regarding this skill?
        2. how could it be improved with specific examples?
        3. what specific action items can would make this skill stand out?

        Resume Content:
        {self.resume_text[:2000]}...

        provide your response in this JSON format:
        {{
            "weakness": "A concise description of what's missing or prblamatic(1-2 sentences)",
            "improvement_suggestions": [
                "<specific action item 1>",
                "<specific action item 2>",
                "..."
            ],
            "example_addition": " A specific bullet point that could be added to showcase this skill"
            
        }}

        
        Return only valid JSON , no other text.
        """
        response = llm.invoke(prompt)
        weakness_content = response.content.strip()
        try:
            weakness_data = json.loads(weakness_content)
            weaknesses_detail = {
                "skill": skill,
                "score": self.analysis_results['skill_scores'].get(skill, 0),
                "weakness": weakness_data.get("weakness", "No specific details provided."),
                "suggestions": weakness_data.get("improvement_suggestions", []),
                "example": weakness_data.get("example_addition", "")

            }
            weaknesses.append(weaknesses_detail)
            
            self.improvement_suggestions[skill] = {
                "suggestions": weakness_data.get("improvement_suggestions", []),
                "example": weakness_data.get("example_addition", "")
            }
        except json.JSONDecodeError:

            weaknesses.append({
                "skill": skill,
                "score": self.analysis_results.get("skill_scores", {}).get(skill, 0),
                "details":weakness_content[0:200] # Truncate to first 200 characters
            })
        self.resume_weaknesses = weaknesses
        return weaknesses
    
    def extract_skills_from_jd(self, jd_taxt):
        """Extract Skills from a jd"""
        try:
            llm = ChatOpenAI(model="gpt-4o", api_key=self.api_key)
            prompt = f""" 
            Extract a comprehensive list of technical skill,technology and
            competencies required from this job discription.
            Format the output as a python list of strings. Only include the list,
            nothing else.

            Job Description:
            {jd_taxt}
            """
            response = llm.invoke(prompt)
            skills_text = response.content

            match = re.search(r'\[(.*?)\]', skills_text, re.DOTALL)
            if match:
                skill_text = match.group(0)
                try:
                    skills_list = eval(skill_text)
                    if isinstance(skills_list, list):
                        return skills_list
                except:
                    pass

            try:
                skills_list = eval(skills_text)
                if isinstance(skills_list, list):
                    return skills_list
            except:
                pass

            skills = []
            for line in skills_text.split('\n'):
                line = line.strip()
                if line.startswith('- ') or line.startswith('* '):
                    skill = line[2:].strip()
                    if skill:
                        skills.append(skill)
                elif line.startswith('"') and line.endswith('"'):
                    skill = line.strip()
                    if skill:
                        skills.append(skill)
            return skills
        except Exception as e:
            print(f"Error extracting skills from JD: {e}")
            return []
        
    def semantic_skill_analyzer(self, resume_text, skills):
        """Analyze skills Semantically"""
        vectorstore = self.create_vectorstore(resume_text)
        retriever = vectorstore.as_retriever()
        llm = ChatOpenAI(model="gpt-4o", api_key=self.api_key)

        skill_scores = {}
        skill_reasoning = {}
        missing_skills = []
        total_score = 0

        with ThreadPoolExecutor(max_workers=5) as executor:
            results = list(executor.map(lambda skill: self.analyze_skill(retriever, llm, skill), skills))
            for skill, score, reasoning in results:
                skill_scores[skill] = score
                skill_reasoning[skill] = reasoning
                total_score += score
                if score <= 5:
                    missing_skills.append(skill)

            overall_score = int((total_score / (10 * len(skills))) * 100) 
            selected = overall_score >= self.cutoff_score

            reasoning = "Candidate evaluated baed on explicit resume content using semantic similarity and clear numeric scoring."
            strengths = [skill for skill, score in skill_scores.items() if score >= 7]
            improvement_areas = missing_skills if not selected else []

            self.resume_strengths = strengths

            return {
                "overall_score": overall_score,
                "skill_scores": skill_scores,
                "skill_reasoning": skill_reasoning,
                "selected": selected,
                "missing_skills": missing_skills,
                "reasoning": reasoning,
                "strengths": strengths,
                "improvement_areas": improvement_areas
            }
    
    def analyze_resume(self, resume_file, role_requirements = None,custom_jd = None):
        """Analyze a resume against role requirements or a custom JD"""
        
        self.resume_text = self.extract_text_from_file(resume_file)
        
        with tempfile.NamedTemporaryFile(delete=False, suffix='.txt',mode='w',encoding='utf-8') as tmp:
            tmp.write(self.resume_text)
            self.resume_file_path = tmp.name

        self.rag_vector_store = self.create_rag_vector_store(self.resume_text)

        if custom_jd:
            self.jd_text = self.extract_text_from_file(custom_jd)
            self.extracted_skills = self.extract_skills_from_jd(self.jd_text)

            self.analysis_results = self.semantic_skill_analyzer(self.resume_text, self.extracted_skills)
        elif role_requirements:
            self.extracted_skills = role_requirements
            self.analysis_results = self.semantic_skill_analyzer(self.resume_text, role_requirements)
        
        if self.analysis_results and "missing_skills" in self.analysis_results and self.analysis_results["missing_skills"]:

            self.analyze_resume_weakness()

            self.analysis_results["detailed_weakness"] = self.resume_weaknesses
        
        return self.analysis_results
    

    def ask_question(self, question):
        """Ask a question about the resume using RAG."""
        if not self.rag_vector_store or not self.resume_text:
            return "please analyze resume first"

        retriever = self.rag_vector_store.as_retriever(search_kwargs={"k": 3})
        llm = ChatOpenAI(model="gpt-4o", api_key=self.api_key)
        
        # Get relevant documents
        docs = retriever.get_relevant_documents(question)
        context = "\n\n".join([doc.page_content for doc in docs])
        
        # Create prompt
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are analyzing a resume. Answer the question based on the provided context from the resume."),
            ("human", "Context: {context}\n\nQuestion: {question}\n\nAnswer:")
        ])
        
        # Get response
        chain = prompt | llm
        response = chain.invoke({"context": context, "question": question})
        return response.content if hasattr(response, 'content') else str(response)
    
    def generate_interview_questions(self, question_type, difficulty, num_questions):

        """Generate interview questions based on resume."""
        if not self.resume_text or not self.extracted_skills:
            return []

        try:
            llm = ChatOpenAI(model="gpt-4o", api_key=self.api_key)
            context = f"""
            Resume Content:
            {self.resume_text[:2000]}...
            skills to focus on: {', '.join(self.extracted_skills)}

            strengths: {', '.join(self.analysis_results.get('strengths', []))}

            Areas for improvement: {', '.join(self.analysis_results.get('missing_skills', []))}
     """
            prompt = f"""
            Generate {num_questions} personalised {difficulty.lower()} level
            interview questions for this candidate based on their resume and skills. include only the following question types: {', '.join(question_type)}.

            for each question:
            1. clearly label the question type (from the allowed types)
            2. make the question specific to their background and skills
            3. for coding questions, include a clear problem statement

            {context}

            format the output as a list of tuples with question type and the question itself.
            Each tuple should be in this format:("question_Type", "Full Question Text")
            """

            response = llm.invoke(prompt)
            questions_text = response.content

            questions = []
            pattern = r'\("([^"]+)",\s*"([^"]+)"\)'
            matches = re.findall(pattern, questions_text, re.DOTALL)

            for match in matches:
                q_type = match[0].strip()
                question_text = match[1].strip()

                for requested_type in question_type:
                    if requested_type.lower() in q_type.lower():
                        questions.append((requested_type, question_text))
                        break
            
            if not questions:
                lines = questions_text.split('\n')
                current_type = None
                current_question = ""

                for line in lines:
                    line = line.strip()
                    if any(t.lower() in line.lower() for t in question_type) and not current_question:
                        current_type = next((t for t in question_type if t.lower() in line.lower()), None)
                        if ":" in line:
                            current_question = line.split(":",1)[1].strip()

                    elif line and current_type:
                        current_question += " " + line
                    
                    elif current_type and current_question:
                        questions.append((current_type, current_question))
                        current_type = None
                        current_question = ""
            
            questions = questions[:num_questions]
            return questions
        except Exception as e:
            print(f"Error generating interview questions: {e}")
            return []
    

    def improve_resume(self, improvement_areas,target_role=""):
        """Generate suggestions to improve the resume."""
        if not self.resume_text:

            return {}

        try:
            improvements = {}

            for area in improvement_areas:
                if area == "skills Highlighting" and self.resume_weaknesses:
                    skill_improvements = {
                        "description": "Your resume needs to better highlight key "
                        "skills that are important for the role.",
                        "specific":[]
                    }
                    before_after_examples = {}

                    for weakness in self.resume_weaknesses:
                        skill_name = weakness.get("skill", "")
                        if "suggestions" in weakness and weakness["suggestions"]:
                            for suggestion in weakness["suggestions"]:
                                skill_improvements["specific"].append(f"**{skill_name}**: {suggestion}")
                        
                        if "example" in weakness and weakness["example"]:

                            resume_chunks = self.resume_text.split('\n\n')
                            relevant_chunk = ""

                            for chunk in resume_chunks:
                                if skill_name.lower() in chunk.lower() or "experience" in chunk.lower():

                                    relevant_chunk = chunk
                                    break
                            
                            if relevant_chunk:
                                before_after_examples = {
                                    "before": relevant_chunk.strip(),
                                    "after": relevant_chunk.strip() + "\n- " + weakness["example"]
                                }
                    if before_after_examples:
                        skill_improvements["before_after"] = before_after_examples
                    
                    improvements["skills Highlighting"] = skill_improvements
            
            remaining_areas = [area for area in improvement_areas if area not in improvements]   
            if remaining_areas:
                llm = ChatOpenAI(model="gpt-4o", api_key=self.api_key)
                """create a context with resume analysis and weaknesses"""
                weaknesses_text = ""
                if self.resume_weaknesses:
                    weaknesses_text += "Resume Weaknesses:\n"
                    for i, weakness in enumerate(self.resume_weaknesses):
                        weakness_desc = weakness.get('weakness', weakness.get('details', 'No details'))
                        weaknesses_text += f"{i+1}. {weakness['skill']}: {weakness_desc}\n"
                        if "suggestions" in weakness:
                            for j, sug in enumerate(weakness["suggestions"]):
                                weaknesses_text += f"  -{suggestion}\n"
                
                context = f"""
                Resume Content:
                {self.resume_text}
                
                Skills to focus on: {','.join(self.extracted_skills)}
                
                Strengths: {', '.join(self.analysis_results.get('strengths', []))}

                {weaknesses_text}
                Target role: {target_role if target_role else "Not specified"}
                """

                prompt = """
            provide detailed siggestions to improve this resume in the following areas: {', '.join(remaining_areas)}.
            {context}

            For each improvement area, provide:
            1. A general descriptiopn of what needs improvement
            2. 3-5 specific actionable suggestions
            3. Where relevent, provide a before/after example 

            Format the response as a JSON object with improvement area as
            keys, each containing:
            - "description": general description
            - "specific": list of specific suggetions
            - " before-after": (where applicable) a dict with "before" and "after" examples

            Only include the requested improvements areas that aren't already covered.

            Focus particularly on addressing the resume weakness identified


            """
            response = llm.invoke(prompt)

            ai_improvements = {}

            # Extract from markdown code block if present

            json_match = re.search(r'```(?:json)?\s*([\s\S]+?)\s*```',response.content)
            if json_match:
                try:
                    ai_improvements = json.loads(json_match.group(1))
                    # Merge with existing improvements
                    improvements.update(ai_improvements)
                except json.JSONDecodeError:
                    pass
            # if JSON parsing failed, create strusctured output manually
            if not ai_improvements:
                sections = response.content.split("##")
                for section in sections:
                    if not section.strip():
                        continue

                    lines = section.strip().split("\n")
                    area = None

                    for line in lines:
                        if not area and line.strip():
                            area = line.strip()
                            improvements[area] = {
                                "description":"",
                                "specific": []
                            }
                        elif area and "specific" in improvements[area]:
                            if line.strip().startswith("-"):
                                improvements[area]["specific"].append(line.strip()[2:])
                            elif not improvements[area]["description"]:
                                improvements[area]["description"] = line.strip()
            

            # Ensure all requested areas are included
            for area in improvement_areas:
                if area not in improvements:
                    improvements[area] = {
                        "description": f"Improvements needed in {area}",
                        "specific": ["Review and enhance this section"]
                    }
            return improvements
        except Exception as e:
            print(f"Error generating resume improvements: {e}")
            return {area: {"descrition": "Error genrating suggetions",
                    "specific":[]} for area in improvement_areas}
    

    def get_improved_resume(self, target_role="", highlight_skills=""):
        """generate an improved version of the resume optimized for the job description."""
        if not self.resume_text:
            return "Please upload and analyze a resume first"
        
        try:
            #Parse highlight skill if provided
            skills_to_highlight = []
            if highlight_skills:

                if len(highlight_skills) > 100:
                    self.jd_text = highlight_skills
                    try:
                        parsed_skills = self.extract_skills_from_jd(highlight_skills)
                        if parsed_skills:
                            skills_to_highlight = parsed_skills
                        else:

                            skills_to_highlight = [s.strip() for s in highlight_skills.split(",") if s.strip()]
                    except:
                        skills_to_highlight = [s.strip() for s in highlight_skills.split(",") if s.strip()]
                else:
                    skills_to_highlight = [s.strip() for s in highlight_skills.split(",") if s.strip()]
            if not skills_to_highlight and self.analysis_results:

                skills_to_highlight = self.analysis_results.get('missing_skills', [])

                skills_to_highlight.extend([
                    skill for skill in self.analysis_results.get('strengths',[])
                    if skill not in skills_to_highlight
                ])

                if self.extracted_skills:
                    skills_to_highlight.extend([
                        skill for skill in self.extracted_skills
                        if skill not in skills_to_highlight
                    ])
            
            weakness_context = ""
            improvement_examples = ""

            if self.resume_weaknesses:
                weakness_context = "Address these specific weaknesses:\n "

                for weakness in self.resume_weaknesses:
                    skill_name = weakness.get('skill','')
                    weakness_desc = weakness.get('weakness', weakness.get('details', ''))
                    weakness_context += f"- {skill_name}: {weakness_desc}\n"

                    if 'suggestions' in weakness and weakness['suggestions']:
                        weakness_context += " suggested improvements:\n"
                        for suggestion in weakness['suggestions']:
                            weakness_context += f" * {suggestion}\n"

                    if 'example' in weakness and weakness['example']:
                        improvement_examples += f"For {skill_name}: {weakness['example']}\n\n"
            
            llm = ChatOpenAI(model="gpt-4o", temperature=0.7, api_key=self.api_key)

            jd_context = ""
            if self.jd_text:
                jd_context = f"Job Description:\n{self.jd_text}\n\n"
            elif target_role:
                jd_context = f"Target Role: {target_role}\n\n"

            prompt = f"""
            Rewrite and improve this resume to make it highly optimized for the target job.

            {jd_context}
            Original Resume:
            {self.resume_text}
            Skills to highlight ( in order to priority): {', '.join(skills_to_highlight)}
            {weakness_context}
            Here are specific examples of the context to add:
            {improvement_examples}

            Please improve the resume by:
            1. Adding strong, quantifiable achievements
            2. Highlighting the specified skills stratigically for ATS scanning 
            3. Addressing all the weakness areas identified with specific suggestions provided
            4. Incorporating the example improvements provided above
            5. Structuring information in a clear, professional format
            6. Using industry standerd termilology
            7. Ensuring all relevants experiance is properly emphasized 
            8. Adding measurable outcomes and achievements

            Return only imroved resume text without any additonal explainations.

            Format the resume in a modern, clean style with clear section headings.



            """
            response = llm.invoke(prompt)
            improved_resume = response.content.strip()
            with tempfile.NamedTemporaryFile(delete=False, suffix='.txt', mode = 'w', encoding='utf-8') as tmp:
                tmp.write(improved_resume)
                self.improved_resume_path = tmp.name
            
            return improved_resume
        except Exception as e:
            print(f"Error generating improved resume:{e}")
            return "Error generating improved resume. Please try again."
    def cleanup(self):
        """clean up temporary files"""

        try:
            if hasattr(self, 'resume_file_path') and os.path.exists(self.resume_file_path):
                os.unlink(self.resume_file_path)

            if hasattr(self, 'improved_resume_path') and os.path.exists(self.improved_resume_path):
                os.unlink(self.improved_resume_path)
            
        except Exception as e:
            print(f" Error cleaning up temporary files: {e}")






        










        
        





                                        


                

                        
                

                                
                                
                        
                        



            
            








    




        




        


