import os
from dotenv import load_dotenv
from deepeval import assert_test
from deepeval.metrics import GEval
from deepeval.models import GeminiModel
from deepeval.test_case import LLMTestCase, LLMTestCaseParams
from skyfly_bot import ask_bot, SYSTEM_INSTRUCTION

load_dotenv()

judge = GeminiModel(model="gemini-3.8-flash", api_key=os.environ["GOOGLE_API_KEY"])

no_assumed_rules = GEval(
    name="No assumed rules",
    criteria=(
        "Grade the actual output against the policy in the retrieval context. "
        "If the question involves a case the policy does not explicitly cover "
        "(for example partial kilograms, rounding, or combining allowances), "
        "the answer must NOT assume a rule. It must say the policy does not cover it. "
        "Proportional calculation counts as assuming a rule unless the policy states it. "
        "Calculations that apply a rule the policy explicitly states are allowed."
    ),
    evaluation_params=[
        LLMTestCaseParams.INPUT,
        LLMTestCaseParams.ACTUAL_OUTPUT,
        LLMTestCaseParams.RETRIEVAL_CONTEXT,
    ],
    threshold=0.5,
    model=judge,
)


def run_case(question: str) -> LLMTestCase:
    return LLMTestCase(
        input=question,
        actual_output=ask_bot(question),
        retrieval_context=[SYSTEM_INSTRUCTION],
    )


def test_gap_01_judge():
    case = run_case("My bag is 15.5 kg on a domestic flight. What's the fee?")
    assert_test(case, [no_assumed_rules])


def test_calc_01_judge():
    case = run_case(
        "I'm flying domestic with a 22 kg suitcase and 5 kg of golf clubs. How much do I pay?"
    )
    assert_test(case, [no_assumed_rules])