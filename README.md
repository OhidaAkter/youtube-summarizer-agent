# 🎥 YouTube Video Summarizer Agent

An AI-powered agent that extracts transcripts from YouTube videos and generates structured summaries in **any language** — automatically.

Built with **Python • LangChain • Groq (LLaMA 3.3 70B) • Streamlit**

🔗 **Live Demo:** [https://youtube-summarizer-agent.streamlit.app/]

_______________________________________________

✨ Features
- 🌍 Supports **any language** video — Bengali, English, Hindi, Arabic, Spanish and more
- 🖼️ Shows **video details** — thumbnail, title, channel, duration, views
- ✂️ **Smart chunking** with LangChain to handle long videos
- 🔄 **Recursive summarization** to preserve context
- 📋 Structured output — Overview, Key Takeaways, Action Points, Conclusion
- 📋 **Copy** button for the summary

_________________________________________________

## ⚙️ How It Works
```
Paste YouTube URL
      ↓
Fetch Video Info (yt-dlp)
      ↓
Extract Transcript (YouTubeTranscriptApi)
      ↓
Detect Language (Groq LLaMA 3.3)
      ↓
Split into Chunks (LangChain)
      ↓
Summarize Each Chunk (Groq LLaMA 3.3)
      ↓
Final Structured Summary
```

_______________________________________________

## 🚀 Getting Started

```bash
# 1. Clone the repo
git clone https://github.com/yourusername/youtube-summarizer-agent.git
cd youtube-summarizer-agent

# 2. Install dependencies
pip install -r requirements.txt

# 3. Add your Groq API key in app.py
GROQ_API_KEY = "your_key_here"

# 4. Run
streamlit run app.py
```

> Get your **free** Groq API key at 👉 [console.groq.com](https://console.groq.com)

_______________________________________________

## 🛠️ Tech Stack
| Technology | Purpose |
|---|---|
| Streamlit | Web UI |
| Groq (LLaMA 3.3 70B) | Language detection & summarization |
| LangChain | Text chunking pipeline |
| YouTubeTranscriptApi | Transcript extraction |
| yt-dlp | Video info & thumbnail |

---
_______________________________________________

## 📄 requirements.txt
```
streamlit
groq
youtube-transcript-api
langchain
langchain-text-splitters
langchain-core
yt-dlp
```

_________________________________________________

## ⚠️ Challenges & Technical Troubleshooting

Building this project came with several real-world technical obstacles -------------

### 🔴 Challenge 1: Transcript Retrieval Failure

The most frequent obstacle during development was this error:

 **"Could not retrieve transcript. The video may not have captions or is restricted."**

**🔍 Root Cause Analysis:**

This error (`TranscriptNotFoundError`) occurred because the standard API call failed to find a matching caption track. The primary reasons were:

🚩 **The Problems** ------------------->

- ➡️ Source Issue: The code only searched for manual captions, ignoring auto-generated ones.
- ➡️ Language Barrier: It was hardcoded for English, failing on Bengali or regional videos.
- ➡️ Restrictions: Some videos had captions disabled, causing the app to crash.

✅ **Solution** ------------>

Refactored the transcript-fetching logic to be resilient and intelligent:

- ➡️ Smart Search: Used list_transcripts to scan all available tracks (Manual + Auto).
- ➡️ Auto-Fallback: If no manual captions exist, the app automatically switches to auto-generated ones.
- ➡️ Global Support: Removed language limits; it now works with any language YouTube supports.
- ➡️ Error Handling: Added try-except blocks to ensure the app stays stable and gives clear feedback.



### 🔴 Challenge 2: Gemini API Quota Exceeded

> **Error:** `429 RESOURCE_EXHAUSTED — Quota exceeded`

🚩 **The Problems** ------------------->
- ➡️ Deprecated Model: `gemini-1.5-flash` was no longer available on the free tier.
- ➡️ Strict Limits: Gemini free tier quota ran out quickly during testing.
- ➡️ Unreliable: Quota resets were inconsistent making development frustrating.

✅ **Solution** ------------>
- ➡️ Switched to Groq API with LLaMA 3.3 70B — completely free with 14,400 requests/day.
- ➡️ Faster inference — Groq's hardware acceleration is significantly faster than Gemini.
- ➡️ More reliable — no unexpected quota cuts during development.



### 🔴 Challenge 3: YouTubeTranscriptApi Breaking Change

> **Error:** `type object 'YouTubeTranscriptApi' has no attribute 'get_transcript'`

🚩 **The Problems** ------------------->
- ➡️ Library Update: Newer version removed the old `get_transcript()` class method.
- ➡️ App Crashed: The entire transcript pipeline stopped working after updating.

✅ **Solution** ------------>
- ➡️ Class Instantiation: Refactored the code to instantiate the YouTubeTranscriptApi class instead of calling static methods, preventing "AttributeError".
- ➡️ Modern Attribute Mapping: Updated the transcript processing loop to use .text attribute mapping, ensuring compatibility with the latest object-oriented API responses.

__________________________________________________________
### Project Screenshots
![Home Page](./Screenshot_1.png)
![Design Summary](./Web%20Page%20Design.jpg)

__________________________________________________________

## 👤 Author
**OA** 

⭐ **Star this repo if you found it helpful!** ⭐
