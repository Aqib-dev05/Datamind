# DataMind AI — Excel/CSV Cleaner

AI-powered data cleaning tool. Upload messy Excel or CSV files, answer AI-generated questions, and download a cleaned file.

**Stack:** FastAPI + **LangChain** (Gemini) + pandas, React (Vite) frontend.

## Features
- Upload `.xlsx`, `.xls`, or `.csv`
- Gemini (via LangChain) analyzes the file and asks smart cleaning questions
- Radio/checkbox options for cleaning preferences
- Download cleaned file as Excel or CSV
- AI-generated summary of what was changed

## Setup

### 1. Backend (Python 3.11+)

```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # phir .env mein GEMINI_API_KEY aur LC_MODEL bhar
uvicorn app.main:app --reload --port 8000
```

`.env`:
```
GEMINI_API_KEY=your_key      # https://aistudio.google.com/app/apikey
LC_MODEL=gemini-3.5-flash-lite
```
Model ka naam sirf `LC_MODEL` se aata hai. Key ya model na ho to app crash nahi hoti,
rule-based questions/summary use hote hain.

Tests: `cd backend && pytest` (bina API key ke chalte hain; live Gemini test tabhi chalta hai jab `.env` bhari ho).

### 2. Frontend (React + Vite)

```bash
cd frontend
npm install
npm run dev
```

Frontend: http://localhost:5173 · Backend: http://localhost:8000

## How the LangChain part works
```
questions:  ChatPromptTemplate | ChatGoogleGenerativeAI.with_structured_output(QuestionList)  -> Pydantic object
summary:    ChatPromptTemplate | ChatGoogleGenerativeAI | StrOutputParser()                   -> str
```
`QuestionOption.value` Pydantic `Literal` hai, isliye Gemini sirf wohi cleaning actions de sakta hai jo `cleaning_service` samajhta hai.

## Project Structure
```
Datamind/
├── docs/
│   └── DataMind_AI_Proposal.pdf
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI app + CORS
│   │   ├── config.py                # .env settings
│   │   ├── schemas.py               # Pydantic models (+ LLM output schema)
│   │   ├── api/
│   │   │   └── routes.py            # /upload /questions /process /download
│   │   ├── llm/                     # LangChain yahan hai
│   │   │   ├── client.py            # ChatGoogleGenerativeAI (GEMINI_API_KEY, LC_MODEL)
│   │   │   ├── prompts.py           # ChatPromptTemplates
│   │   │   └── chains.py            # LCEL chains
│   │   ├── services/
│   │   │   ├── question_service.py  # chain + rule-based fallback questions
│   │   │   ├── summary_service.py   # chain + template fallback
│   │   │   └── cleaning_service.py  # pandas cleaning logic (no LLM)
│   │   └── utils/
│   │       ├── file_handler.py      # upload/save/load
│   │       └── data_analyzer.py     # dataframe analysis
│   ├── tests/
│   ├── .env.example
│   ├── pytest.ini
│   └── requirements.txt
└── frontend/
    └── src/ (pages, context, services)
```

## Note on data privacy
File ke column names aur sample values Gemini API ko bheje jate hain. Sensitive data upload karne se pehle apne API plan ki data-usage terms check kar lo (free tier mein Google data product improvement ke liye use kar sakta hai).
