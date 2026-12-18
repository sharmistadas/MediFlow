from app.rag import llm_service


def test_llm_offline_answer_uses_context():
    chunks = [{
        "source_reference": "overview#0",
        "document_title": "Overview",
        "content": "The hospital is at Plot No. 251, Sainik School Road, Bhubaneswar.",
        "score": 0.8,
        "excerpt": "The hospital is at Plot No. 251",
    }]
    answer, mode = llm_service.generate_answer("Where is the hospital?", chunks)
    assert "Plot No. 251" in answer
    assert mode in ("openai", "extractive")


def test_llm_no_context_response():
    answer, _ = llm_service.generate_answer("Unknown information", [])
    assert "do not have that information" in answer.lower()


def test_llm_medical_guardrail():
    answer, mode = llm_service.generate_answer("Prescribe treatment for me", [])
    assert "cannot provide medical advice" in answer.lower()
    assert mode in ("extractive", "guardrail", "openai")
