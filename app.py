
import os
import html
import streamlit as st
from datetime import date, datetime
from dotenv import load_dotenv

# Load API keys
load_dotenv()

# Import existing project modules
from synapse.components.get_news import NewsScraper
from synapse.components.generate_pdf import GeneratePDF

from synapse.config.config import SynapseConfig


# Page configuration
st.set_page_config(
    page_title="Synapse Daily",
    page_icon="🧠",
    layout="wide"
)


# Custom CSS
st.markdown("""
<style>
.main {
    background-color: #f5f7fb;
}

.header {
    padding: 25px;
    background: linear-gradient(120deg, #172554, #2563eb);
    border-radius: 15px;
    color: white;
    margin-bottom: 25px;
}

.header h1 {
    font-size: 38px;
    margin-bottom: 5px;
}

.header p {
    font-size: 16px;
}

.stButton button {
    width: 100%;
    border-radius: 10px;
    height: 45px;
    font-weight: bold;
}

.news-card {
    background: white;
    padding: 20px;
    border-radius: 12px;
    margin-bottom: 15px;
    border: 1px solid #e5e7eb;
}
</style>
""", unsafe_allow_html=True)


# Initialize session state
if "news_data" not in st.session_state:
    st.session_state.news_data = []

if "pdf_path" not in st.session_state:
    st.session_state.pdf_path = None


# Sidebar
st.sidebar.title("🧠 Synapse Daily")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "About Project"]
)

st.sidebar.markdown("---")
st.sidebar.caption("AI Powered News Intelligence")


if page == "Dashboard":

    # Header
    st.markdown("""
    <div class="header">
        <h1>🧠 Synapse Daily</h1>
        <p>Your Intelligent AI News Summarization Platform</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("📊 Dashboard")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Articles Fetched", len(st.session_state.news_data))

    with col2:
        st.metric(
            "API Status",
            "Connected" if (
                os.getenv("GUARDIAN_API_KEY")
                and os.getenv("GEMINI_API_KEY")
            ) else "Missing Keys"
        )

    with col3:
        st.metric(
            "PDF Status",
            "Generated" if st.session_state.pdf_path else "Not Generated"
        )

    st.markdown("---")

    # Date selection
    st.subheader("📅 Select News Date")

    selected_date = st.date_input(
        "Choose a date",
        value=date.today(),
        max_value=date.today()
    )

    formatted_date = selected_date.strftime("%Y-%m-%d")

    # Fetch News
    st.subheader("📰 Fetch AI News")

    if st.button("🔍 Fetch Latest News", type="primary"):

        if not os.getenv("GUARDIAN_API_KEY"):
            st.error("Guardian API key missing in .env file.")

        elif not os.getenv("GEMINI_API_KEY"):
            st.error("Gemini API key missing in .env file.")

        else:
            with st.spinner("Fetching news and generating AI summaries..."):

                try:
                    scraper = NewsScraper()
                    news = scraper.extract(formatted_date)

                    if news:
                        st.session_state.news_data = news
                        st.session_state.pdf_path = None

                        st.success(
                            f"Successfully fetched {len(news)} articles!"
                        )

                    else:
                        st.session_state.news_data = []
                        st.error(
                            "No news found or fetching failed. "
                            "Please check your API keys and logs."
                        )

                except Exception as e:
                    st.error(f"Error fetching news: {e}")

    # Display News
    if st.session_state.news_data:

        st.markdown("---")
        st.subheader("📰 Fetched News Articles")

        for index, article in enumerate(
            st.session_state.news_data, start=1
        ):

            with st.container(border=True):

                st.markdown(f"### {index}. {article.get('title', 'Untitled')}")

                st.write(
                    article.get("summary", "Summary not available")
                )

                if article.get("url"):
                    st.link_button(
                        "Read Original Article",
                        article["url"]
                    )

        st.markdown("---")

        # Generate PDF
        st.subheader("📄 Generate PDF Report")

        if st.button("📥 Generate PDF", type="primary"):

            with st.spinner("Creating your PDF report..."):

                try:
                    pdf = GeneratePDF(formatted_date)
                    pdf.coverpage()

                    for article in st.session_state.news_data:

                        title = html.escape(
                            str(article.get("title", "Untitled"))
                        )

                        summary = html.escape(
                            str(article.get("summary", ""))
                        ).replace("\n", "<br/>")

                        pdf.innerpage(title, summary)

                    pdf.save_pdf()

                    st.session_state.pdf_path = pdf.filename

                    st.success("PDF generated successfully!")

                except Exception as e:
                    st.error(f"PDF generation failed: {e}")

        # Download PDF
        if st.session_state.pdf_path:

            pdf_path = st.session_state.pdf_path

            if os.path.exists(pdf_path):

                with open(pdf_path, "rb") as file:

                    st.download_button(
                        label="⬇️ Download PDF Report",
                        data=file.read(),
                        file_name=os.path.basename(pdf_path),
                        mime="application/pdf",
                        type="primary"
                    )

                st.info(f"PDF saved at: {pdf_path}")


elif page == "About Project":

    st.title("ℹ️ About Synapse Daily")

    st.write("""
    Synapse Daily is an AI-powered news summarization platform.

    It uses:

    - Python for backend development
    - Guardian API for fetching news
    - Gemini AI for intelligent summarization
    - BeautifulSoup for extracting article content
    - ReportLab for PDF generation
    - Streamlit for the interactive web interface

    The application fetches technology and AI-related news,
    summarizes articles using Generative AI and generates
    downloadable PDF reports.
    """)

    st.success("Welcome to Synapse Daily!")
