import random
import streamlit as st

from dotenv import load_dotenv
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from querymancer.agent import ask, create_history
from querymancer.config import Config
from querymancer.models import create_llm
from querymancer.tools import get_available_tools, with_sql_cursor


load_dotenv()


LOADING_MESSAGES = [
    "Consulting the ancient tomes of SQL wisdom...",
    "Casting query spells on your database...",
    "Summoning data from the digital realms...",
    "Deciphering your request into database runes...",
    "Brewing a potion of perfect query syntax...",
    "Channeling the power of database magic...",
    "Translating your words into the language of tables...",
    "Waving my SQL wand to fetch your results...",
    "Performing database divination...",
    "Aligning the database stars for optimal results...",
    "Consulting with the database spirits...",
    "Transforming natural language into database incantations...",
    "Peering into the crystal ball of your database...",
    "Opening a portal to your data dimension...",
    "Enchanting your request with SQL magic...",
    "Invoking the ancient art of query optimization...",
    "Reading between the tables to find your answer...",
    "Conjuring insights from your database depths...",
    "Weaving a tapestry of joins and filters...",
    "Preparing a feast of data for your consideration..."
]


# -------------------------------------------------------
# MODEL
# -------------------------------------------------------

@st.cache_resource(show_spinner=False)
def get_model() -> BaseChatModel:
    llm = create_llm(Config.MODEL)
    llm = llm.bind_tools(get_available_tools())
    return llm


# -------------------------------------------------------
# LOAD CSS
# -------------------------------------------------------

def load_css(css_file):
    with open(css_file) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


# -------------------------------------------------------
# PAGE CONFIG
# -------------------------------------------------------

st.set_page_config(
    page_title="Querymancer",
    page_icon="🧙",
    layout="centered",
    initial_sidebar_state="collapsed",
)


load_css("assets/style.css")

st.header("Querymancer")
st.subheader("Talk to your database using natural language")


# -------------------------------------------------------
# SIDEBAR
# -------------------------------------------------------

with st.sidebar:
    st.write("### Database Information")

    st.write(f"Database: {Config.DB_NAME}")
    st.write(f"Host: {Config.DB_HOST}")
    try:
        with with_sql_cursor() as cursor:
            cursor.execute("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
            """)

            tables = [row[0] for row in cursor.fetchall()]

        st.write("**Tables:**")

        for table in tables:
            st.write(f"- {table}")

    except Exception as e:
        st.write(f"Error fetching tables: {e}")


# -------------------------------------------------------
# SESSION STATE
# -------------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = create_history()


# -------------------------------------------------------
# DISPLAY CHAT HISTORY
# -------------------------------------------------------

for message in st.session_state.messages:

    if isinstance(message, SystemMessage):
        continue

    is_user = isinstance(message, HumanMessage)

    avatar = "🧑" if is_user else "🤖"

    with st.chat_message("user" if is_user else "assistant", avatar=avatar):
        st.markdown(message.content)


# -------------------------------------------------------
# CHAT INPUT
# -------------------------------------------------------

if prompt := st.chat_input("Type your message..."):

    with st.chat_message("user", avatar="🧑"):
        st.session_state.messages.append(HumanMessage(prompt))
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="🤖"):

        message_placeholder = st.empty()

        with st.status(random.choice(LOADING_MESSAGES), state="running"):

            response = ask(prompt, st.session_state.messages, get_model())

        message_placeholder.markdown(response)

        st.session_state.messages.append(AIMessage(response))