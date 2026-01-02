# Code for memory add, updation and deletion
from mem0 import MemoryClient
import os
from dotenv import load_dotenv
load_dotenv()

data = "Hey, I am Anurag Upadhyay"
answer = "Hello Anurag, how can I help you?"

MEM0_API_KEY = os.getenv("MEM0_API_KEY")
memclient = MemoryClient(api_key=MEM0_API_KEY)

user_id = "anurag_upadhyay"

# Add a memory
messages = [
            {"role": "user", "content": data},
            {"role": "assistant", "content": answer}
]
add_query_result = memclient.add(messages, user_id=user_id)

print("############# Add query result #################")
print(add_query_result)
print()

msg = [
    {"role": "user", "content": "Well I like machines."},
    {"role": "assistant", "content": "That's great! Machines are fascinating."}
]
memclient.add(msg, user_id=user_id)



print("####### All memories ###########")
all_memories = memclient.get_all(user_id=user_id)
print(all_memories)
print()

# Search for a memory
search_query = "What is my name?"
search_result = memclient.search(search_query, user_id=user_id)
print("################ Search query result ##################")
print(search_result[0])
print()


# Update a memory
update_query = "Well My name is Satyam Upadhyay."
msg = [
    {"role": "user", "content": update_query},
    {"role": "assistant", "content": "Okay, Satyam. How can I assist you?"}
]

update_result = memclient.update(search_result[0]['id'], update_query)
print("################ Update query result ##################")
print(update_result)
print()

print("####### All memories after update ###########")
all_memories = memclient.get_all(user_id=user_id)
print(all_memories)
print()

# Search for the updated memory
search_query = "What is my name?"
search_result = memclient.search(search_query, user_id=user_id)
print("################ Search query result ##################")
print(search_result[0])
print()


# Add deletion of a memory
