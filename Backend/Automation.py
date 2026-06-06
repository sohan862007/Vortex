#Import required libraries 
from AppOpener import close, open as appopen # Import functions to open and close apps. 
from webbrowser import open as webopen # Import web browser functionality. 
from pywhatkit import search, playonyt #Import functions for Google search and YouTube playback. 
from dotenv import dotenv_values # Import dotenv to manage environment variables. 
from bs4 import BeautifulSoup # Import BeautifulSoup for parsing HTML content. 
from rich import print # Import rich for styled console output. 
from groq import Groq # Import Groq for Al chat functionalities. 
import webbrowser # Import webbrowser for opening URLS. 
import subprocess # Import subprocess for interacting with the system. 
import requests # Import requests for making HTTP requests. 
import keyboard # Import keyboard for keyboard-related actions. 
import asyncio # Import asyncio for asynchronous programming. 
import os #Import os for operating system functionalities. 

# Load environment variables from the .env file. 
env_vars = dotenv_values(".env") 
GroqAPIKey = env_vars.get("GroqAPIKey") # Retrieve the Groq API key.
GroqModel = env_vars.get("GroqModel", "llama-3.1-8b-instant")

# Define CSS classes for parsing specific elements in HTML content.
classes = ["zCubwf", "hgKElc", "LTKOO sY7ric", "Z0LcW", "gsrt vk_bk FzvWSb YwPhnf", "pclqee", "tw-Data-text tw-text-small tw-ta",
            "IZ6rdc", "O5uR6d LTKOO", "vlzY6d", "webanswers-webanswers_table__webanswers-table", "dDoNo ikb4Bb gsrt", "sXLaOe", 
            "LWkfKe", "VQF4g", "qv3Wpe", "kno-rdesc", "SPZz6b"] 

# Define a user-agent for making web requests. 
useragent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/100.0.4896.75 Safari/537.36'

# Initialize the Gro client with the API key. 
client = Groq(api_key=GroqAPIKey)

# Predefined professional responses for user interactions. 
professional_responses = [ 
    "Your satisfaction is my top priority; feel free to reach out if there's anything else I can help you with.", 
    "I'm at your service for any additional questions or support you may need-don't hesitate to ask.",
]

# List to store chatbot messages. 
messages = []

# System message to provide context to the chatbot.
SystemChatBot = [{"role": "system", "content": f"Hello, I am {os.environ['Username']}, You're a content writer.You have to write content like lette"}] 
                  
# Function to perform a google search.
def GoogleSearch(Topic):
    search(Topic) # use pywhatkit's search function to perform a google search.
    return True # indicate success

# functions to generate content using ai and save it to a file.
def Content(topic):

    # nested function to open a file in notepad.
    def OpenNotepad(File):
        default_text_editor = 'notepad.exe' # default text editor.
        subprocess.Popen([default_text_editor, File]) # open the file in notepad.

    # nested function to generate content using the aichatbot.
    def ContentWriterAI(prompt):
        messages.append({"role": "user", "content": f"{prompt}"}) # add the user's prompt to messages.

        completion = client.chat.completions.create(
            model =GroqModel, # specify the ai model
            messages=SystemChatBot + messages, # include system instructions and chat history.
            max_tokens=2048, # limit the maximum tokens in the response.
            temperature=0.7, #adjust response randomness.
            top_p=1, # use nucleus sampling for response diversity.
            stream=True, # enable streaming response.
            stop=None # allow  the model to determine stopping conditions.
        )

        Answer = "" # initilize an empty string for the response.

        # Process streamed response chunks.
        for chunk in completion:
            if chunk.choices[0].delta.content: # check for content in the current chunk.
                Answer += chunk.choices[0].delta.content # append the content to the answer.

        Answer = Answer.replace('</s>', "") # remove unwanted tokens from the response.
        messages.append({"role": "assistant", "content": Answer}) # Add the AI's response to messages.
        return Answer

    topic = topic.strip()
    if topic.lower().startswith("content "):
        topic = topic[8:].strip()
    if not topic:
        return False

    ContentByAI = ContentWriterAI(topic) # Generate content using ai.

    sanitized_topic = topic.lower().replace(" ", "_")

    # Save the generated content to a text file.
    with open(rf"Data\{sanitized_topic}.txt", "w",encoding="utf-8") as file:
        file.write(ContentByAI) # write the conent to the file           

    OpenNotepad(rf"Data\{sanitized_topic}.txt") # open the file in notepad 
    return True # indicate success

# function to search for a topic on youtube .
def YouTubeSearch(Topic):
    Url4Search = f"https://www.youtube.com/results?search_query={Topic}"  # construct the Youtube search URL
    webbrowser.open(Url4Search) # open the search URL in a web browser.
    return True #indicate success.

# function to play a video on youtube.
def PlayYoutube(query): 
    playonyt(query)  # Use pywhatkit's playonyt function to play the video.
    return True # indicate success.


# function to open an application or a relevant web page.
def OpenApp(app, sess=requests.session()):

    try:
        appopen(app, match_closest=True, output=True, throw_error=True) # attempt to open the app
        return True # indicate success.
    
    except:
        # nested function to extract links from the html content.
        def extract_links(html):
            if html is None:
                return []
            soup = BeautifulSoup(html, 'html.parser') # parser the html content.
            links = soup.find_all('a', {'jsname': 'UWckNb'}) # find relevent links.
            return [link.get('href') for link in links if link.get('href')] # Return the lnks.
        
        # Nested function to perform a google search and retrive html.
        def search_google(query):
            url = f"https://www.google.com/search?q={query}"  # construct the google search url.
            headers = {"User-Agent": useragent} # use the predefined user-argument.
            response = sess.get(url, headers=headers) # return the get requests.

            if response.status_code == 200:
                return response.text # return the html content.
            else:
                print("Failed to retrieve search results. ") # print an error message.
            return None
            
        
        html = search_google(app) # perform the google search.

        if html:
            extracted_links = extract_links(html)
            if extracted_links:
                webopen(extracted_links[0]) # open the link in a web browser.

        return True # indicate success.
# function to class an application.
def CloseApp(app):

    if "Chrome" in app:
        pass # skip if the app is chrome.
    else:
        try:
            close(app, match_closest=True, output=True, throw_error=True) # attempt to close the app.
            return True # Indicate success.
        except:
            return False # Indicate failure.       
# function to execute system 
def System(command):

    # Nested function to mute the system volume
    def mute():
        keyboard.press_and_release("Volume mute") #stimulate the mute key press

    # Nested function to unmute the system volume
    def unmute():
        keyboard.press_and_release("Volume mute") #stimulate the unmute key press

    # Nested function to increase the system volume
    def volume_up():
        keyboard.press_and_release("volume up")  # stimulate the volume up key press

    # Nested function to decrease the system volume
    def volume_down():
        keyboard.press_and_release("volume down") # stimulate the volume down key press

    # Execute the appropriate command.
    if command == "mute":
        mute()
    elif command == "unmute":
        unmute()
    elif command == "volume_up":
        volume_up()
    elif command == "volume_down":
        volume_down()

    return True # indicate success.

# Asynchronous function to translate and execute user commands.
async def TranslateAndExecute(commands: list[str]):

    funcs = [] # List to store asynchronous task 

    for command in commands:
        if not command:
            continue

        normalized_command = command.strip()
        lower_command = normalized_command.lower()

        if lower_command.startswith("open"): # Handle "open" commands

           if lower_command in ("open it", "open file"):  #ignore specific commands
               continue

           target = normalized_command[len("open"):].strip()
           if target:
               fun = asyncio.to_thread(OpenApp, target)
               funcs.append(fun)

        elif lower_command.startswith("general"):
            pass

        elif lower_command.startswith("real time"):
            pass 

        elif lower_command.startswith("close"):
             target = normalized_command[len("close"):].strip()
             if target:
                 fun = asyncio.to_thread(CloseApp, target)
                 funcs.append(fun)

        elif lower_command.startswith("play"):
            query = normalized_command[len("play"):].strip()
            if query:
                fun = asyncio.to_thread(PlayYoutube, query)
                funcs.append(fun)

        elif lower_command.startswith("content"): # handle content commands
            topic = normalized_command[len("content"):].strip() # schedule content creation.
            if topic:
                fun = asyncio.to_thread(Content, topic)
                funcs.append(fun)

        elif lower_command.startswith("google search"): # handle google search commands.
            query = normalized_command[len("google search"):].strip()
            if query:
                fun=asyncio.to_thread(GoogleSearch, query)  # schedule google search
                funcs.append(fun)

        elif lower_command.startswith("youtube search"): # handle youtube search commands.
            query = normalized_command[len("youtube search"):].strip()
            if query:
                fun=asyncio.to_thread(YouTubeSearch, query)  # schedule youtube search
                funcs.append(fun)  

        elif lower_command.startswith("system"): # handle system commands.
            command_text = normalized_command[len("system"):].strip()
            if command_text:
                fun=asyncio.to_thread(System, command_text)  # schedule system command
                funcs.append(fun)   

        else:
            print(f"No Function Found. For {command}") # print an error for unrecognised commands

    results = await asyncio.gather(*funcs)  # execute all task Concurrently

    for result in results: # process the results.
        if isinstance(result, str):
            yield result
        else:
            yield result

# asynchronous function tSo automate command execution.
async def Automation(commands: list[str]):
    async for result in TranslateAndExecute(commands): # Translate and execute commands
        pass 

    return True # indicate success                   
                                         

