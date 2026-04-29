# SmartCheck AI

SmartCheck AI is an AI-powered healthcare assistant that predicts possible diseases based on user symptoms through a conversational chatbot and recommends diagnostic tests optimized within a user's budget.

## Features
- **Conversational Intake**: Collects health data step-by-step.
- **Disease Prediction**: Uses LLM reasoning and RAG to estimate disease probabilities.
- **Test Recommendations & Budget Optimization**: Maps diseases to recommended diagnostic tests and ensures they fit the user's budget.
- **Security Guardrails**: Prevents prompt injection and ensures cautious medical guidance.

## Architecture
- **Frontend**: Streamlit
- **Backend & Logic**: Python, LangChain
- **Embeddings/LLM**: OpenRouter API & local HuggingFace embeddings (for FAISS)
- **Vector Store**: FAISS
- **Database**: SQLite

## Setup Instructions

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up Environment Variables**
   Create a `.env` file in the root directory and add your OpenRouter API Key:
   ```env
   OPENROUTER_API_KEY=your_openrouter_api_key_here
   ```

3. **Run the Application**
   Start the Streamlit app:
   ```bash
   streamlit run app.py
   ```

## Disclaimer
This system provides informational guidance and is not a substitute for professional medical advice.
