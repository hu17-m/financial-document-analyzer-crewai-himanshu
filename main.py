# main.py

from fastapi import FastAPI, File, UploadFile, Form, HTTPException
import os
import uuid

from crewai import Crew, Process
from agents import financial_analyst
from task import analyze_financial_document

app = FastAPI(title="Financial Document Analyzer - Himanshu")

# =========================
# Crew Runner
# =========================
def run_crew(query: str, file_path: str):
    """Run CrewAI financial analysis"""

    financial_crew = Crew(
        agents=[financial_analyst],
        tasks=[analyze_financial_document],
        process=Process.sequential,
        verbose=True
    )

    result = financial_crew.kickoff(
        inputs={
            "query": query,
            "file_path": file_path
        }
    )

    return result


# =========================
# Health Check
# =========================
@app.get("/")
async def root():
    return {"message": "Financial Document Analyzer API is running"}


# =========================
# Analyze Endpoint
# =========================
@app.post("/analyze")
async def analyze_document_endpoint(
    file: UploadFile = File(...),
    query: str = Form(default="Analyze this financial document")
):
    file_id = str(uuid.uuid4())
    os.makedirs("data", exist_ok=True)
    file_path = f"data/{file_id}.pdf"

    try:
        # Save uploaded PDF
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)

        if not query or query.strip() == "":
            query = "Analyze this financial document"

        # Run Crew
        response = run_crew(query=query.strip(), file_path=file_path)

        return {
            "status": "success",
            "query": query,
            "analysis": str(response),
            "file_processed": file.filename
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing financial document: {str(e)}"
        )

    finally:
        if os.path.exists(file_path):
            os.remove(file_path)


# =========================
# Run Server
# =========================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)