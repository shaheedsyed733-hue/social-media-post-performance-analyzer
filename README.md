# SYED SHAHEED — Generative AI Portfolio

**Course / Batch:** Generative AI Module — AI-25  
**GitHub:** [shaheedsyed733-hue](https://github.com/shaheedsyed733-hue)

## Portfolio

- [Five prompt templates](1-prompt-templates/)
- [AI coding work and bug fix](2-ai-coding/)
- [AI productivity samples](3-productivity/)
- [Individual AI mini-project](4-ai-mini-project/)
- [Reflection](5-reflection.md)

## Skills Learned

- Designing weak-to-strong prompts with explicit output requirements.
- Using Pandas for data cleaning, filtering, grouping, and engagement metrics.
- Building a Streamlit dashboard and visualizing data with Plotly.
- Integrating a Groq generative-AI API with validation and error handling.
- Testing AI-assisted features with normal, edge-case, and invalid inputs.
- Measuring prompt improvement and documenting results honestly.
- Applying responsible-AI checks for privacy, hallucinations, and data validation.

# Social Media Post Performance Analyzer

An AI-powered web application that analyzes social media post performance using Python, Streamlit, Pandas, Plotly, and the Groq API.

## Problem

Users need a quick, repeatable way to identify high-performing social-media posts and discover suitable post ideas without manually comparing large CSV datasets.

## Features

- Upload and preview social media datasets in CSV format.
- Validate required columns and invalid or empty data.
- Search and filter by post ID, caption, platform, post type, date, day, hour, and engagement values.
- Calculate likes, comments, shares, and engagement scores.
- Identify top posts and the best posting day and time.
- Display interactive performance charts.
- Analyze top-post caption patterns with Groq AI.
- Generate exactly five AI-powered post ideas with strict JSON validation.

## Technologies

- Python
- Streamlit
- Pandas
- Plotly
- Groq API
- python-dotenv

## Project Structure

```text
├── app.py
├── ai_json_utils.py
├── run.py
├── requirements.txt
├── test_ai_json_utils.py
├── data/
│   ├── social_posts.csv
│   └── generate_dataset.py
├── prompts/
│   ├── analysis_prompt.txt
│   └── idea_generation_prompt.txt
├── 1-prompt-templates/
├── 2-ai-coding/
├── 3-productivity/
├── 4-ai-mini-project/
└── 5-reflection.md
```

## Installation

```powershell
pip install -r requirements.txt
```

Create a `.env` file and add:

```text
GROQ_API_KEY=your_groq_api_key_here
```

Never upload a real API key to GitHub.

## Run

```powershell
python run.py
```

Or:

```powershell
streamlit run app.py
```

## AI Workflow

1. Pandas identifies the top 10 posts and computes the best posting slot.
2. Relevant post fields are sent to the Groq model.
3. The analysis prompt identifies caption and engagement patterns.
4. The idea prompt generates five original post ideas.
5. The app validates exactly five ideas and the pandas-computed best time.

## Testing

The app is tested with valid, empty, missing-column, zero-engagement, emoji-caption, invalid-date, filter, and AI-response cases. Results are recorded in [4-ai-mini-project/test-log.md](4-ai-mini-project/test-log.md).

The JSON bug fix has focused unit tests:

```powershell
python -m unittest test_ai_json_utils.py
```

## Responsible AI

- API keys remain local.
- Only necessary top-post fields are sent to the AI.
- Pandas performs the measured engagement and posting-time calculations.
- AI output is treated as a suggestion and is structurally validated.
- Users should verify generated captions before publishing.
