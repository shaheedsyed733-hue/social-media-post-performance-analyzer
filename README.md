
# Social Media Post Performance Analyzer

An AI-powered web application that analyzes social media post performance using Python, Streamlit, Pandas, and Groq API.

## Project Overview

The Social Media Post Performance Analyzer helps users understand how their social media posts perform across Instagram, LinkedIn, and X.

It provides engagement analysis, interactive dataset filters, visualizations, and AI-generated post ideas to help improve social media content.





https://github.com/user-attachments/assets/97fab770-b50b-4df7-9b05-bbfd962deb06







## Features

- Upload and preview social media datasets in CSV format.
- Validate uploaded datasets and required columns.
- Calculate engagement scores using Pandas.
- Identify the best-performing posting day and time.
- Search posts using Post ID and caption.
- Filter data by platform, post type, date, day, and other columns.
- Filter likes, comments, shares, engagement score, and hour.
- Visualize post performance using interactive charts.
- Identify top 10 performing posts.
- Use Groq AI to analyze caption patterns.
- Generate 5 AI-powered social media post ideas.
- Display generated post ideas with copy-caption options.

## Technologies Used

- Python
- Streamlit
- Pandas
- Plotly
- Groq API
- python-dotenv

## Project Structure

```text
social-media-post-performance-analyzer/
│
├── app.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
├── test-log.md
│
├── data/
│   └── social_posts.csv
│
└── Prompts/
    ├── analysis_prompt.txt
    └── idea_generation_prompt.txt
```

## Dataset Details

The application uses a CSV dataset containing social media post information.

The dataset includes:

- post_id
- platform
- post_type
- posted_at
- caption
- likes
- comments
- shares

Supported platforms:
- Instagram
- LinkedIn
- X

Supported post types:
- Image
- Video
- Carousel
- Text

## Installation and Setup

### 1. Clone the repository

```bash
https://github.com/shaheedsyed733-hue/social-media-post-performance-analyzer.git
```

### 2. Open the project folder

```bash
cd social-media-post-performance-analyzer
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Groq API key

Create a `.env` file in the project root directory.

Add your API key:

```text
GROQ_API_KEY=your_groq_api_key_here
```

Never upload your actual API key to GitHub.

### 5. Run the application

```bash
streamlit run app.py
```

The application will open in your web browser.

## AI Workflow

The application uses the Groq API for AI-powered features.

1. Pandas identifies the top 10 performing posts.
2. Relevant caption information is sent to the Groq model.
3. AI analyzes caption patterns such as length, hashtags, and questions.
4. AI generates five new post ideas based on the identified patterns.
5. The best posting time is determined using Pandas and checked against the AI response.

**AI Model:** openai/gpt-oss-120b

## Testing

The application is tested with different dataset conditions, including:

- Normal social media posts.
- Zero engagement values.
- Emoji-only captions.
- Different platforms and post types.
- Search and filter combinations.
- Invalid or empty datasets.
- AI response handling.

Refer to `test-log.md` for test cases and results.

## Responsible AI

- API keys are stored locally and are not included in the repository.
- Only necessary post information is shared with the AI model.
- AI-generated suggestions are intended as recommendations.
- Dataset calculations and engagement metrics are handled using Pandas.

## Future Improvements

- Add more social media platforms.
- Support larger datasets.
- Improve AI-generated content recommendations.
- Add downloadable analysis reports.
- Enhance dashboard visualizations.

## Author

Developed as part of the T.I.M.E. Placement Training Mini-Project.

**Assignment:** AI-25  
**Project:** Social Media Post Performance Analyzer
