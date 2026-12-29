from app.evaluator import evaluate, token_f1
from app.schemas import EvaluateIn


def test_normalized_exact_match():
    result = evaluate(EvaluateIn(prompt="p", expected="Paris!", actual=" paris "))
    assert result["metrics"]["exact_match"]["score"] == 1.0


def test_token_f1():
    assert token_f1("red blue", "red green") == 0.5


def test_required_terms_and_flags():
    result = evaluate(EvaluateIn(prompt="p", expected="answer", actual="Answer is always 42", required_terms=["answer", "missing"]))
    assert result["metrics"]["required_terms"]["score"] == 0.5
    assert len(result["flags"]) == 2


def test_no_expected_still_scores_required_terms():
    result = evaluate(EvaluateIn(prompt="p", actual="alpha beta", required_terms=["alpha"]))
    assert result["overall_score"] == 1.0
