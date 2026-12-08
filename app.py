
import streamlit as st
import pandas as pd
import plotly.express as px
import json
import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Social Media Post Performance Analyzer",
    page_icon="📊",
    layout="wide"
)

BASE_DIR = Path(__file__).parent
load_dotenv(BASE_DIR / ".env")

REQUIRED_COLUMNS = [
    "post_id", "platform", "post_type", "posted_at",
    "caption", "likes", "comments", "shares"
]

PLATFORMS = ["Instagram", "LinkedIn", "X"]
POST_TYPES = ["Image", "Video", "Carousel", "Text"]


# ---------------- HELPER FUNCTIONS ----------------

def validate_data(df):
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]

    if missing:
        return False, f"Missing columns: {', '.join(missing)}"

    if df.empty:
        return False, "The uploaded CSV is empty."

    return True, ""


def prepare_data(df):
    df = df.copy()

    df["posted_at"] = pd.to_datetime(
        df["posted_at"], errors="coerce"
    )

    for col in ["likes", "comments", "shares"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(
        subset=["posted_at", "likes", "comments", "shares"]
    )

    df["likes"] = df["likes"].clip(lower=0)
    df["comments"] = df["comments"].clip(lower=0)
    df["shares"] = df["shares"].clip(lower=0)

    df["engagement_score"] = (
        df["likes"] + df["comments"] + df["shares"]
    )

    df["day"] = df["posted_at"].dt.day_name()
    df["hour"] = df["posted_at"].dt.hour
    df["day_hour"] = (
        df["day"] + " at " +
        df["hour"].astype(str).str.zfill(2) + ":00"
    )

    return df


def get_best_time(df):
    if df.empty:
        return None

    result = (
        df.groupby(["day", "hour"])["engagement_score"]
        .mean()
        .reset_index()
        .sort_values(
            ["engagement_score", "day", "hour"],
            ascending=[False, True, True]
        )
    )

    best = result.iloc[0]

    return (
        f"{best['day']} at "
        f"{int(best['hour']):02d}:00"
    )


def read_prompt(filename):
    path = BASE_DIR / "prompts" / filename

    if not path.exists():
        return None

    return path.read_text(encoding="utf-8")


def get_groq_client():
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        try:
            api_key = st.secrets.get("GROQ_API_KEY")
        except Exception:
            api_key = None

    if not api_key:
        return None

    return Groq(api_key=api_key)


def extract_json(response):
    response = response.strip()
    response = response.replace("```json", "").replace("```", "").strip()

    start = response.find("{")
    end = response.rfind("}")

    if start != -1 and end != -1:
        response = response[start:end + 1]
        return json.loads(response)

    start = response.find("[")
    end = response.rfind("]")

    if start != -1 and end != -1:
        response = response[start:end + 1]
        return json.loads(response)

    raise ValueError("No valid JSON found in AI response.")


def filter_numeric(data, column, condition, value):
    if condition == "Greater than":
        data = data[data[column] > value]

    elif condition == "Less than":
        data = data[data[column] < value]

    elif condition == "Equal to":
        data = data[data[column] == value]

    return data


# ---------------- APP TITLE ----------------

st.title("📊 Social Media Post Performance Analyzer")

st.write(
    "Analyze social media performance, discover successful "
    "posting patterns, and generate AI-powered post ideas."
)

st.divider()


# ---------------- CSV UPLOAD ----------------

st.header("1. Upload Social Media Dataset")

uploaded_file = st.file_uploader(
    "Upload your social_posts.csv file",
    type=["csv"]
)

use_sample = st.checkbox("Use sample dataset", value=True)

df = None

if uploaded_file is not None:
    try:
        raw_df = pd.read_csv(uploaded_file)
        valid, message = validate_data(raw_df)

        if valid:
            df = prepare_data(raw_df)
        else:
            st.error(message)

    except Exception as error:
        st.error(f"Unable to read CSV: {error}")

elif use_sample:
    sample_path = BASE_DIR / "data" / "social_posts.csv"

    if sample_path.exists():
        raw_df = pd.read_csv(sample_path)
        valid, message = validate_data(raw_df)

        if valid:
            df = prepare_data(raw_df)
        else:
            st.error(message)
    else:
        st.warning("Sample dataset not found in the data folder.")

if df is None:
    st.info("Upload a valid CSV or select the sample dataset.")
    st.stop()

if df.empty:
    st.warning("No valid records are available after cleaning.")
    st.stop()


# ---------------- DATA PREVIEW ----------------

st.header("2. Dataset Preview")

st.subheader("Complete Social Media Dataset")

preview_columns = [
    "post_id", "platform", "post_type",
    "posted_at", "caption", "likes",
    "comments", "shares", "engagement_score",
    "day", "day_hour", "hour"
]

# Display the complete dataset FIRST
st.dataframe(
    df[preview_columns],
    use_container_width=True,
    height=400
)

st.caption(f"Total valid records: {len(df)}")

st.divider()


# ---------------- SEARCH AND FILTERS ----------------

st.subheader("Search and Filter Dataset")

st.write(
    "Combine multiple filters to find specific social media posts."
)

# Search by Post ID and Caption
col1, col2 = st.columns(2)

with col1:
    post_id_search = st.text_input(
        "Search by Post ID",
        placeholder="Enter Post ID..."
    )

with col2:
    caption_search = st.text_input(
        "Search by Caption",
        placeholder="Enter caption keywords..."
    )


# Platform, Post Type and Day
col1, col2, col3 = st.columns(3)

with col1:
    platform_options = ["All Platforms"] + sorted(
        df["platform"].dropna().astype(str).unique().tolist()
    )

    selected_platform = st.selectbox(
        "Filter by Platform",
        platform_options
    )

with col2:
    post_type_options = ["All Post Types"] + sorted(
        df["post_type"].dropna().astype(str).unique().tolist()
    )

    selected_post_type = st.selectbox(
        "Filter by Post Type",
        post_type_options
    )

with col3:
    day_options = ["All Days"] + [
        day for day in [
            "Monday", "Tuesday", "Wednesday",
            "Thursday", "Friday", "Saturday", "Sunday"
        ]
        if day in df["day"].unique()
    ]

    selected_day = st.selectbox(
        "Filter by Day",
        day_options
    )


# Day and Hour
day_hour_options = ["All Day-Hour Slots"] + sorted(
    df["day_hour"].dropna().unique().tolist()
)

selected_day_hour = st.selectbox(
    "Filter by Day and Hour",
    day_hour_options
)


# Date Range
st.subheader("Filter by Posting Date")

date_col1, date_col2 = st.columns(2)

minimum_date = df["posted_at"].min().date()
maximum_date = df["posted_at"].max().date()

with date_col1:
    start_date = st.date_input(
        "From Date",
        value=minimum_date,
        min_value=minimum_date,
        max_value=maximum_date
    )

with date_col2:
    end_date = st.date_input(
        "To Date",
        value=maximum_date,
        min_value=minimum_date,
        max_value=maximum_date
    )


# Likes, Comments and Shares
st.subheader("Advanced Numeric Filters")

st.caption(
    "Choose a condition and enter a value. "
    "Select All if you do not want to apply that filter."
)

col1, col2, col3 = st.columns(3)

with col1:
    likes_condition = st.selectbox(
        "Likes Condition",
        ["All", "Greater than", "Less than", "Equal to"],
        key="likes_condition"
    )

    likes_value = st.number_input(
        "Likes Value",
        min_value=0.0,
        value=0.0,
        step=1.0,
        key="likes_value"
    )

with col2:
    comments_condition = st.selectbox(
        "Comments Condition",
        ["All", "Greater than", "Less than", "Equal to"],
        key="comments_condition"
    )

    comments_value = st.number_input(
        "Comments Value",
        min_value=0.0,
        value=0.0,
        step=1.0,
        key="comments_value"
    )

with col3:
    shares_condition = st.selectbox(
        "Shares Condition",
        ["All", "Greater than", "Less than", "Equal to"],
        key="shares_condition"
    )

    shares_value = st.number_input(
        "Shares Value",
        min_value=0.0,
        value=0.0,
        step=1.0,
        key="shares_value"
    )


# Engagement Score and Hour
col1, col2 = st.columns(2)

with col1:
    engagement_condition = st.selectbox(
        "Engagement Score Condition",
        ["All", "Greater than", "Less than", "Equal to"],
        key="engagement_condition"
    )

    engagement_value = st.number_input(
        "Engagement Score Value",
        min_value=0.0,
        value=0.0,
        step=1.0,
        key="engagement_value"
    )

with col2:
    hour_condition = st.selectbox(
        "Hour Condition",
        ["All", "Greater than", "Less than", "Equal to"],
        key="hour_condition"
    )

    hour_value = st.number_input(
        "Hour Value (0–23)",
        min_value=0,
        max_value=23,
        value=0,
        step=1,
        key="hour_value"
    )


# ---------------- APPLY ALL FILTERS ----------------

filtered_df = df.copy()

# Post ID Search
if post_id_search:
    filtered_df = filtered_df[
        filtered_df["post_id"].astype(str).str.contains(
            post_id_search,
            case=False,
            na=False
        )
    ]

# Caption Search
if caption_search:
    filtered_df = filtered_df[
        filtered_df["caption"].astype(str).str.contains(
            caption_search,
            case=False,
            na=False
        )
    ]

# Platform Filter
if selected_platform != "All Platforms":
    filtered_df = filtered_df[
        filtered_df["platform"] == selected_platform
    ]

# Post Type Filter
if selected_post_type != "All Post Types":
    filtered_df = filtered_df[
        filtered_df["post_type"] == selected_post_type
    ]

# Day Filter
if selected_day != "All Days":
    filtered_df = filtered_df[
        filtered_df["day"] == selected_day
    ]

# Day-Hour Filter
if selected_day_hour != "All Day-Hour Slots":
    filtered_df = filtered_df[
        filtered_df["day_hour"] == selected_day_hour
    ]

# Date Range Filter
if start_date > end_date:
    st.error("From Date cannot be later than To Date.")
    filtered_df = filtered_df.iloc[0:0]

else:
    filtered_df = filtered_df[
        (filtered_df["posted_at"].dt.date >= start_date)
        &
        (filtered_df["posted_at"].dt.date <= end_date)
    ]

# Numeric Filters
filtered_df = filter_numeric(
    filtered_df, "likes", likes_condition, likes_value
)

filtered_df = filter_numeric(
    filtered_df, "comments", comments_condition, comments_value
)

filtered_df = filter_numeric(
    filtered_df, "shares", shares_condition, shares_value
)

filtered_df = filter_numeric(
    filtered_df, "engagement_score",
    engagement_condition, engagement_value
)

filtered_df = filter_numeric(
    filtered_df, "hour", hour_condition, hour_value
)


# ---------------- FILTERED RESULTS ----------------

st.divider()

st.subheader("Filtered Dataset Results")

st.metric(
    "Matching Posts",
    len(filtered_df),
    delta=f"out of {len(df)} total posts"
)

if not filtered_df.empty:
    st.dataframe(
        filtered_df[preview_columns],
        use_container_width=True,
        height=500
    )
else:
    st.warning("No posts match your selected filters.")


# ---------------- SUMMARY METRICS ----------------

st.header("3. Performance Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Posts", len(df))
col2.metric("Total Likes", f"{int(df['likes'].sum()):,}")
col3.metric("Total Comments", f"{int(df['comments'].sum()):,}")
col4.metric("Total Shares", f"{int(df['shares'].sum()):,}")

col5, col6 = st.columns(2)

col5.metric(
    "Average Engagement",
    f"{df['engagement_score'].mean():.2f}"
)

col6.metric(
    "Total Engagement",
    f"{int(df['engagement_score'].sum()):,}"
)


# ---------------- BEST POSTING TIME ----------------

st.header("4. Best Posting Day and Time")

best_time = get_best_time(df)

if best_time:
    st.success(f"Best average engagement slot: {best_time}")

best_day = (
    df.groupby("day")["engagement_score"]
    .mean()
    .idxmax()
)

best_hour = (
    df.groupby("hour")["engagement_score"]
    .mean()
    .idxmax()
)

col1, col2 = st.columns(2)

col1.metric("Best Day", best_day)
col2.metric("Best Hour", f"{best_hour:02d}:00")


# ---------------- CHARTS ----------------

st.header("5. Performance Charts")

chart1, chart2 = st.columns(2)

with chart1:
    type_data = (
        df.groupby("post_type")["engagement_score"]
        .mean()
        .reset_index()
    )

    fig = px.bar(
        type_data,
        x="post_type",
        y="engagement_score",
        title="Average Engagement by Post Type",
        labels={
            "post_type": "Post Type",
            "engagement_score": "Average Engagement"
        }
    )

    st.plotly_chart(fig, use_container_width=True)

with chart2:
    day_data = (
        df.groupby("day")["engagement_score"]
        .mean()
        .reset_index()
    )

    fig = px.bar(
        day_data,
        x="day",
        y="engagement_score",
        title="Average Engagement by Day",
        labels={
            "day": "Day",
            "engagement_score": "Average Engagement"
        }
    )

    st.plotly_chart(fig, use_container_width=True)

hour_data = (
    df.groupby("hour")["engagement_score"]
    .mean()
    .reset_index()
)

fig = px.line(
    hour_data,
    x="hour",
    y="engagement_score",
    markers=True,
    title="Average Engagement by Posting Hour"
)

st.plotly_chart(fig, use_container_width=True)


# ---------------- TOP 10 POSTS ----------------

st.header("6. Top 10 Performing Posts")

top_posts = df.nlargest(10, "engagement_score")

st.dataframe(
    top_posts[
        [
            "post_id", "platform", "post_type",
            "caption", "likes", "comments",
            "shares", "engagement_score"
        ]
    ],
    use_container_width=True
)


# ---------------- GROQ AI ANALYSIS ----------------

st.header("7. AI Caption Pattern Analysis")

if st.button("Analyze Top Posts with AI"):
    try:
        client = get_groq_client()
        prompt = read_prompt("analysis_prompt.txt")

        if not client:
            st.error("Please configure your GROQ_API_KEY in the .env file.")
        elif not prompt:
            st.error("Analysis prompt file not found.")
        else:
            limited_data = top_posts[
                ["platform", "post_type", "caption", "engagement_score"]
            ].to_dict(orient="records")

            response = client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[
                    {"role": "system", "content": prompt},
                    {
                        "role": "user",
                        "content": json.dumps(limited_data)
                    }
                ],
                temperature=0.3
            )

            st.session_state["analysis"] = (
                response.choices[0].message.content
            )

    except Exception as error:
        st.error(f"AI analysis failed: {error}")

if "analysis" in st.session_state:
    st.write(st.session_state["analysis"])


# ---------------- AI POST IDEAS ----------------

st.header("8. Generate 5 New Post Ideas")

if st.button("Generate AI Post Ideas"):
    try:
        client = get_groq_client()
        prompt = read_prompt("idea_generation_prompt.txt")

        if not client:
            st.error("Please configure your GROQ_API_KEY in the .env file.")
        elif not prompt:
            st.error("Idea generation prompt file not found.")
        else:
            limited_data = top_posts[
                ["platform", "post_type", "caption", "engagement_score"]
            ].to_dict(orient="records")

            full_prompt = f"""
{prompt}

Pandas-computed best posting slot: {best_time}

Return exactly 5 ideas in JSON format:
{{
  "ideas": [
    {{
      "platform": "Instagram",
      "post_type": "Image",
      "caption": "Example caption",
      "best_time": "{best_time}"
    }}
  ]
}}
"""

            response = client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[
                    {"role": "system", "content": full_prompt},
                    {
                        "role": "user",
                        "content": json.dumps(limited_data)
                    }
                ],
                temperature=0.7
            )

            result = extract_json(
                response.choices[0].message.content
            )

            ideas = result.get("ideas", []) if isinstance(result, dict) else result

            if len(ideas) != 5:
                st.error("AI did not return exactly 5 ideas. Please try again.")
            else:
                valid_ideas = []

                for idea in ideas:
                    if (
                        idea.get("platform") in PLATFORMS
                        and idea.get("post_type") in POST_TYPES
                        and isinstance(idea.get("caption"), str)
                        and idea.get("caption").strip()
                        and idea.get("best_time") == best_time
                    ):
                        valid_ideas.append(idea)

                if len(valid_ideas) != 5:
                    st.error(
                        "AI returned invalid ideas or an incorrect best_time. "
                        "Please generate again."
                    )
                else:
                    st.session_state["ideas"] = valid_ideas

    except Exception as error:
        st.error(f"Idea generation failed: {error}")

if "ideas" in st.session_state:
    for index, idea in enumerate(st.session_state["ideas"], 1):
        with st.container(border=True):
            st.subheader(f"Idea {index}")
            st.write(f"**Platform:** {idea['platform']}")
            st.write(f"**Post Type:** {idea['post_type']}")
            st.write(f"**Best Time:** {idea['best_time']}")
            st.write(idea["caption"])
            st.code(idea["caption"], language=None)

st.divider()

st.caption("Social Media Post Performance Analyzer | AI-25")
