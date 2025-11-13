from groq import Groq  # Importing the groq library to use its API.
from json import load, dump  # Importing functions to read and write JSON files.
import datetime  # Importing the datetime module for real-time date and time information.
from dotenv import dotenv_values  # Importing dotenv_values to read environment variables from a .env file.


# Load environment variables from the .env file.
env_vars = dotenv_values(".env")

# Retrieve specific environment variables for username, assistant name, and API key
Username = env_vars.get("Username")
Assistantname = env_vars.get("Assistantname")
GroqAPIKey = env_vars.get("GroqAPIKey")


# Debugging: Check if any env variable is None
#print(f"DEBUG: Username={Username}, Assistantname={Assistantname}, GroqAPIKey={'SET' if GroqAPIKey else 'None'}")

# Check for missing environment variables
#if not Username or not Assistantname or not GroqAPIKey:
#    raise ValueError("ERROR: One or more environment variables are missing in .env file!")

# Initialize the Groq client using the provided API key.
client = Groq(api_key=GroqAPIKey)

# Initialize an empty list to store chat messages.
messages = []

# Define a system message that provides context to the AI chatbot about its role and behavior.
System = f"""Hello, I am {Username}, You are a very accurate and advanced AI chatbot named {Assistantname} which also has real-time up-to-date information from the internet.
*** Do not tell time until I ask, do not talk too much, just answer the question.***
*** Reply in only English, even if the question is in Hindi, reply in English.***
*** Do not provide notes in the output, just answer the question and never mention your training data. ***
"""

# Debugging: Ensure System is set correctly
#print(f"DEBUG: System message set:\n{System}")

# A list of system instructions for the chatbot.
SystemChatBot = [
    {"role": "system", "content": System}
]

# Attempt to load the chat log from a JSON file.
try:
    with open(r"Data\ChatLog.json", "r") as f:
        messages = load(f)
except FileNotFoundError:
    # If the file doesn't exist, create an empty JSON file to store chat logs.
    with open(r"Data\ChatLog.json", "w") as f:
        dump([], f)

# Function to get real-time date and time information.
def RealtimeInformation():
    current_date_time = datetime.datetime.now()
    day = current_date_time.strftime("%A")
    date = current_date_time.strftime("%d")
    month = current_date_time.strftime("%B")
    year = current_date_time.strftime("%Y")
    hour = current_date_time.strftime("%H")
    minute = current_date_time.strftime("%M")
    second = current_date_time.strftime("%S")

    #Format the information into a string
    data = f"Please use this real-time information if needed,\n"
    data += f"Day: {day}\nData: {data}\nMonth: {month}\nYear: {year}\n"
    data += f"Time: {hour} hours :{minute} minutes :{second} seconds.\n"
    return data 

    # Ensure the data is always a string
    #return (
    #    f"Please use this real-time information if needed,\n"
    #    f"Day: {day}\nDate: {date}\nMonth: {month}\nYear: {year}\n"
    #    f"Time: {hour} hours :{minute} minutes :{second} seconds.\n"
    #)

# Function to modify the chatbot's response for better formatting.
def AnswerModifier(Answer):
    if not Answer:  # Ensure Answer is not None
        return "ERROR: No response received from the AI."
    lines = Answer.split('\n')
    non_empty_lines = [line for line in lines if line.strip()]
    modified_answer = '\n'.join(non_empty_lines)
    return modified_answer

# Main chatbot function to handle user queries.
def ChatBot(Query):
    """This function sends the user's query to the chatbot and returns the AI's response."""
    try:
        # Load the existing chat log from the JSON file.
        with open(r"Data\ChatLog.json", "r") as f:
            messages = load(f)

        # Append the user's query to the messages list.
        messages.append({"role": "user", "content": f"{Query}"})

        # Make a request to the Groq API for a response.
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=SystemChatBot + [{"role": "system", "content": RealtimeInformation()}] + messages,
            max_tokens=1024,
            temperature=0.4,
            top_p=1,
            stream=True,
            stop=None
        )

        # Debugging: Print the API response
        #print("DEBUG: API Response:", completion)
        Answer = ""
        # Handle NoneType case
        
        #for chunk in completion:
        #    if hasattr(chunk, "choices") and chunk.choices:
        #        Answer += chunk.choices[0].delta.content or ""  # Ensure no None values
        for chunk in completion:
            if chunk.choices[0].delta.content:
                Answer += chunk.choices[0].delta.content

        Answer = Answer.replace("</s>", "")  # Clean up unwanted tokens

        # Debugging: Ensure Answer is not empty
        #print(f"DEBUG: Chatbot Response: {Answer}")

        #if not Answer.strip():  # If Answer is empty after stripping whitespace
        #   return "ERROR: AI did not generate a response."

        # Append the chatbot's response to the messages list.
        messages.append({"role": "assistant", "content": Answer})

        # Save the updated chat log to the JSON file.
        with open(r"Data\ChatLog.json", "w") as f:
            dump(messages, f, indent=4)

        return AnswerModifier(Answer)

    except Exception as e:
        print(f"Error: {e}")
        with open(r"Data\ChatLog.json", "w") as f:
            dump([], f, indent=4)
        return ChatBot(Query)  # Retry the Query after resetting the log.

# Main program entry point.
if __name__ == "__main__":
    while True:
        user_input = input("Enter your Question: ")  # Prompt the user for a question.
        print(ChatBot(user_input))  # Call the chatbot function and print its response.
