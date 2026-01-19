import streamlit as st
from huggingface_hub import InferenceClient
from fpdf import FPDF

HF_TOKEN = 'YOUR_HUGGINGFACE_TOKEN_HERE'
MODEL_ID = "google/gemma-2-2b-it"

client = InferenceClient(token=HF_TOKEN)

def clean_text(text):
    if not text:
        return ""
    
    replacements = {
        "\u2022": "-",
        "\u2013": "-",
        "\u2014": "--",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2026": "...",
    }
    
    for char, replacement in replacements.items():
        text = text.replace(char, replacement)
    
    return text.encode('latin-1', 'replace').decode('latin-1')

def get_ai_response(instruction, text):
    if not text:
        return ""
    messages = [{"role": "user", "content": f"{instruction}\n\nContext:\n{text}"}]
    try:
        response = client.chat_completion(
            model=MODEL_ID, messages=messages, max_tokens=800, temperature=0.7
        )
        return clean_text(response.choices[0].message.content)
    except Exception as e:
        return f"Error: {e}"

class BasePDF(FPDF):
    def write_section_content(self, text):
        self.set_font("Arial", '', 10)
        self.set_text_color(0, 0, 0)
        self.multi_cell(0, 5, clean_text(text))
        self.ln(4)

class ClassicPDF(BasePDF):
    def header_info(self, data):
        self.add_page()
        self.set_font("Arial", 'B', 24)
        self.cell(0, 10, clean_text(data['name']), ln=True, align='C')
        self.set_font("Arial", '', 10)
        parts = [data['email'], data['phone'], data['linkedin'], data['portfolio']]
        contact = " | ".join([p for p in parts if p])
        self.cell(0, 5, clean_text(contact), ln=True, align='C')
        self.ln(10)

    def section_title(self, label):
        self.set_font("Arial", 'B', 12)
        self.cell(0, 8, clean_text(label.upper()), ln=True)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(2)

class ModernPDF(BasePDF):
    def header_info(self, data):
        self.add_page()
        self.set_fill_color(0, 51, 102)
        self.rect(0, 0, 210, 35, 'F')
        self.set_y(10)
        self.set_font("Arial", 'B', 26)
        self.set_text_color(255, 255, 255)
        self.cell(0, 10, clean_text(data['name']), ln=True, align='C')
        self.set_font("Arial", '', 10)
        parts = [data['email'], data['phone'], data['linkedin']]
        contact = "  |  ".join([p for p in parts if p])
        self.cell(0, 6, clean_text(contact), ln=True, align='C')
        self.ln(15)

    def section_title(self, label):
        self.set_font("Arial", 'B', 12)
        self.set_text_color(0, 51, 102)
        self.cell(0, 8, clean_text(label.upper()), ln=True)
        self.set_draw_color(0, 51, 102)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(2)

class EnoughThinkingPDF(FPDF):
    def header_info(self, data):
        self.add_page()
        self.set_fill_color(40, 40, 40)
        self.rect(0, 0, 65, 297, 'F')
        
        self.set_text_color(255, 255, 255)
        self.set_left_margin(5)
        self.set_right_margin(150)
        self.set_y(20)
        
        self.set_font("Arial", 'B', 11)
        self.cell(60, 8, "CONTACT", ln=True)
        self.set_font("Arial", '', 9)
        self.multi_cell(55, 5, clean_text(f"{data['email']}\n{data['phone']}\n{data['location']}\n{data['linkedin']}"))
        self.ln(8)
        
        sidebar_sections = [("SKILLS", data['skills']), ("LANGUAGES", data['languages']), ("INTERESTS", data['interests'])]
        for title, content in sidebar_sections:
            if content:
                self.set_font("Arial", 'B', 11)
                self.cell(60, 8, clean_text(title), ln=True)
                self.set_font("Arial", '', 9)
                self.multi_cell(55, 5, clean_text(content))
                self.ln(8)

        self.set_left_margin(75)
        self.set_right_margin(10)
        self.set_y(20)
        self.set_text_color(0, 0, 0)
        self.set_font("Arial", 'B', 32)
        self.cell(0, 15, clean_text(data['name'].upper()), ln=True)
        self.set_draw_color(0, 0, 0)
        self.line(75, self.get_y(), 200, self.get_y())
        self.ln(5)

    def section_title(self, label):
        self.set_font("Arial", 'B', 14)
        self.set_text_color(0, 0, 0)
        self.cell(0, 8, clean_text(label.upper()), ln=True)
        self.ln(2)

    def write_section_content(self, text):
        self.set_font("Arial", '', 10)
        self.multi_cell(0, 5, clean_text(text))
        self.ln(5)

class PortfolioPDF(BasePDF): 
    def header_info(self, data):
        self.add_page()
        self.set_fill_color(240, 240, 240)
        self.rect(0, 0, 210, 297, 'F') 
        
        self.set_y(60)
        self.set_font("Arial", 'B', 40)
        self.cell(0, 20, clean_text(data['name']), ln=True, align='C')
        
        self.set_font("Arial", 'I', 16)
        self.set_text_color(100, 100, 100)
        self.cell(0, 10, clean_text(data.get('portfolio_tagline', 'Portfolio')), ln=True, align='C')
        
        self.ln(20)
        self.set_font("Arial", '', 12)
        self.set_text_color(0, 0, 0)
        self.multi_cell(0, 6, clean_text(data.get('portfolio_bio', '')), align='C')
        self.add_page()

    def section_title(self, label):
        self.set_font("Arial", 'B', 16)
        self.set_text_color(0, 0, 0)
        self.cell(0, 10, clean_text(label), ln=True)
        self.set_line_width(0.5)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(5)

def create_pdf(data, selected_template_name):
    for key in data:
        data[key] = clean_text(data[key])

    if "Modern" in selected_template_name:
        pdf = ModernPDF()
        pdf.header_info(data)
        is_sidebar = False
    elif "Enough" in selected_template_name:
        pdf = EnoughThinkingPDF()
        pdf.header_info(data)
        is_sidebar = True
    elif "Portfolio" in selected_template_name:
        pdf = PortfolioPDF()
        pdf.header_info(data)
        is_sidebar = False
    else:
        pdf = ClassicPDF()
        pdf.header_info(data)
        is_sidebar = False
    
    if "Portfolio" in selected_template_name:
        sections = [
            ("About Me", data.get('portfolio_bio', ''), True),
            ("Case Studies", data.get('portfolio_projects', ''), True),
            ("Technical Skills", data['skills'], True)
        ]
    else:
        sections = [
            ("Profile Summary", data['summary'], True),
            ("Education", data['education'], True),
            ("Projects", data['projects'], True),
            ("Leadership", data['leadership'], True),
            ("Certifications", data['certifications'], True),
            ("Skills", data['skills'], not is_sidebar),
            ("Languages", data['languages'], not is_sidebar),
            ("Interests", data['interests'], not is_sidebar),
            (data['custom_title'], data['custom_content'], True)
        ]

    for title, content, should_print in sections:
        if content and should_print:
            pdf.section_title(title)
            pdf.write_section_content(content)
            
    return bytes(pdf.output())

st.set_page_config(page_title="AI Resume & Portfolio Builder", page_icon="💼", layout="wide")

st.title("🚀 AI Resume & Portfolio Builder")

state_keys = ['summary', 'projects', 'job_analysis', 'portfolio_bio', 'portfolio_projects']
for key in state_keys:
    if key not in st.session_state:
        st.session_state[key] = ""

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(["1. Info", "2. Experience", "3. Skills", "4. Custom", "5. 🎯 Job Matcher", "6. 🎨 AI Portfolio"])

data = {}

with tab1:
    col1, col2 = st.columns(2)
    with col1:
        data['name'] = st.text_input("Name", placeholder="e.g. John Doe")
        data['email'] = st.text_input("Email", placeholder="e.g. john.doe@example.com")
        data['phone'] = st.text_input("Phone", placeholder="e.g. +91 9876543210")
    with col2:
        data['location'] = st.text_input("Location", placeholder="e.g. New York, USA")
        data['linkedin'] = st.text_input("LinkedIn", placeholder="e.g. linkedin.com/in/johndoe")
        data['portfolio'] = st.text_input("Portfolio Link", placeholder="e.g. github.com/johndoe")

    st.subheader("Summary")
    raw_summary = st.text_area("Draft Summary", placeholder="Paste your raw summary or objective here...", height=100)
    
    if st.button("✨ Enhance Summary"):
        if raw_summary:
            with st.spinner("AI is writing..."):
                st.session_state['summary'] = get_ai_response("Rewrite as a professional 3-sentence resume summary. Do NOT use bullet points.", raw_summary)
        else:
            st.warning("Please enter a draft summary first.")
            
    data['summary'] = st.text_area("Final Summary", value=st.session_state['summary'] if st.session_state['summary'] else raw_summary)

with tab2:
    st.subheader("Education")
    data['education'] = st.text_area("Education", placeholder="e.g. B.Tech Computer Science | ABC University (2024)", height=100)
    
    st.subheader("Projects")
    raw_projects = st.text_area("Draft Projects", placeholder="Describe your projects here (e.g. Built a weather app using React)...")
    
    if st.button("✨ Polish Projects (Auto-Bullet Points)"):
        if raw_projects:
            with st.spinner("AI is formatting..."):
                prompt = "Rewrite these project details into professional bullet points. Use standard hyphens (-) for bullets. Start each bullet with a strong action verb."
                st.session_state['projects'] = get_ai_response(prompt, raw_projects)
        else:
            st.warning("Please enter project details first.")
            
    data['projects'] = st.text_area("Final Projects", value=st.session_state['projects'] if st.session_state['projects'] else raw_projects)
    
    st.subheader("Leadership")
    data['leadership'] = st.text_area("Leadership", placeholder="e.g. Class Representative, Volunteer Team Lead")

with tab3:
    c1, c2 = st.columns(2)
    with c1:
        data['skills'] = st.text_area("Skills (Comma Separated)", placeholder="e.g. Python, SQL, Project Management")
        data['certifications'] = st.text_area("Certifications", placeholder="e.g. AWS Certified Practitioner")
    with c2:
        data['interests'] = st.text_area("Interests", placeholder="e.g. Photography, Travelling")
        data['languages'] = st.text_area("Languages", placeholder="e.g. English, Spanish")

with tab4:
    data['custom_title'] = st.text_input("Section Title", placeholder="e.g. Publications / Awards")
    data['custom_content'] = st.text_area("Section Content", placeholder="Enter details...")

with tab5:
    st.header("🎯 Job Matcher")
    jd_text = st.text_area("Paste Job Description Here", height=150)
    if st.button("🔍 Analyze Match"):
        if jd_text and data['skills']:
            with st.spinner("AI is analyzing..."):
                prompt = f"""
                Act as an ATS. Compare Skills: {data['skills']} and Projects: {data['projects']}
                Against Job Description: {jd_text}
                Output: Match Score %, Missing Keywords, Advice.
                """
                st.session_state['job_analysis'] = get_ai_response(prompt, "Analyze")
        else:
            st.error("Need Skills and JD.")
    if st.session_state['job_analysis']:
        st.info(st.session_state['job_analysis'])

with tab6:
    st.header("🎨 AI Portfolio Builder")
    st.markdown("Use your existing data to generate a creative portfolio instantly.")
    
    data['portfolio_tagline'] = st.text_input("Tagline", placeholder="e.g. 'Innovating with AI'")
    
    col_a, col_b = st.columns(2)
    
    with col_a:
        st.subheader("1. About Me (Narrative)")
        if st.button("Generate Creative Bio"):
            if data['summary'] or data['skills']:
                with st.spinner("Writing your story..."):
                    prompt = f"Write a creative, first-person portfolio bio (approx 100 words) based on this summary: {data['summary']} and these skills: {data['skills']}. Make it engaging, not robotic."
                    st.session_state['portfolio_bio'] = get_ai_response(prompt, "Bio")
            else:
                st.warning("Please fill in Summary or Skills in previous tabs first.")
        data['portfolio_bio'] = st.text_area("Portfolio Bio", value=st.session_state['portfolio_bio'], height=150)

    with col_b:
        st.subheader("2. Project Case Studies")
        if st.button("Expand Projects to Case Studies"):
            if data['projects']:
                with st.spinner("Expanding details..."):
                    prompt = f"Take these project descriptions: {data['projects']} and rewrite them as 'Case Studies'. For each project, briefly explain 'The Challenge', 'The Tech Stack', and 'The Outcome'. Use hyphen bullets."
                    st.session_state['portfolio_projects'] = get_ai_response(prompt, "Projects")
            else:
                st.warning("Please fill in Projects in previous tabs first.")
        data['portfolio_projects'] = st.text_area("Case Studies", value=st.session_state['portfolio_projects'], height=150)

    st.divider()
    
    st.subheader("🖥️ Live Portfolio Preview")
    
    st.markdown(f"""
    <div style="background-color: #f0f2f6; padding: 20px; border-radius: 10px; border: 1px solid #ddd;">
        <h1 style="text-align: center; color: #333;">{data['name'] if data['name'] else "Your Name"}</h1>
        <h3 style="text-align: center; color: #666;"><i>{data.get('portfolio_tagline', '')}</i></h3>
        <hr>
        <h4 style="color: #0055aa;">About Me</h4>
        <p style="font-family: sans-serif;">{data.get('portfolio_bio', 'Generate bio to see preview...')}</p>
        <br>
        <h4 style="color: #0055aa;">Featured Work</h4>
        <pre style="white-space: pre-wrap; font-family: sans-serif;">{data.get('portfolio_projects', 'Generate case studies to see preview...')}</pre>
    </div>
    """, unsafe_allow_html=True)

st.divider()
st.header("7. Download & Export")

col_d1, col_d2 = st.columns(2)

with col_d1:
    st.subheader("📄 Download Resume")
    template_options = ["📝 Classic Professional", "💼 Modern Blue", "🧠 Enough Thinking (Sidebar Layout)"]
    selected_template = st.selectbox("Choose Resume Design:", template_options)
    
    if st.button("Generate Resume PDF", type="primary"):
        try:
            pdf_bytes = create_pdf(data, selected_template)
            st.download_button(label="⬇️ Download Resume", data=pdf_bytes, file_name="Resume.pdf", mime="application/pdf")
        except Exception as e:
            st.error(f"Error: {e}")

with col_d2:
    st.subheader("🎨 Download Portfolio")
    st.info("Generates a separate Portfolio document focusing on narrative and case studies.")
    if st.button("Generate Portfolio PDF"):
        try:
            pdf_bytes = create_pdf(data, "Portfolio PDF")
            st.download_button(label="⬇️ Download Portfolio", data=pdf_bytes, file_name="Portfolio.pdf", mime="application/pdf")
        except Exception as e:
             st.error(f"Error: {e}")