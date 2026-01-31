# Robodarshan - AI Voice Support Agent

## 1. Setup Instructions

### Prerequisites
* Python 3.8 or higher installed.
* A Google Cloud API Key (Gemini).

### Installation
1.  **Clone the repository:**
    ```bash
    git clone [https://github.com/YOUR_USERNAME/robodarshan-voice-agent.git](https://github.com/YOUR_USERNAME/robodarshan-voice-agent.git)
    cd robodarshan-voice-agent
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configure Environment:**
    Create a `.env` file in the root directory and add your API key:
    ```env
    GOOGLE_API_KEY=your_actual_api_key_here
    ```
    *(Optional: Add `GOOGLE_API_KEY_1`, `_2`, etc. for auto-scaling)*

4.  **Run the Application:**
    ```bash
    python app.py
    ```
    Open your browser to `http://localhost:5000`.

---

## 2. System Architecture
The system follows a modular **Reflex-Cognitive Architecture**:

* **Frontend (Voice Interface):** * Built with **HTML5/JavaScript**.
    * Uses the **Web Speech API** for low-latency Speech-to-Text (STT) and Text-to-Speech (TTS).
    * Handles "Reflex" responses (e.g., greetings) locally to reduce latency.

* **Backend (Orchestration):**
    * **Flask (Python)** server acts as the API gateway.
    * Manages session context and routes audio text to the LLM.

* **Intelligence Layer (Brain):**
    * **Google Gemini 1.5 Flash** serves as the cognitive engine.
    * Uses **Function Calling** to determine user intent (Search vs. Return vs. Cancel).

* **Data Layer (Knowledge Base):**
    * **Pandas** is used to query offline JSON datasets (`product_catalog.json`, `order_database.json`).
    * No external database is required; data is processed in-memory.

---

## 3. Assumptions
1.  **Simulation Date:** The system's internal clock is hardcoded to **February 1, 2026**. This is necessary to ensure the "30-day return policy" logic functions correctly against the static, historical dates provided in the simulation dataset.
2.  **Single User Environment:** The application is currently optimized for a single-threaded local demo and does not handle concurrent multi-user session storage.
3.  **Data Staticity:** Stock levels and order statuses are read from static files and do not persist changes after a server restart.

---

## 4. Limitations
1.  **Browser Compatibility:** The voice interface relies on the native **Web Speech API**. It is fully functional on **Google Chrome** and **Microsoft Edge**. Firefox and Safari have limited or no support for this API.
2.  **Stateless History:** For security and simplicity during the hackathon, chat history is stored in volatile memory. Refreshing the browser page will clear the conversation context.
3.  **Microphone Permissions:** Users must explicitly grant microphone access. On non-HTTPS (localhost) connections, this permission may need to be granted every session.