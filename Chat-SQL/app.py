import streamlit as st
from pathlib import Path
from langchain.agents import create_sql_agent
from langchain.sql_database import SQLDatabase
from langchain.agents.agent_types import AgentType
from langchain.callbacks import StreamlitCallbackHandler
from langchain.agents.agent_toolkits import SQLDatabaseToolkit
from sqlalchemy import create_engine
import sqlite3
from langchain_groq import ChatGroq
import os
from dotenv import load_dotenv
from urllib.parse import quote_plus #bcoz my sql password contains @ so we need to encode it

load_dotenv()

st.set_page_config(page_title="Langchain: Chat with SQL DB")
st.title("Langchain:Chat with SQL DB")

LOCALDB = "USE_LOCALDB"
MYSQL = "USE_MYSQL"

##Radio options
radio_opt = ["Use SQLlite3 DataBase --Student.db","Connect to your SQL Database"]

selected_opt = st.sidebar.radio(label="Choose the DB which you want to chat!",options=radio_opt)

if radio_opt.index(selected_opt)==1:
    db_uri = MYSQL
    mysql_host = st.sidebar.text_input("Provide My SQL Host")
    mysql_user = st.sidebar.text_input("MYSQL User")
    mysql_password = st.sidebar.text_input("MYSQL Password",type="password")
    mysql_db = st.sidebar.text_input("My SQL database")
else:
    db_uri = LOCALDB

api_key = st.sidebar.text_input(label="GROQ API Key",type="password")

if not db_uri:
    st.info("Please enter the database information and uri")

if not api_key:
    st.info("Please add the groq api key!")


##LLM Model
llm = ChatGroq(groq_api_key=api_key,model="meta-llama/llama-4-scout-17b-16e-instruct",streaming=True)

#Caching means that if you call configure_db() multiple times with the same arguments, it won’t recreate the database connection every time — it will reuse the previous one.
@st.cache_resource(ttl="2h")
def configure_db(db_uri,mysql_host=None,mysql_user=None,mysql_password=None,mysql_db=None):
    if db_uri == LOCALDB:
        dbfilepath = (Path(__file__).parent/"student.db").absolute()
        #Uses Python’s pathlib to build the absolute path to a file named student.db.
        #Path(__file__).parent → the folder where the current script file is located.
        #.absolute() → converts it into a full absolute path.
        print(dbfilepath)
        creator = lambda: sqlite3.connect(f"file:{dbfilepath}?model=ro",uri=True) #tells SQLite that you’re passing a URI-style connection string, not just a filename.
        return SQLDatabase(create_engine("sqlite:///",creator=creator),sample_rows_in_table_info=0)
    elif db_uri == MYSQL:
        if not (mysql_host and mysql_user and mysql_password and mysql_db):
            st.error("Please provide all Mysql connection details")
            st.stop()
        encoded_password = quote_plus(mysql_password)
        return SQLDatabase(create_engine(f"mysql+mysqlconnector://{mysql_user}:{encoded_password}@{mysql_host}/{mysql_db}"),sample_rows_in_table_info=0
        )

if db_uri == MYSQL:
    db = configure_db(db_uri,mysql_host,mysql_user,mysql_password,mysql_db)
else:
    db = configure_db(db_uri)

## toolkit
toolkit = SQLDatabaseToolkit(db=db,llm=llm)

agent = create_sql_agent(
    llm=llm,
    toolkit=toolkit,
    verbose=True,
    agent_type=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
    # handle_parsing_errors=True 
)

if "messages" not in st.session_state or st.sidebar.button("Clear Message History"):
    st.session_state["messages"] = [{"role":"assistant","content":"How can I help you?"}]

for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

user_query = st.chat_input(placeholder="Ask anything from the database")

if user_query:
    st.session_state.messages.append({"role":"user","content":user_query})
    st.chat_message("user").write(user_query)

    with st.chat_message("assistant"):
        streamlit_callback = StreamlitCallbackHandler(st.container())
        response = agent.run(
            user_query,
            callbacks=[streamlit_callback]
        )
        st.session_state.messages.append({"role":"assistant","content":response})
        st.write(response)