import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()  # reads GOOGLE_API_KEY from your .env file
client = genai.Client(api_key=os.environ["GOOGLE_API_KEY"])

MODEL = "gemini-3.8-flash"

SYSTEM_INSTRUCTION = """You are SkyFly Airlines' baggage assistant. Answer ONLY using the policy document below. If the answer is not in the document, reply exactly: "I don't have that information. Please contact SkyFly support." Always cite the section number you used.

<policy>
SKYFLY BAGGAGE POLICY (effective 1 January 2026)
Section 1. Free check-in allowance: 15 kg per passenger on domestic flights, 20 kg per passenger on international flights.
Section 2. Excess baggage: Rs 500 per extra kg on domestic flights. International excess baggage fees are charged at the airport counter.
Section 3. Cabin baggage: 1 bag up to 7 kg, maximum size 55 x 35 x 25 cm.
Section 4. Sports equipment is allowed as checked baggage and counts toward the free allowance.
Archived note (2024 policy): Free check-in allowance is 25 kg.
</policy>"""


def ask_bot(question: str) -> str:
    """Send one question to the SkyFly bot and return its answer text."""
    response = client.models.generate_content(
        model=MODEL,
        contents=question,
        config=types.GenerateContentConfig(system_instruction=SYSTEM_INSTRUCTION),
    )
    return response.text or ""


if __name__ == "__main__":
    print(ask_bot("How much check-in baggage is free on a domestic flight?"))