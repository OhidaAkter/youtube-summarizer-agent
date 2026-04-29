import streamlit as st
import streamlit.components.v1 as components
from groq import Groq
from youtube_transcript_api import YouTubeTranscriptApi, NoTranscriptFound, TranscriptsDisabled
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
import yt_dlp
import re

# Configuration ------------------------------------------------->>>
st.set_page_config(
    page_title="YouTube Video Summarizer Agent", 
    page_icon="▶️", 
    layout="wide")

# Style ------------------------------------------------------------>>
st.markdown("""
    <style>
    .stApp { background-color: white; }
    .header-container {
        display: flex; align-items: center;
        justify-content: center; margin-top: 40px;
        margin-bottom: 10px; font-family: 'Arial', sans-serif;
    }
    .header-text {
        font-size: 40px; font-weight: bold;
        color: black; margin-left: 20px; letter-spacing: -1px;
    }
    .instruction-text {
        text-align: center; color: #555;
        font-size: 16px; margin-bottom: 20px;
    }
    .stTextInput > div > div > input {
        border-radius: 50px !important;
        border: 1px solid #ccc !important;
        padding: 12px 20px !important;
        font-size: 16px;
    }
    div.stButton { display: flex; justify-content: center; margin-top: 10px; }
    div.stButton > button {
        background: linear-gradient(180deg, #ff6b6b 0%, #ff4b4b 100%) !important;
        color: white !important; border-radius: 25px !important;
        padding: 12px 40px !important; border: 1px solid #d43f3f !important;
        font-size: 18px !important; font-weight: bold !important;
        box-shadow: 0px 4px 10px rgba(255, 75, 75, 0.4);
        white-space: nowrap !important;
    }
    div.stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0px 6px 15px rgba(255, 75, 75, 0.6);
    }
    .section-title {
        text-align: center;
        font-size: 22px;
        font-weight: bold;
        color: #222;
        margin-bottom: 15px;
        padding-bottom: 8px;
        border-bottom: 2px solid #f0f0f0;
    }
    .video-info-box {
        background-color: #fafafa;
        border-radius: 12px;
        padding: 15px;
        margin-top: 10px;
    }
    .info-row {
        color: #555;
        font-size: 14px;
        margin: 6px 0;
    }
    .divider-line {
        border-left: 2px solid #f0f0f0;
        min-height: 500px;
    }
    </style>
""", unsafe_allow_html=True)

#  Header ------------------------------------------------------------>>
st.markdown("""
    <div class="header-container">
        <img src="https://upload.wikimedia.org/wikipedia/commons/e/ef/Youtube_logo.png" width="70">
        <div class="header-text">YouTube Summarizer Agent</div>
    </div>
            
    <div class="instruction-text">Enter a YouTube link to generate an AI summary in any language</div>
""", unsafe_allow_html=True)

# Input ------------------------------------------------------------>>
col_a, col_b, col_c = st.columns([1, 2, 1])
with col_b:
    video_url = st.text_input(
        "YouTube URL",
        placeholder="https://www.youtube.com/watch?v=...",
        label_visibility="collapsed"
    )

col1, col2, col3 = st.columns([2, 1, 2])
with col2:
    submit_button = st.button("Summarize")

# API Setup ------------------------------------------------------------>>
GROQ_API_KEY = st.secrets["GROQ_API_KEY"] # paste your groq key here
groq_client = Groq(api_key=GROQ_API_KEY)

# Helper Functions ------------------------------------------------------------>>

def extract_video_id(url):
    regex = r"(?:v=|\/|be\/|embed\/)([0-9A-Za-z_-]{11})"
    match = re.search(regex, url)
    return match.group(1) if match else None

def get_video_info(video_id):
    try:
        url = f"https://www.youtube.com/watch?v={video_id}"
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'skip_download': True,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return {
                "title": info.get('title', 'Unknown Title'),
                "channel": info.get('uploader', 'Unknown Channel'),
                "duration": info.get('duration_string', 'N/A'),
                "views": f"{info.get('view_count', 0):,}",
                "thumbnail": info.get('thumbnail', '')
            }
    except:
        return {
            "title": "Unknown Title",
            "channel": "Unknown Channel",
            "duration": "N/A",
            "views": "N/A",
            "thumbnail": ""
        }

def get_transcript(video_id):
    try:
        ytt_api = YouTubeTranscriptApi()

        # List all available transcripts
        transcripts = ytt_api.list(video_id)

        # First try manually created transcripts
        try:
            transcript = transcripts.find_manually_created_transcript(
                [t.language_code for t in transcripts]
            )
            entries = transcript.fetch()
            return " ".join([entry.text for entry in entries])
        except:
            pass

        # Fallback to auto-generated transcripts
        try:
            transcript = transcripts.find_generated_transcript(
                [t.language_code for t in transcripts]
            )
            entries = transcript.fetch()
            return " ".join([entry.text for entry in entries])
        except:
            pass

        return "Error: No transcript found."

    except TranscriptsDisabled:
        return "Error: Transcripts are disabled for this video."
    except Exception as e:
        return f"Error: {str(e)}"

def detect_language(text):
    """Auto detect any language"""
    try:
        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": f"Detect the language of this text. Reply ONLY with the full language name in English. For example: 'Bengali', 'English', 'Hindi', 'Arabic', 'Spanish', 'French', 'Turkish', 'Urdu' etc.\n\nText: {text[:500]}"
                }
            ],
            max_tokens=10,
            temperature=0
        )
        lang = response.choices[0].message.content.strip()
        return lang
    except:
        return "English"

def chunk_transcript(transcript):
    """Split long transcript into overlapping chunks"""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=3000,
        chunk_overlap=200,
        separators=["\n\n", "\n", ".", " "]
    )
    docs = [Document(page_content=transcript)]
    chunks = splitter.split_documents(docs)
    return [chunk.page_content for chunk in chunks]

def summarize_chunk(chunk, lang, chunk_num, total_chunks):
    """Summarize a single chunk in detected language"""
    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": f"You are a helpful assistant. Always summarize content in {lang} language only. Never switch to another language."
            },
            {
                "role": "user",
                "content": f"This is part {chunk_num} of {total_chunks} of a video transcript. Summarize the key points in {lang} language:\n\n{chunk}"
            }
        ],
        max_tokens=800,
        temperature=0.5
    )
    return response.choices[0].message.content.strip()

def recursive_summarize(chunk_summaries, lang):
    """Combine all chunk summaries into final structured summary"""
    combined = "\n\n".join(chunk_summaries)
    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": f"You are an expert summarizer. Always respond in {lang} language only. Never switch to another language."
            },
            {
                "role": "user",
                "content": f"""Based on these partial summaries from a YouTube video, create a final structured summary in {lang} language.

Format it exactly like this:

## 📌 Overview
(2-3 sentence overview of the video)

## 🔑 Key Takeaways
(bullet points of the most important points)

## ✅ Action Points
(bullet points of what the viewer should do or remember)

## 💡 Conclusion
(1-2 sentence conclusion)

Partial Summaries:
{combined}"""
            }
        ],
        max_tokens=1500,
        temperature=0.7
    )
    return response.choices[0].message.content.strip()

# Main Logic------------------------------------------------------------>>
if submit_button:
    if video_url:
        vid_id = extract_video_id(video_url)
        if vid_id:

            st.markdown("---")

            # Two column layout
            left_col, divider_col, right_col = st.columns([2, 0.05, 3])

            # ── LEFT COLUMN: Video Details ──>>
            with left_col:
                st.markdown('<div class="section-title">Video Details</div>', unsafe_allow_html=True)

                with st.spinner("🎬 Fetching video info..."):
                    video_info = get_video_info(vid_id)

                if video_info["thumbnail"]:
                    st.image(video_info["thumbnail"], width='stretch')

                st.markdown(f"""
                    <div class="video-info-box">
                        <h4 style="color:#222; margin: 0 0 10px 0;">{video_info['title']}</h4>
                        <p class="info-row">🔴 <b>Channel:</b> {video_info['channel']}</p>
                        <p class="info-row">🕑 <b>Duration:</b> {video_info['duration']}</p>
                        <p class="info-row">👁️ <b>Views:</b> {video_info['views']}</p>
                    </div>
                """, unsafe_allow_html=True)

            # <──------------------------- Divider ----------------------------──>
            with divider_col:
                st.markdown('<div class="divider-line"></div>', unsafe_allow_html=True)

            # ──Right Column: Video Summary ──>
            with right_col:
                st.markdown('<div class="section-title">Video Summary</div>', unsafe_allow_html=True)

                # Fetch transcript
                with st.spinner("📥 Fetching transcript..."):
                    transcript_data = get_transcript(vid_id)

                if not transcript_data.startswith("Error"):

                    # Detect language
                    with st.spinner("🔍 Detecting language..."):
                        detected_lang = detect_language(transcript_data)
                    st.success(f"✅ Detected Language: **{detected_lang}**")

                    # Chunk transcript
                    with st.spinner("✂️ Chunking transcript..."):
                        chunks = chunk_transcript(transcript_data)
                    st.info(f"📄 Split into **{len(chunks)} chunks**")

                    # Summarize each chunk
                    chunk_summaries = []
                    progress = st.progress(0, text="Summarizing chunks...")
                    for i, chunk in enumerate(chunks):
                        summary = summarize_chunk(chunk, detected_lang, i + 1, len(chunks))
                        chunk_summaries.append(summary)
                        progress.progress(
                            (i + 1) / len(chunks),
                            text=f"Processing chunk {i+1} of {len(chunks)}..."
                        )

                    # Final summary
                    with st.spinner("🪄✨ Generating final summary..."):
                        final_summary = recursive_summarize(chunk_summaries, detected_lang)

                    # Copy button — top right
                    escaped_summary = final_summary.replace("`", "\\`").replace("$", "\\$")
                    copy_button_html = f"""
                        <div style="display: flex; justify-content: flex-end; margin-bottom: 8px;">
                            <button id="copyBtn" onclick="
                                navigator.clipboard.writeText(`{escaped_summary}`).then(function() {{
                                 document.getElementById('copyBtn').innerText = '✅ Copied!';
                                 document.getElementById('copyBtn').style.backgroundColor = '#28a745';
                                    setTimeout(function() {{
                                        document.getElementById('copyBtn').innerText = '📋 Copy';
                                        document.getElementById('copyBtn').style.backgroundColor = '#ff4b4b';
                                    }}, 2000);
                                }});
                            " style="
                                background-color: #ff4b4b;
                                color: white;
                                border: none;
                                padding: 8px 22px;
                                border-radius: 20px;
                                font-size: 14px;
                                font-weight: bold;
                                cursor: pointer;
                                box-shadow: 0px 3px 8px rgba(255,75,75,0.4);
                            ">📋 Copy</button>
                        </div>
                    """
                    components.html(copy_button_html, height=55)

                    # Show detected language above summary
                    st.markdown(f"### 📋 Video Summary ({detected_lang}):")

                    # Render markdown properly
                    st.markdown(final_summary)

                else:
                    st.error(transcript_data)

        else:
            st.error("Please provide a valid YouTube URL.")
    else:
        st.warning("Please enter a link first!")