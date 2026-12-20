# ✈️ AI Travel Booking System

Plan a whole trip from a single request. Describe where you want to go, for how long and your budget, and a team of AI agents compares flights, shortlists hotels, builds a day-by-day itinerary and combines everything into one downloadable travel plan.

> Example request: *Plan a complete 7-day Japan trip including flights from Ahmedabad, hotels and sightseeing under ₹2 lakhs.*

## Features

- **Four agents, one pipeline.** Flight, hotel, itinerary and final agents run in order, and each result appears as soon as that agent finishes.
- **Live progress.** A progress rail with a moving plane shows which agent is working.
- **Photo galleries.** Hotel and sightseeing photos are fetched through Tavily image search and shown in a draggable filmstrip.
- **Request builder.** Type your trip in plain language, use the quick ideas, or build the request with controls (destination, origin, travellers, days, budget).
- **Boarding-pass style result.** The final plan is shown as a boarding pass with a reference number.
- **Auto-save and download.** Every plan is saved to `travel_plans/` and can be downloaded as Markdown.
- **Animated interface.** Scroll effects, tilt cards, animated hero and more (see `ui_effects.py`).
- **Session memory.** The User ID in the sidebar keeps your travel history across requests.

## How it works

```
User request
     │
     ▼
Flight agent ──► Hotel agent ──► Itinerary agent ──► Final agent
                                                        │
                                                        ▼
                                          Travel plan (.md + on screen)
```

The agents are wired together as a LangGraph workflow in `main.py`. The Streamlit app (`frontend.py`) streams the graph updates and renders each agent's output as it arrives.

## Tech stack

| Layer | Technology |
|---|---|
| Agent orchestration | LangGraph, LangChain |
| LLM | Groq, LLaMA 3.3 70B |
| Memory | PostgreSQL |
| Web and image search | Tavily |
| Flight data | AviationStack |
| Interface | Streamlit (1.39 or newer) |

## Project structure

```
multi-agent-ai-workflow/
├── frontend.py          # Streamlit interface
├── ui_effects.py        # Extra animations and interaction effects
├── main.py              # LangGraph workflow (agents and graph)
├── tools/               # Tools the agents call (search, flights, etc.)
├── travel_plans/        # Saved plans (created automatically)
├── .streamlit/
│   └── config.toml      # Light theme
├── requirements.txt
├── .env                 # API keys (never commit this file)
└── README.md
```

## Getting started

### 1. Clone and create an environment

```bash
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>

python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

Python 3.10 or newer is recommended.

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Add your API keys

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_key
TAVILY_API_KEY=your_tavily_key
AVIATIONSTACK_API_KEY=your_aviationstack_key
DATABASE_URL=postgresql://user:password@host:5432/dbname
```

Use the same variable names that `main.py` and the files in `tools/` read. If you are unsure, search the code for `os.getenv`.

### 4. Run the app

```bash
python -m streamlit run frontend.py
```

The app opens at `http://localhost:8501`.

## Usage

1. Type your trip in the box, or pick a quick idea such as *7-day Japan under ₹2L*.
2. Optionally open **Prefer controls? Build your request** to choose destination, origin, travellers, days and budget, then click **Write my request**.
3. Click **Generate travel plan**.
4. Watch the agents finish one by one. Hotel and sightseeing photos appear after the hotel and itinerary agents.
5. Read your plan and click **Download plan (.md)** to keep a copy.

You can also click any popular destination tile to fill in a ready-made 5-day request.

## Deployment

The easiest option is [Streamlit Community Cloud](https://share.streamlit.io):

1. Push the project to GitHub (make sure `.env` is listed in `.gitignore`).
2. Create a new app and set the main file to `frontend.py`.
3. Paste your keys into **Advanced settings → Secrets**.
4. Use a hosted PostgreSQL database (for example Neon or Supabase) instead of `localhost`.

Note that files written to `travel_plans/` are lost when a cloud app restarts. The download button still works.

## Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: ui_effects` | Keep `ui_effects.py` in the same folder as `frontend.py`. |
| Animations do not show | Hard refresh the browser with `Ctrl+Shift+R`. |
| No hotel or sightseeing photos | Check that `TAVILY_API_KEY` is set and `tavily-python` is installed. |
| "The plan could not be completed" | Check your API keys, database connection and internet access. |
| Warning about `st.components.v1.html` | It is only a deprecation notice. The app still runs. |

## Notes

- Fares, hotel rates and availability change often. Always confirm details with the airline or hotel before booking.
- Photos come from a web search and are for inspiration only.
- Never commit your `.env` file. If a key is ever exposed, regenerate it.

## Author

Built by **Tanishk Udiya**.