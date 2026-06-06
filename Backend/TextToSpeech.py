import pygame  # For handling audio playback
import random  # For generating random choices
import asyncio  # For asynchronous operations
import edge_tts  # For text-to-speech functionality
import os  # For file path handling
from dotenv import dotenv_values  # For reading environment variables from a dotenv file

# Load environment variables from a dotenv file
env_vars = dotenv_values(".env")
AssistantVoice = env_vars.get("AssistantVoice", "en-US-JennyNeural")  # Default to a voice if not provided

# Asynchronous function to convert text to an audio file
async def TextToAudioFile(text: str) -> None:
    file_path = os.path.join("Data", "speech.mp3")  # Define the path for the speech file

    if os.path.exists(file_path):  # Check if the file already exists
        os.remove(file_path)  # Remove it to avoid overwriting errors


   #try:
        # Create Communicate object to generate speech
        communicate = edge_tts.Communicate(text, AssistantVoice, pitch="+5Hz", rate="+13%")
        await communicate.save(file_path)  # Save the generated speech as an MP3 file
    #except Exception as e:
    #    raise RuntimeError(f"Failed to generate audio: {e}")

# Function to manage text-to-speech (TTS) functionality
def TTS(Text: str, func=lambda r=None: True) -> bool:
    retries = 3  # Maximum retries for the TTS loop
    while retries > 0:
        try:
            # Convert text to an audio file asynchronously
            asyncio.run(TextToAudioFile(Text))

            # Initialize pygame mixer for audio playback if not already initialized
            if not pygame.mixer.get_init():
                pygame.mixer.init()

            # Load the generated speech file into pygame mixer
            audio_path = os.path.join("Data", "speech.mp3")
            pygame.mixer.music.load(audio_path)
            pygame.mixer.music.play()  # Play the audio

            # Loop until the audio is done playing or the function stops
            while pygame.mixer.music.get_busy():
                if func() is False:  # Check if the external function returns False
                    break
                pygame.time.Clock().tick(10)  # Limit the loop to 10 ticks per second

            return True  # Return True if the audio played successfully

        except Exception as e:  # Handle any exception during the process
            print(f"Error in TTS: {e}")
            retries -= 1  # Decrement the retry count

        finally:
            try:
                func(False)  # Signal the end of TTS
                pygame.mixer.music.stop()  # Stop the audio playback
                pygame.mixer.quit()  # Quit the pygame mixer
            except Exception as e:
                print(f"Error during cleanup: {e}")

    return False  # Return False if retries are exhausted

# Function to manage text-to-speech with additional responses for long text
def TextToSpeech(Text: str, func=lambda r=None: True):
    Data = str(Text).split(".")  # Split the text by periods into a list of sentences

    # List of predefined responses for cases where the text is too long
    responses = [
        "The rest of the result has been printed to the chat screen, kindly check it out sir.",
        "The rest of the text is now on the chat screen, sir, please check it.",
        "You can see the rest of the text on the chat screen, sir.",
        "The remaining part of the text is now on the chat screen, sir.",
        "Sir, you'll find more text on the chat screen for you to see.",
        "The rest of the answer is now on the chat screen, sir.",
        "Sir, please look at the chat screen, the rest of the answer is there.",
        "You'll find the complete answer on the chat screen, sir.",
        "The next part of the text is on the chat screen, sir.",
        "Sir, please check the chat screen for more information.",
        "There's more text on the chat screen for you, sir.",
        "Sir, take a look at the chat screen for additional text.",
        "You'll find more to read on the chat screen, sir.",
        "Sir, check the chat screen for the rest of the text.",
        "The chat screen has the rest of the text, sir.",
        "There's more to see on the chat screen, sir, please look.",
        "Sir, the chat screen holds the continuation of the text.",
        "You'll find the complete answer on the chat screen, kindly check it out sir.",
        "Please review the chat screen for the rest of the text, sir.",
        "Sir, look at the chat screen for the complete answer."
    ]
    # If the text is very long (more than 4 sentences and 250 characters), add a response message
    if len(Data) > 4 and len(Text) >= 250:
        #truncated_text = " ".join(sentences[:2]) + ". " + random.choice(responses)
        #TTS(truncated_text, func)
        TTS(" ".join(Text.split(".")[0:2]) + "." + random.choice(responses), func)
    else:  # Otherwise, just play the whole text
        TTS(Text, func)

# Main execution loop
if __name__ == "__main__":
    try:
        os.makedirs("Data", exist_ok=True)  # Ensure the Data folder exists
        while True:
            # Prompt the user for input and pass it to TextToSpeech function
            TextToSpeech(input("Enter the text: "))
    except KeyboardInterrupt:
        print("Exiting program.")
    finally:
        if pygame.mixer.get_init():
            pygame.mixer.quit()

                                                 