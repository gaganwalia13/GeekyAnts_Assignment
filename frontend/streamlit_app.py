import streamlit as st
import requests
import json
from typing import List, Dict

# Page config
st.set_page_config(
    page_title="HR Resource Query Chatbot",
    page_icon="🤖",
    layout="wide"
)

# API endpoint
API_BASE = "http://localhost:8000"

def call_chat_api(message: str) -> Dict:
    """Call the chat API"""
    try:
        response = requests.post(
            f"{API_BASE}/chat",
            json={"message": message},
            headers={"Content-Type": "application/json"}
        )
        return response.json()
    except Exception as e:
        st.error(f"Error connecting to API: {str(e)}")
        return None

def display_employee_card(employee: Dict):
    """Display employee information in a card format"""
    with st.container():
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.markdown(f"**{employee['name']}**")
            st.markdown(f"*{employee['experience_years']} years experience*")
            
            # Skills
            skills_text = ", ".join(employee['skills'][:6])
            if len(employee['skills']) > 6:
                skills_text += f" + {len(employee['skills']) - 6} more"
            st.markdown(f"**Skills:** {skills_text}")
            
            # Recent projects
            projects_text = ", ".join(employee['projects'][:3])
            if len(employee['projects']) > 3:
                projects_text += "..."
            st.markdown(f"**Projects:** {projects_text}")
        
        with col2:
            # Availability status
            if employee['availability'] == 'available':
                st.success("✅ Available")
            else:
                st.warning("⚠️ Busy")
        
        st.markdown("---")

def main():
    st.title("🤖 HR Resource Query Chatbot")
    st.markdown("Find the right employees for your projects using natural language queries!")
    
    # Sidebar with example queries
    with st.sidebar:
        st.header("💡 Example Queries")
        example_queries = [
            "Find Python developers with 3+ years experience",
            "Who has worked on healthcare projects?",
            "Suggest people for a React Native project",
            "Find developers who know AWS and Docker",
            "I need someone experienced with machine learning",
            "Show me available frontend developers"
        ]
        
        for query in example_queries:
            if st.button(query, key=query):
                # For st.chat_input, we need to trigger a rerun and set a flag
                st.session_state.example_query = query
                st.rerun()
    
    # Initialize session state
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    if 'input_key' not in st.session_state:
        st.session_state.input_key = 0
    
    # Use st.chat_input for a modern chat interface
    with st.container():
        st.markdown("---") # Add a separator for a cleaner look
        
        # Chat input only
        user_input = st.chat_input("Ask a question...")

    # Process query from chat_input or example query
    query_to_process = None
    
    # Check if an example query was clicked
    if 'example_query' in st.session_state:
        query_to_process = st.session_state.example_query
        del st.session_state.example_query  # Clear the flag
    elif user_input:
        query_to_process = user_input
    
    if query_to_process:
        # Add user message
        st.session_state.messages.append({"role": "user", "content": query_to_process})
        
        # Call API
        with st.spinner("Searching for employees..."):
            result = call_chat_api(query_to_process)
        
        if result:
            # Add assistant response
            st.session_state.messages.append({
                "role": "assistant", 
                "content": result['response'],
                "employees": result['matched_employees']
            })
        
        # st.chat_input handles the clearing, so we don't need the dynamic key anymore
        st.rerun()
    
    # Display chat history with clear button on the right
    col1, col2 = st.columns([4, 1])
    with col1:
        st.markdown("## 💬 Chat History")
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)  # Add spacing to align with text
        if st.button("🗑️ Clear", type="primary", use_container_width=True, key="clear_chat_history"):
            st.session_state.messages = []
            st.rerun()
    
    if not st.session_state.messages:
        st.info("👋 Start by asking a question about our employees!")
    
    # Create a container for chat messages - show newest conversation first
    chat_container = st.container()
    
    with chat_container:
        # Group messages into conversations and show newest conversation first
        conversations = []
        current_conversation = []
        
        for message in st.session_state.messages:
            if message["role"] == "user":
                if current_conversation:
                    conversations.append(current_conversation)
                current_conversation = [message]
            else:
                current_conversation.append(message)
        
        if current_conversation:
            conversations.append(current_conversation)
        
        # Show conversations in reverse order (newest first)
        for conversation in reversed(conversations):
            for message in conversation:
                if message["role"] == "user":
                    with st.chat_message("user"):
                        st.write(message["content"])
                else:
                    with st.chat_message("assistant"):
                        st.markdown(message["content"])
                        
                        # Display matched employees if any
                        if "employees" in message and message["employees"]:
                            st.markdown("### 👥 Matched Employees:")
                            for employee in message["employees"]:
                                display_employee_card(employee)

if __name__ == "__main__":
    main()