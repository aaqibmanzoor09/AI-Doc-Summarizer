import groq
import pdfplumber
import streamlit as st
from fpdf import FPDF
import tempfile
import os

# Initialize Groq client
import os
client = groq.Groq(api_key=os.environ.get("GROQ_API_KEY"))
                   )

# Page config
st.set_page_config(
    page_title="AI Document Summarizer",
    page_icon="📄",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Initialize session state
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "summary_history" not in st.session_state:
    st.session_state.summary_history = []
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True

# Theme colors
if st.session_state.dark_mode:
    bg = "linear-gradient(135deg, #0f0c29, #302b63, #24243e)"
    box_bg = "rgba(255, 255, 255, 0.05)"
    box_border = "rgba(255, 255, 255, 0.15)"
    text_color = "rgba(255,255,255,0.85)"
    heading_color = "white"
    stat_bg = "rgba(255,255,255,0.08)"
    stat_border = "rgba(255,255,255,0.15)"
else:
    bg = "linear-gradient(135deg, #e0eafc, #cfdef3)"
    box_bg = "rgba(255, 255, 255, 0.85)"
    box_border = "rgba(0, 0, 0, 0.15)"
    text_color = "#2c3e50"
    heading_color = "#2c3e50"
    stat_bg = "rgba(0,0,0,0.05)"
    stat_border = "rgba(0,0,0,0.1)"

# Custom CSS
st.markdown(f"""
    <style>
    .stApp {{
        background: {bg};
    }}
    .stApp::before {{
        content: "🤖 💬 🧠 📄 ✨ 🤖 💬 🧠 📄 ✨ 🤖 💬 🧠 📄 ✨ 🤖 💬 🧠 📄 ✨ 🤖 💬 🧠 📄 ✨ 🤖 💬 🧠 📄 ✨ 🤖 💬 🧠 📄 ✨";
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        font-size: 2rem;
        line-height: 4rem;
        letter-spacing: 2rem;
        opacity: 0.06;
        z-index: 0;
        pointer-events: none;
        word-break: break-all;
        overflow: hidden;
    }}
    .block-container {{
        background: {box_bg};
        border: 1px solid {box_border};
        border-radius: 20px;
        padding: 2rem 3rem;
        backdrop-filter: blur(10px);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
        margin-top: 5rem;
        max-width: 800px !important;
        margin-left: auto !important;
        margin-right: auto !important;
    }}
    .stTabs [data-baseweb="tab-list"] {{
        background: rgba(255,255,255,0.08);
        border-radius: 12px;
        padding: 5px;
        gap: 8px;
    }}
    .stTabs [data-baseweb="tab"] {{
        border-radius: 10px;
        color: {text_color};
        font-weight: 600;
        padding: 8px 20px;
    }}
    .stTabs [aria-selected="true"] {{
        background: linear-gradient(90deg, #4CAF50, #2196F3) !important;
        color: white !important;
    }}
    .stButton>button {{
        background: linear-gradient(90deg, #4CAF50, #2196F3);
        color: white;
        border-radius: 10px;
        padding: 10px 20px;
        font-size: 16px;
        border: none;
        width: 100%;
        font-weight: 600;
        transition: 0.3s;
    }}
    .stButton>button:hover {{
        opacity: 0.85;
        transform: scale(1.02);
    }}
    .stDownloadButton>button {{
        background: linear-gradient(90deg, #2196F3, #9C27B0);
        color: white;
        border-radius: 10px;
        border: none;
        width: 100%;
        font-weight: 600;
    }}
    [data-testid="stFileUploader"] {{
        background: rgba(255,255,255,0.05);
        border: 2px dashed rgba(255,255,255,0.3);
        border-radius: 15px;
        padding: 15px;
    }}
    p, label, .stMarkdown {{
        color: {text_color} !important;
    }}
    .stSuccess {{
        background: rgba(76, 175, 80, 0.15) !important;
        border: 1px solid #4CAF50 !important;
        border-radius: 10px !important;
    }}
    .stInfo {{
        background: rgba(33, 150, 243, 0.15) !important;
        border: 1px solid #2196F3 !important;
        border-radius: 10px !important;
    }}
    hr {{
        border-color: rgba(255,255,255,0.1) !important;
    }}
    .keyword-tag {{
        display: inline-block;
        background: linear-gradient(90deg, #4CAF50, #2196F3);
        color: white;
        padding: 4px 12px;
        border-radius: 20px;
        margin: 4px;
        font-size: 14px;
        font-weight: 600;
    }}
    .sentiment-box {{
        padding: 15px;
        border-radius: 12px;
        text-align: center;
        font-size: 18px;
        font-weight: 700;
        margin: 10px 0;
    }}
    </style>
""", unsafe_allow_html=True)

# Header row with dark/light toggle
col_title, col_toggle = st.columns([5, 1])
with col_title:
    st.markdown(f"<h1 style='text-align: center; color: {heading_color}; text-shadow: 0px 0px 15px #4CAF50;'>📄 AI Document Summarizer</h1>", unsafe_allow_html=True)
    st.markdown(f"<p style='text-align: center; color: {text_color};'>Upload a PDF or TXT file and get an instant AI-powered summary!</p>", unsafe_allow_html=True)
with col_toggle:
    st.write("")
    st.write("")
    if st.button("🌙" if st.session_state.dark_mode else "☀️"):
        st.session_state.dark_mode = not st.session_state.dark_mode
        st.rerun()

st.divider()

# PDF export function
def export_to_pdf(summary_text):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=16, style="B")
    pdf.cell(0, 10, "AI Document Summary", ln=True, align="C")
    pdf.ln(5)
    pdf.set_font("Helvetica", size=11)
    pdf.set_text_color(80, 80, 80)
    clean_text = summary_text.encode('latin-1', 'replace').decode('latin-1')
    pdf.multi_cell(0, 8, clean_text)
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    pdf.output(tmp.name)
    return tmp.name

# File uploader
uploaded_file = st.file_uploader("📂 Upload your file", type=["pdf", "txt"])

if uploaded_file is not None:
    if uploaded_file.type == "application/pdf":
        with pdfplumber.open(uploaded_file) as pdf:
            text = ""
            for page in pdf.pages:
                text += page.extract_text()
            total_pages = len(pdf.pages)
    else:
        text = uploaded_file.read().decode("utf-8")
        total_pages = 1

    st.success("✅ File uploaded successfully!")

    # Document statistics
    word_count = len(text.split())
    reading_time = round(word_count / 200)
    st.markdown(f"""
    <div style='background-color:{stat_bg}; padding:15px; border-radius:10px; margin:10px 0; border: 1px solid {stat_border};'>
        <b style='color:{heading_color};'>📊 Document Statistics</b><br>
        <span style='color:{text_color};'>📄 Pages: {total_pages} &nbsp;|&nbsp;
        📝 Words: {word_count} &nbsp;|&nbsp;
        ⏱️ Reading Time: ~{reading_time} min</span>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    tab1, tab2, tab3, tab4 = st.tabs(["📝 Summary", "❓ Ask Questions", "📊 Analysis", "📜 History"])

    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            summary_type = st.selectbox(
                "Choose summary type:",
                ["Short Summary", "Bullet Points", "Detailed Summary"]
            )
        with col2:
            language = st.selectbox(
                "🌍 Choose language:",
                ["English", "Urdu", "Hindi"]
            )

        if st.button("🚀 Generate Summary"):
            with st.spinner("AI is reading your document..."):
                if language == "Urdu":
                    lang_prompt = "Respond in Urdu language."
                elif language == "Hindi":
                    lang_prompt = "Respond in Hindi language."
                else:
                    lang_prompt = "Respond in English."

                response = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[
                        {"role": "user", "content": f"{lang_prompt} Please provide a {summary_type} of the following document:\n\n{text}"}
                    ]
                )
                summary = response.choices[0].message.content

                # Save to history
                st.session_state.summary_history.append({
                    "file": uploaded_file.name,
                    "type": summary_type,
                    "language": language,
                    "summary": summary
                })

                st.subheader("📝 Summary:")
                st.write(summary)
                st.divider()

                # Copy to clipboard
                st.markdown(f"""
                <textarea id="summaryText" style="position:absolute;left:-9999px;">{summary}</textarea>
                <button onclick="navigator.clipboard.writeText(document.getElementById('summaryText').value);this.innerText='✅ Copied!';"
                style="background:linear-gradient(90deg,#4CAF50,#2196F3);color:white;border:none;padding:10px 20px;
                border-radius:10px;cursor:pointer;font-size:15px;font-weight:600;width:100%;margin-bottom:10px;">
                📋 Copy to Clipboard</button>
                """, unsafe_allow_html=True)

                col1, col2 = st.columns(2)
                with col1:
                    st.download_button(
                        label="⬇️ Download as TXT",
                        data=summary,
                        file_name="summary.txt",
                        mime="text/plain"
                    )
                with col2:
                    pdf_path = export_to_pdf(summary)
                    with open(pdf_path, "rb") as f:
                        st.download_button(
                            label="🎨 Download as PDF",
                            data=f,
                            file_name="summary.pdf",
                            mime="application/pdf"
                        )
                    os.unlink(pdf_path)

    with tab2:
        st.subheader("❓ Ask Questions")
        st.divider()

        # Chat history
        for chat in st.session_state.chat_history:
            with st.chat_message(chat["role"]):
                st.write(chat["content"])

        question = st.chat_input("💬 Type your question here...", key="tab2_chat_input")
        if question:
            st.session_state.chat_history.append({"role": "user", "content": question})
            with st.chat_message("user"):
                st.write(question)
            with st.chat_message("assistant"):
                with st.spinner("AI is thinking..."):
                    response = client.chat.completions.create(
                        model="llama-3.3-70b-versatile",
                        messages=[
                            {"role": "system", "content": f"You are a helpful assistant. Answer questions based on this document:\n\n{text}"},
                            *[{"role": c["role"], "content": c["content"]} for c in st.session_state.chat_history]
                        ]
                    )
                    answer = response.choices[0].message.content
                    st.write(answer)
                    st.session_state.chat_history.append({"role": "assistant", "content": answer})

    with tab3:
        st.subheader("📊 Document Analysis")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("🔑 Extract Keywords"):
                with st.spinner("Extracting keywords..."):
                    response = client.chat.completions.create(
                        model="llama-3.3-70b-versatile",
                        messages=[
                            {"role": "user", "content": f"Extract exactly 10 most important keywords from this document. Return ONLY the keywords separated by commas, nothing else:\n\n{text}"}
                        ]
                    )
                    keywords = response.choices[0].message.content.split(",")
                    st.markdown("**🔑 Top Keywords:**")
                    tags_html = "".join([f"<span class='keyword-tag'>{kw.strip()}</span>" for kw in keywords])
                    st.markdown(tags_html, unsafe_allow_html=True)

        with col2:
            if st.button("🎯 Analyze Sentiment"):
                with st.spinner("Analyzing sentiment..."):
                    response = client.chat.completions.create(
                        model="llama-3.3-70b-versatile",
                        messages=[
                            {"role": "user", "content": f"Analyze the sentiment of this document. Reply with ONLY one word: Positive, Negative, or Neutral:\n\n{text}"}
                        ]
                    )
                    sentiment = response.choices[0].message.content.strip()

                    if "Positive" in sentiment:
                        color = "#4CAF50"
                        emoji = "😊"
                    elif "Negative" in sentiment:
                        color = "#f44336"
                        emoji = "😟"
                    else:
                        color = "#2196F3"
                        emoji = "😐"

                    st.markdown(f"""
                    <div class='sentiment-box' style='background:{color}22; border: 2px solid {color};'>
                        {emoji} Sentiment: <span style='color:{color};'>{sentiment}</span>
                    </div>
                    """, unsafe_allow_html=True)

    with tab4:
        st.subheader("📜 Summary History")
        if st.session_state.summary_history:
            for i, item in enumerate(reversed(st.session_state.summary_history)):
                with st.expander(f"📄 {item['file']} — {item['type']} ({item['language']})"):
                    st.write(item['summary'])
        else:
            st.info("No summaries yet! Generate a summary first.")

else:
    st.info("👆 Please upload a PDF or TXT file to get started!")