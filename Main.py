from Frontend.GUI import (
GraphicalUserInterface,
SetAssistantStatus,
ShowTextToScreen,
TempDirectoryPath,
SetMicrophoneStatus,
AnswerModifier,
QueryModifier,
GetMicrophoneStatus,
GetAssistantStatus)
from Backend.Model import FirstLayerDMM
#from Backend.ImageGeneration import *
from Backend.RealtimeSearchEngine import RealtimeSearchEngine
from Backend.Automation import Automation
from Backend.SpeechToText import SpeechRecognition
from Backend.Chatbot import ChatBot
from Backend.TextToSpeech import TextToSpeech
from dotenv import dotenv_values
from asyncio import run
from time import sleep
import subprocess
import threading
import json
import os
# Load environment variables
env_vars = dotenv_values(".env")
Username = env_vars.get("Username")
Assistantname = env_vars.get("Assistantname")
DefaultMessage = f'''{Username} : Hello {Assistantname}, how are you?
{Assistantname} : Welcome {Username}. I am doing well. How may I help you?'''
subprocesses = []
Functions = ["open", "close", "play", "system", "content", "google search", "youtube search"]

def ShowDefaultChatIfNoChats():
      with open(r'Data\ChatLog.json',"r", encoding='utf-8') as file:
            needs_default = len(file.read())<5
      if needs_default:
            with open(TempDirectoryPath('Database.data'), 'w', encoding='Utf-8') as file:
                    file.write("")

            with open(TempDirectoryPath('Responses.data'), 'w', encoding='Utf-8') as file:
                    file.write(DefaultMessage)
def ReadChatlogJson():
      with open(r'Data\ChatLog.json', 'r', encoding='utf-8') as file:
            chatlog_data = json.load(file)
      return chatlog_data
def ChatLogIntegration():
      json_data = ReadChatlogJson()
      formatted_chatlog = ""
      for entry in json_data:
            if entry["role"] == "user":
                  formatted_chatlog += f"User: {entry['content']}\n"
            elif entry["role"] == "assistant":
                  formatted_chatlog += f"Assistant: {entry['content']}\n"
      formatted_chatlog = formatted_chatlog.replace("User",Username + " ")
      formatted_chatlog = formatted_chatlog.replace("Assistant",Assistantname + " ")

      with open(TempDirectoryPath("Database.data"), 'w', encoding='Utf-8') as file:
            file.write(AnswerModifier(formatted_chatlog))
def ShowChatsOnGUI():
      File = open(TempDirectoryPath('Database.data'),"r", encoding='utf-8')
      Data = File.read()
      if len(str(Data))>0:
            lines = Data.split('\n')
            result = '\n'.join(lines)
            File.close()
            File = open(TempDirectoryPath('Responses.data'), "w", encoding='Utf-8')
            File.write(result)
            File.close()
def InitialExecution():
    #"""Prepare system before starting AI assistant."""
      SetMicrophoneStatus("False")
      ShowTextToScreen("")
      ShowDefaultChatIfNoChats()
      ChatLogIntegration()
      ShowChatsOnGUI()

InitialExecution()
def MainExecution():
    #"""Main AI execution loop handling speech recognition and task execution."""
      TaskExecution = False
      ImageExecution = False
      ImageGenerationQuery = ""

      SetAssistantStatus("Listening ...")
      Query = SpeechRecognition()
      ShowTextToScreen(f"{Username} : {Query}")
      SetAssistantStatus("Thinking ...")
      Decision = FirstLayerDMM(Query)

      print("")
      print(f"Decision: {Decision}")
      print("")

      G = any([i for i in Decision if i.startswith("general")])
      R = any([i for i in Decision if i.startswith("realtime")])

      Mearged_query = " and ".join(
          [" ".join(i.split()[1:]) for i in Decision if i.startswith("general") or i.startswith("realtime")]
      )

      for queries in Decision:
            lowered_query = queries.lower()
            if lowered_query.startswith("generate"):
                  # Remove the leading "generate" keyword and any commas that break downstream parsing
                  cleaned_query = queries[len("generate"):].strip()
                  cleaned_query = cleaned_query.lstrip("image").strip() if cleaned_query.lower().startswith("image") else cleaned_query
                  cleaned_query = cleaned_query.replace(",", " ")
                  if cleaned_query:
                        ImageGenerationQuery = cleaned_query
                        ImageExecution = True

      for queries in Decision:
            if TaskExecution == False:
                  if any(queries.startswith(func) for func in Functions):
                        run(Automation(list(Decision)))
                        TaskExecution = True

      if ImageExecution == True and ImageGenerationQuery:
          
            with open(r"Frontend\Files\ImageGeneration.data", "w") as file:
                  file.write(f"{ImageGenerationQuery},True")

            try:
                  p1 = subprocess.Popen(['python', r"Backend\ImageGeneration.py"],
                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                        stdin=subprocess.PIPE, shell=False)
                  subprocesses.append(p1)

            except Exception as e:
                  print(f"Error starting ImageGeneration.py: {e}")

      if G and R or R:
            
            SetAssistantStatus("Searching ...")
            Answer = RealtimeSearchEngine(QueryModifier(Mearged_query))
            ShowTextToScreen(f"{Assistantname} : {Answer}")
            SetAssistantStatus("Answering ...")
            TextToSpeech(Answer)
            return True
      else:
            for Queries in Decision:
              
                  if "general" in Queries:
                        SetAssistantStatus("Thinking ...")
                        QueryFinal = Queries.replace("general ", "")
                        Answer = ChatBot(QueryModifier(QueryFinal))
                        ShowTextToScreen(f"{Assistantname} : {Answer}")
                        SetAssistantStatus("Answering ...")
                        TextToSpeech(Answer)
                        return True

                  elif "realtime" in Queries:
                        SetAssistantStatus("Searching ...")
                        QueryFinal = Queries.replace("realtime ", "")
                        Answer = RealtimeSearchEngine(QueryModifier(QueryFinal))
                        ShowTextToScreen(f"{Assistantname} : {Answer}")
                        SetAssistantStatus("Answering ...")
                        TextToSpeech(Answer)
                        return True

                  elif "exit" in Queries:
                        QueryFinal = "Okay, Bye!"
                        Answer = ChatBot(QueryModifier(QueryFinal))
                        ShowTextToScreen(f"{Assistantname} : {Answer}")
                        SetAssistantStatus("Answering ...")
                        TextToSpeech(Answer)
                        SetAssistantStatus("Answering ...")
                        os._exit(1)
def FirstThread():
    #"""Continuously check assistant status and execute main function when needed."""
    while True:
        CurrentStatus = GetMicrophoneStatus()
        if CurrentStatus == "True":
            MainExecution()
        else:
            AIStatus = GetAssistantStatus()
            if "Available ..." in AIStatus:
                sleep(0.1)
            else:
                SetAssistantStatus("Available ...")
def SecondThread():
    """Run GUI in a separate thread."""
    GraphicalUserInterface()
if __name__ == "__main__":
   ## thread1=threading.Thread(target=FirstThread )
    thread2 = threading.Thread(target=FirstThread, daemon=True)
    #thread1.start()
    thread2.start()
    SecondThread()