# 🏡 Gruha Alankara — Setup Guide

## Prerequisites
- Python 3.9+
- pip

---

## 1. Install Dependencies

```bash
cd gruha_alankara
pip install -r requirements.txt
```

---

## 2. Configure Environment (Optional but Recommended)

Create a `.env` file in the project root:

```env
SECRET_KEY=your-very-secret-key-change-this
HF_API_KEY=your_huggingface_token_here
```

**Getting a Hugging Face API Key (Free):**
1. Sign up at https://huggingface.co
2. Go to Settings → Access Tokens
3. Create a new token with "read" permission
4. Paste it as `HF_API_KEY` above

> Without HF_API_KEY, the app runs in **demo mode** — it applies a styled color overlay instead of real AI generation. All other features work fully.

---

## 3. Run the App

```bash
python app.py
```

Then open: **http://localhost:5000**

---

## 4. First Use

1. Click **"Start Designing Free"** or go to `/signup`
2. Create an account
3. Click **"+ New Design"** on the dashboard
4. Upload a room photo
5. Choose a style (Modern / Traditional Indian / Minimalist / Luxury)
6. Click **"Upload & Generate Design"**
7. View your AI-redesigned room, analysis, furniture recommendations
8. Give feedback to refine, or download the PDF report

---

## Project Structure

```
gruha_alankara/
├── app.py                   # Flask app factory + entry point
├── requirements.txt
├── models/
│   └── models.py            # SQLAlchemy models (User, DesignProject, DesignVersion)
├── routes/
│   ├── auth.py              # Login / Signup / Logout
│   ├── main.py              # Dashboard / History
│   ├── design.py            # Upload / Generate / Result / Download
│   └── chat.py              # AI Chatbot
├── utils/
│   ├── room_analyzer.py     # Room image analysis (PIL-based)
│   ├── image_gen.py         # Hugging Face Stable Diffusion integration
│   └── report_gen.py        # PDF report generation (ReportLab)
├── templates/
│   ├── base.html
│   ├── index.html           # Landing page
│   ├── dashboard.html
│   ├── history.html
│   ├── chat.html
│   ├── auth/
│   │   ├── login.html
│   │   └── signup.html
│   └── design/
│       ├── upload.html      # New design form
│       ├── process.html     # Generate + iterate
│       └── result.html      # Full result + report
└── static/
    ├── css/main.css
    ├── js/main.js
    ├── uploads/             # User-uploaded room photos
    └── outputs/             # Generated images + PDF reports
```

---

## Features

| Feature | Status |
|---|---|
| User Auth (Login/Signup/Session) | ✅ |
| Room Image Upload | ✅ |
| Style Selection (4 styles) | ✅ |
| AI Room Analysis | ✅ |
| Image Generation (HF API) | ✅ (demo mode without key) |
| Design Iteration with Feedback | ✅ |
| Version History per Project | ✅ |
| Furniture Recommendations | ✅ |
| Budget Planner | ✅ |
| PDF Report Download | ✅ |
| AI Chatbot Assistant | ✅ |
| Design History | ✅ |
| CSRF Protection | ✅ |

---

## Extending with a Real AI Model (Advanced)

To use a better model, edit `utils/image_gen.py` and change the API_URL to:
- `stabilityai/stable-diffusion-xl-base-1.0` (better quality)
- `Lykon/dreamshaper-8` (great for interiors)
- Any img2img model on Hugging Face

Or swap to **Replicate API** for highest quality:
```python
import replicate
output = replicate.run("adirik/interior-design", input={"image": ..., "prompt": ...})
```
