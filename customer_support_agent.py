import streamlit as st
from groq import Groq
import os
import re
import json
from datetime import datetime, timedelta

from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
MEM0_API_KEY = os.getenv("MEM0_API_KEY")

from mem0 import MemoryClient

# Set up the Streamlit App
st.title("AI Customer Support Agent with Memory 🛒")
st.caption("Chat with a customer support assistant who remembers your past interactions.")

# Set the OpenAI API key
# GROQ_API_KEY = st.text_input("Enter Groq API Key", type="password")

class CustomerSupportAIAgent:
    def __init__(self):
        # Initialize Mem0 with Qdrant as the vector store
        try:
            memclient = MemoryClient(api_key=MEM0_API_KEY)
            self.memory = memclient
        except Exception as e:
            st.error(f"Failed to initialize memory: {e}")
            st.stop()  # Stop execution if memory initialization fails

        self.client = Groq(api_key=GROQ_API_KEY)
        self.app_id = "customer-support"

    def handle_query(self, query, user_id=None):
        try:
            # Search for relevant memories
            filters={
                "AND": [
                    {
                        "user_id": user_id
                    }
                    ]
                }
            relevant_memories = self.memory.search(query=query,
                                                   version="v2",
                                                   filters = filters
                                                   )
            st.write("Memory Search Results:", relevant_memories)  # Debugging output

            context = f"Relevant past information about {user_id}:\n"
            if relevant_memories:
                for data in relevant_memories:
                    context += f"- {data["memory"]}\n"

            full_prompt = f"Here is some context: {context}\nThis is query from user: {query}. response in a proper way with least words possible."
            
            with open("company.json", "r", encoding="utf-8") as file:
                companydata = json.load(file)
            
            response = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                        {"role": "system", "content": f"You are a customer support AI agent for arcai.engineer, {companydata}"},
                        {"role": "user", "content": full_prompt}
                    ],
            )
            
            answer = response.choices[0].message.content

            messages = [
                {"role": "user", "content": query},
                {"role": "assistant", "content": answer}
            ]
            
            add_query_result = self.memory.add(messages, user_id=user_id)
            # add_answer_result = self.memory.add(answer, user_id=user_id, metadata={"app_id": self.app_id, "role": "assistant"})

            st.write("Memory Add Result :", add_query_result)
            # st.write("Memory Add Result (Answer):", add_answer_result)

            return answer
        except Exception as e:
            st.error(f"An error occurred while handling the query: {e}")
            return "Sorry, I encountered an error. Please try again later."

    def get_memories(self, user_id=None):
        try:
            # Retrieve all memories for a user
            return self.memory.get_all(user_id=user_id)
        except Exception as e:
            st.error(f"Failed to retrieve memories: {e}")
            return None

    def clear_memory(self, user_id=None):
        try:
            # Clear all memories for a user
            self.memory.delete_all(user_id=user_id)
            st.success("Memory cleared successfully!")
        except Exception as e:
            st.error(f"Failed to clear memory: {e}")

    
    def connect_customer(self, user_id: str, jsonfile) -> dict | None:
        # Get the customer profile from our database
        try:
            # lets load the json file
            with open("customer_profile.json") as file:
                customer_profile = json.load(file)
        except FileNotFoundError:
            return {"error":"File not found"}

        # Lets add it to the memory
        for key, value in customer_profile.items():
            if isinstance(value, list):
                for item in value:
                    self.memory.add(
                        json.dumps(item), 
                        user_id=user_id, 
                        metadata={"app_id": self.app_id, "role": "system"}
                    )
            else:
                self.memory.add(
                    f"{key}: {json.dumps(value)}", 
                    user_id=user_id, 
                    metadata={"app_id": self.app_id, "role": "system"}
                )
        
        return {
            "message": f"Customer {user_id} added to memory."
        }
        

    def generate_synthetic_data(self, user_id: str) -> dict | None:
        try:
            today = datetime.now()
            order_date = (today - timedelta(days=10)).strftime("%B %d, %Y")
            expected_delivery = (today + timedelta(days=2)).strftime("%B %d, %Y")

            prompt = f"""Generate a detailed customer profile and order history for a TechGadgets.com customer with ID {user_id}. Include:
            1. Customer name and basic info
            2. A recent order of a high-end electronic device (placed on {order_date}, to be delivered by {expected_delivery})
            3. Order details (product, price, order number)
            4. Customer's shipping address
            5. 2-3 previous orders from the past year
            6. 2-3 customer service interactions related to these orders
            7. Any preferences or patterns in their shopping behavior

            Format the output as a JSON object."""

            response = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": "You are a data generation AI that creates realistic customer profiles and order histories. Always respond with valid JSON."},
                    {"role": "user", "content": prompt}
                ]
            )

            # Extract response content
            content = response.choices[0].message.content  # ✅ Corrected

            # Remove Markdown JSON formatting
            json_match = re.search(r'```json\n(.*?)\n```', content, re.DOTALL)
            json_string = json_match.group(1) if json_match else content  # ✅ Handles cases where there's no markdown block

            # Parse JSON
            try:
                customer_data = json.loads(json_string)
            except json.JSONDecodeError as e:
                st.error(f"Failed to parse generated JSON: {e}")
                return None

            # Store in memory
            for key, value in customer_data.items():
                if isinstance(value, list):
                    for item in value:
                        self.memory.add(
                            json.dumps(item), 
                            user_id=user_id, 
                            metadata={"app_id": self.app_id, "role": "system"}
                        )
                else:
                    self.memory.add(
                        f"{key}: {json.dumps(value)}", 
                        user_id=user_id, 
                        metadata={"app_id": self.app_id, "role": "system"}
                    )

            return customer_data
        
        except Exception as e:
            st.error(f"Failed to generate synthetic data: {e}")
            return None

# Initialize the CustomerSupportAIAgent
support_agent = CustomerSupportAIAgent()

# Sidebar for customer ID and memory view
st.sidebar.title("Enter your Customer ID:")
previous_customer_id = st.session_state.get("previous_customer_id", None)
customer_id = st.sidebar.text_input("Enter your Customer ID")

if customer_id != previous_customer_id:
    st.session_state.messages = []
    st.session_state.previous_customer_id = customer_id
    st.session_state.customer_data = None

# Add button to generate synthetic data
if st.sidebar.button("Generate Synthetic Data"):
    if customer_id:
        with st.spinner("Generating customer data..."):
            st.session_state.customer_data = support_agent.generate_synthetic_data(customer_id)
        if st.session_state.customer_data:
            st.sidebar.success("Synthetic data generated successfully!")
        else:
            st.sidebar.error("Failed to generate synthetic data.")
    else:
        st.sidebar.error("Please enter a customer ID first.")

if st.sidebar.button("View Customer Profile"):
    if st.session_state.customer_data:
        st.sidebar.json(st.session_state.customer_data)
    else:
        st.sidebar.info("No customer data generated yet. Click 'Generate Synthetic Data' first.")

if st.sidebar.button("View Memory Info"):
    if customer_id:
        memories = support_agent.get_memories(user_id=customer_id)
        if memories:
            st.sidebar.write(f"Memory for customer **{customer_id}**:")
            st.sidebar.write(f"Memory {memories}")
            if memories and "results" in memories:
                for memory in memories["results"]:
                    if "memory" in memory:
                        st.write(f"- {memory['memory']}")
        else:
            st.sidebar.info("No memory found for this customer ID.")
    else:
        st.sidebar.error("Please enter a customer ID to view memory info.")
    
if st.sidebar.button("Clear Memory"):
    if customer_id:
        st.session_state.messages = []
        st.session_state.customer_data = None
        
        support_agent.clear_memory(user_id=customer_id)
        st.sidebar.success("Memory cleared successfully!")
    else:
        st.sidebar.error("Please enter a customer ID to clear memory.")

# Initialize the chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display the chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Accept user input
query = st.chat_input("How can I assist you today?")

if query and customer_id:
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.markdown(query)

    # Generate and display response
    with st.spinner("Generating response..."):
        answer = support_agent.handle_query(query, user_id=customer_id)

    # Add assistant response to chat history
    st.session_state.messages.append({"role": "assistant", "content": answer})
    with st.chat_message("assistant"):
        st.markdown(answer)

elif not customer_id:
    st.error("Please enter a customer ID to start the chat.")

