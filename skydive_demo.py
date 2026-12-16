import os
import time
import pyautogui
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import ServerError, ClientError

# 1. Load API key and configure safety failsafe
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Move mouse rapidly to any screen corner to abort immediately
pyautogui.FAILSAFE = True
SCREEN_WIDTH, SCREEN_HEIGHT = pyautogui.size()

# Primary model + automatic fallback if 503/429 occurs
MODELS = ["gemini-4-hydrogen", "gemini-3.8-flash", "gemini-3.5-flash-lite"]

# 2. Define desktop control tools for Gemini
def click_at(x: int, y: int, reason: str) -> str:
    """Clicks at normalized coordinates (0-1000 scale) on the screen."""
    real_x = int((x / 1000) * SCREEN_WIDTH)
    real_y = int((y / 1000) * SCREEN_HEIGHT)
    print(f"[ACTION] Clicking ({real_x}, {real_y}) -> {reason}")
    pyautogui.moveTo(real_x, real_y, duration=0.3)
    pyautogui.click()
    time.sleep(0.8)
    return f"Clicked at ({real_x}, {real_y}) - {reason}"

def type_text(text: str, press_enter: bool = False) -> str:
    """Types text at the current cursor location."""
    print(f"[ACTION] Typing: '{text}' (Enter={press_enter})")
    pyautogui.write(text, interval=0.04)
    if press_enter:
        time.sleep(0.3)
        pyautogui.press("enter")
        time.sleep(1.5)
    return f"Typed '{text}' (Enter={press_enter})"

def press_hotkey(keys: list[str]) -> str:
    """Presses a key or keyboard shortcut, e.g. ['win', 'r'] or ['ctrl', 's']."""
    print(f"[ACTION] Hotkey: {keys}")
    pyautogui.hotkey(*keys)
    time.sleep(1.0)
    return f"Pressed {keys}"

def task_complete(summary: str) -> str:
    """Call this when the user's goal has been achieved."""
    print(f"\n[DONE] {summary}")
    return "DONE"

def generate_with_fallback(contents, config):
    """Tries models in order if one hits 503 high demand or 429 rate limits."""
    for model_name in MODELS:
        try:
            return client.models.generate_content(
                model=model_name,
                contents=contents,
                config=config,
            )
        except (ServerError, ClientError) as e:
            if "503" in str(e) or "429" in str(e):
                print(f"[WARN] {model_name} busy/limited, switching to next model...")
                time.sleep(1.0)
                continue
            raise
    raise RuntimeError("All fallback models are currently unavailable.")

# 3. Main Observe -> Decide -> Act Loop
def run_skydive_agent(goal: str, max_steps: int = 10):
    system_prompt = (
        "You are a desktop computer-use agent like OpenAI Skydive. "
        "Look at the current screenshot and call ONLY ONE tool for the immediate next step. "
        "All screen coordinates use a normalized 0 to 1000 grid where (0,0) is top-left "
        "and (1000,1000) is bottom-right. On Windows, pressing ['win', 'r'] to open the Run "
        "dialog is the fastest, most reliable way to launch apps like notepad. "
        "Call `task_complete` only after you visually verify on the screenshot that the goal is finished."
    )

    tools = [click_at, type_text, press_hotkey, task_complete]
    action_history = []

    for step in range(1, max_steps + 1):
        print(f"\n--- Step {step}/{max_steps} ---")
        screenshot = pyautogui.screenshot()

        history_text = "\n".join(action_history) if action_history else "None yet."
        prompt = (
            f"User Goal: {goal}\n"
            f"Actions taken so far:\n{history_text}\n\n"
            "Look at the screenshot and choose the single next tool call."
        )

        config = types.GenerateContentConfig(
            system_instruction=system_prompt,
            tools=tools,
            temperature=0.0,
            automatic_function_calling=types.AutomaticFunctionCallingConfig(
                disable=True
            ),
        )

        response = generate_with_fallback([screenshot, prompt], config)

        # Execute ONLY the first tool call returned by Gemini
        if response.function_calls:
            call = response.function_calls[0]
            fn_name = call.name
            args = call.args

            if fn_name == "click_at":
                result = click_at(**args)
            elif fn_name == "type_text":
                result = type_text(**args)
            elif fn_name == "press_hotkey":
                result = press_hotkey(**args)
            elif fn_name == "task_complete":
                task_complete(**args)
                return
            else:
                result = f"Unknown tool: {fn_name}"

            action_history.append(f"Step {step}: {result}")
        else:
            print("Model response:", response.text)
            break

        # Wait briefly before capturing the next screenshot
        time.sleep(1.0)

if __name__ == "__main__":
    user_task = input("What would you like your desktop agent to do? ")
    print("Starting in 3 seconds... Switch to your target window!")
    time.sleep(3)
    run_skydive_agent(user_task)
