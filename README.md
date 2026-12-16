# Mini-Skydive: Vision-Based Desktop Computer-Use Agent

A local desktop automation agent inspired by **OpenAI Skydive**, built with **Python**, **Google Gen AI SDK**, and **PyAutoGUI**. It watches the live screen, reasons over UI elements using normalized `(0–1000)` coordinates, and executes mouse and keyboard actions step by step until a goal is visually verified.

## How It Works (Observe → Decide → Act)
1. **Observe:** Captures a live screenshot of the desktop (`pyautogui.screenshot()`).
2. **Decide:** Sends the screenshot, user goal, and action history to Gemini with single-turn function calling enabled (`automatic_function_calling` disabled so each action is verified visually).
3. **Act:** Executes one desktop tool (`click_at`, `type_text`, `press_hotkey`, or `task_complete`) with built-in UI animation delays.
4. **Resilience:** Automatically falls back across `gemini-4-hydrogen` → `gemini-3.8-flash` → `gemini-3.5-flash-lite` if an endpoint hits temporary `503` or `429` limits.

## Setup & Usage

1. **Clone the repository and create a virtual environment:**
   ```bash
   git clone https://github.com<your-username>/<your-repo>.git
   cd <your-repo>
   python -m venv venv
   venv\Scripts\activate  # Windows
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure your API key:**
   Create a `.env` file in the project root:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

4. **Run the agent:**
   ```bash
   python Skydive_Clone.py
   ```
   *(Safety note: `pyautogui.FAILSAFE = True` is active—move your mouse cursor rapidly to any corner of the screen to abort immediately.)*
