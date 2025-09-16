import os
import subprocess
from dotenv import load_dotenv, set_key
import google.generativeai as genai

# Global variable for the current model
CURRENT_MODEL = 'gemini-1.5-flash'

def get_api_key():
    """
    Get the Google API key from the .env file.
    If the key is not found, prompt the user for it.
    """
    # Create .env file if it doesn't exist
    if not os.path.exists(".env"):
        with open(".env", "w") as f:
            pass

    load_dotenv()
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("Google API key not found.")
        api_key = input("Please enter your Google API key: ")
        set_key(".env", "GOOGLE_API_KEY", api_key)
        print("API key saved to .env file.")
    return api_key

def get_ai_suggestion(query):
    """
    Get a shell command suggestion from the Gemini AI.
    """
    global CURRENT_MODEL
    try:
        model = genai.GenerativeModel(CURRENT_MODEL)
        response = model.generate_content(f"Convert the following natural language query into a shell command: '{query}'")
        return response.text.strip()
    except Exception as e:
        return f"Error getting AI suggestion: {e}"


def main():
    """
    Main function for the Gemini Terminal.
    """
    global CURRENT_MODEL
    # Change to the gemini_terminal directory
    if os.path.basename(os.getcwd()) != 'gemini_terminal':
        os.chdir('gemini_terminal')

    api_key = get_api_key()
    if not api_key:
        print("No API key provided. Exiting.")
        return

    genai.configure(api_key=api_key)

    print("Welcome to Gemini Terminal!")
    print("You can enter any shell command, or type 'exit' to quit.")
    print("To use the AI, start your query with 'ai '.")
    print("To switch AI model, use 'ai model [flash|pro]'. Current model: " + CURRENT_MODEL)


    while True:
        try:
            command = input(f"[{os.getcwd()}]> ")
            if not command:
                continue
            if command.lower() == "exit":
                break

            if command.lower().startswith('ai model '):
                model_name = command.split(' ')[-1]
                if model_name == 'flash':
                    CURRENT_MODEL = 'gemini-1.5-flash'
                    print(f"Switched to {CURRENT_MODEL}")
                elif model_name == 'pro':
                    CURRENT_MODEL = 'gemini-1.5-pro'
                    print(f"Switched to {CURRENT_MODEL}")
                else:
                    print(f"Unknown model: {model_name}. Available models: flash, pro.")
                continue

            if command.lower().startswith('ai '):
                query = command[3:]
                suggestion = get_ai_suggestion(query)
                # clean up the suggestion
                if suggestion.startswith('`') and suggestion.endswith('`'):
                    suggestion = suggestion[1:-1]

                print(f"Suggested command: {suggestion}")
                execute = input("Execute this command? (y/n): ")
                if execute.lower() == 'y':
                    command = suggestion
                else:
                    continue

            # Special handling for 'cd' command
            if command.lower().startswith('cd '):
                try:
                    directory = command.split(' ', 1)[1]
                    os.chdir(directory)
                except IndexError:
                    # 'cd' with no argument, go to home directory
                    os.chdir(os.path.expanduser('~'))
                except FileNotFoundError as e:
                    print(f"cd: no such file or directory: {getattr(e, 'filename', directory)}")
                continue


            result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
            if result.stdout:
                print(result.stdout)
            if result.stderr:
                print(result.stderr)

        except subprocess.CalledProcessError as e:
            print(e.stderr)
        except KeyboardInterrupt:
            print("\nExiting Gemini Terminal.")
            break

if __name__ == "__main__":
    main()
