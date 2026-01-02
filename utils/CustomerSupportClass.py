from groq import Groq
from mem0 import MemoryClient
from dotenv import load_dotenv
from datetime import datetime, timedelta
import os
import re
import json

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
MEM0_API_KEY = os.getenv("MEM0_API_KEY")

class CustomerSupportAIAgent:
    def __init__(self):
        try:
            self.memory = MemoryClient(api_key=MEM0_API_KEY)
        except Exception as e:
            raise RuntimeError(f"Failed to initialize memory: {e}")

        self.client = Groq(api_key=GROQ_API_KEY)
        self.app_id = "customer-support"

    def handle_query(self, query, user_id=None):
        try:
            filters = {"AND": [{"user_id": user_id}]}
            relevant_memories = self.memory.search(query=query, version="v2", filters=filters)

            context = f"Relevant past information about {user_id}:\n"
            if relevant_memories:
                for data in relevant_memories:
                    context += f"- {data['memory']}\n"
            

            full_prompt = f"Here is some context: {context}\nThis is query from user: {query}. response in a proper way with least words possible."

            with open("company.json", "r", encoding="utf-8") as file:
                companydata = json.load(file)
            with open("company.json", "r", encoding="utf-8") as file:
                companydata = json.load(file)
            with open("company.json", "r", encoding="utf-8") as file:
                companydata = json.load(file)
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

            self.memory.add(messages, user_id=user_id)
            return answer
        except Exception as e:
            raise RuntimeError(f"Error handling query: {e}")
        
        
    
    def connect_customer(self, user_id: str, jsondata) -> dict | None:
        # Get the customer profile from our database
        
        # Lets add it to the memory
        print()
        print()
        print()
        print(jsondata.items())
        print()
        print()
        print()
        for key, value in jsondata.items():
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
        

    def generate_synthetic_data(self, user_id: str):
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

            content = response.choices[0].message.content
            json_match = re.search(r'```json\\n(.*?)\\n```', content, re.DOTALL)
            json_string = json_match.group(1) if json_match else content

            customer_data = json.loads(json_string)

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
            raise RuntimeError(f"Failed to generate synthetic data: {e}")

    def get_memories(self, user_id=None):
        try:
            return self.memory.get_all(user_id=user_id)
        except Exception as e:
            raise RuntimeError(f"Failed to retrieve memories: {e}")

    def clear_memory(self, user_id=None):
        try:
            self.memory.delete_all(user_id=user_id)
        except Exception as e:
            raise RuntimeError(f"Failed to clear memory: {e}")
