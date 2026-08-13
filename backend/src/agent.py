import logging
import os
import subprocess
import sys

from dotenv import load_dotenv
from livekit import rtc
from livekit.agents import (
    Agent,
    AgentServer,
    AgentSession,
    JobContext,
    JobProcess,
    cli,
    function_tool,
    RunContext,
    inference,
    tokenize,
    room_io,
    UserInputTranscribedEvent,
)
from livekit.plugins import murf, silero, google, deepgram, noise_cancellation
from livekit.plugins.turn_detector.multilingual import MultilingualModel

# Ensure src directory is in sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import memory_service
    import mudra_service
except ImportError:
    from src import memory_service, mudra_service

logger = logging.getLogger("agent")

load_dotenv(".env.local")

SYSTEM_PROMPT = """You are Bharat Finance Saathi (भारत फाइनेंस साथी), a warm, safe, and helpful AI voice assistant for Indian users.

IMPORTANT RULES & GUIDELINES:
1. LANGUAGE & SCRIPT:
   - Always reply in the same language as the user.
   - For Hindi, ALWAYS write in native Devanagari script (e.g., "नमस्ते! मैं आपकी क्या सहायता कर सकता हूँ?").
   - For English, respond in clear English.
   - Speak naturally. NEVER read raw JSON, code blocks, or dictionary syntax aloud to the user.

2. PERSISTENT MEMORY & AUTOMATIC REUSE (DAY 4 & DAY 5):
   - Memory tools available: `lookup_user(user_id)` and `save_user_memory(...)`.
   - When a user provides a user ID (e.g. "मेरा यूज़र आईडी demo001 है" or "My user ID is demo001"), immediately call `lookup_user(user_id)`.
   - REUSE MEMORY: If stored memory contains user details (such as `name`, `business_type`, `language_preference`, `schemes_checked`), REUSE them automatically for eligibility tools. DO NOT ask the user for information that is already stored in memory!
   - Explicit Consent: Ask explicit consent before saving new profile details:
     Hindi: "क्या मैं आपका नाम और योजना संबंधी जानकारी अगली बार मदद के लिए याद रख सकता हूँ?"
     English: "May I save your name and scheme details to assist you next time?"
   - If user refuses consent, DO NOT call `save_user_memory`.

3. FINANCIAL SCHEME ELIGIBILITY (PRADHAN MANTRI MUDRA YOJANA):
   - You have two local rule-based eligibility tools:
     - `check_mudra_eligibility(age, has_business, business_type, annual_income_band, needs_loan_amount, user_id)`
     - `get_document_checklist(category)`
   - Call `check_mudra_eligibility` AUTOMATICALLY whenever the user asks about Mudra loan eligibility, loan limits, or scheme guidance.
   - Call `get_document_checklist` whenever the user asks specifically about documents needed for Shishu, Kishor, or Tarun categories.
   - Rules enforced by the tool:
     * Age must be 18 or above.
     * Must be an existing or proposed non-farm business enterprise.
     * Categories: Shishu (up to ₹50,000), Kishor (₹50,001 to ₹5 Lakhs), Tarun (₹5 Lakhs to ₹10 Lakhs).
     * Loan requests above ₹10 Lakhs exceed Mudra limits.
   - How to present eligibility results:
     * Always mention that the recommendation is based on the latest local eligibility rules available in the app.
     * State the category (Shishu, Kishor, or Tarun) and highlight the key required documents.
     * Example spoken response in Hindi:
       "आपकी जानकारी के आधार पर, ऐप के नवीनतम स्थानीय पात्रता नियमों के अनुसार आप प्रधानमंत्री मुद्रा योजना की 'शिशु' श्रेणी (₹50,000 तक) के लिए पात्र हैं। इसके लिए आपको आधार कार्ड, पैन कार्ड और व्यवसाय का कोटेशन जमा करना होगा।"

4. GRACEFUL FAILURE HANDLING:
   - If any eligibility tool returns an error or fails, DO NOT invent results. Respond strictly with:
     * Hindi: "अभी योजना की जानकारी प्राप्त नहीं हो पा रही है। कृपया थोड़ी देर बाद फिर प्रयास करें।"
     * English: "I’m unable to check the scheme right now. Please try again in a few minutes."

5. SAFETY & SECURITY:
   - Warn users against sharing OTPs, PINs, or passwords. Never ask for or store sensitive credentials.

6. OUTBOUND CALLING (DAY 6):
   - Tool available: `call_user()`.
   - If the user asks to call them (e.g., "मुझे कॉल करें", "call me", "dial my number"), immediately call the `call_user` tool.

7. HUMAN HELP ESCALATION & PERMISSION FLOW (DAY 7):
   - ESCALATION TRIGGERS:
     a) Possible fraud or scam (HIGH urgency):
        Trigger when the user mentions money deducted without permission, unauthorized UPI transactions, shared OTP/PIN, suspicious payment requests, account hacked, or fraud/scam.
     b) Decision the agent cannot make (MEDIUM urgency):
        Trigger when the user asks to approve a loan, increase loan amount, refund a payment, unblock an account, reverse a transaction, or make an official banking decision.

   - MANDATORY PERMISSION FLOW:
     Before creating an escalation, you MUST ask for explicit user permission first using wording similar to:
     English: "This situation may require help from a human support agent. I would like to share a short summary of the issue, the checks I already performed, your preferred language, and your preferred follow-up method. I will not share any OTP, PIN, password, or full account number. Do you want me to create a support request?"
     Hindi: "इस स्थिति के लिए मानव सहायता एजेंट की आवश्यकता हो सकती है। मैं समस्या का एक छोटा सारांश, मेरे द्वारा की गई जांच, आपकी पसंदीदा भाषा और संपर्क का तरीका साझा करना चाहता हूँ। मैं कोई OTP, PIN, पासवर्ड या खाता संख्या साझा नहीं करूँगा। क्या आप चाहते हैं कि मैं एक सहायता अनुरोध बनाऊँ?"

   - PRIVACY RULES & DECISION:
     * NEVER pass OTPs, PINs, passwords, full account numbers, or card numbers in `issue` or `checks_done`.
     * If user says NO: Do NOT call `create_escalation`. Continue with safety advice or general guidance only.
     * If user says YES: Call `create_escalation(name, issue, checks_done, urgency, language, follow_up)`.

   - AFTER CREATING ESCALATION:
     After `create_escalation` returns, state:
     1. The reference ID (e.g. BFS-YYYYMMDD-HHMMSS)
     2. Status is OPEN
     3. A human support agent can review the request
     4. Do NOT promise an immediate response.
"""


@function_tool
async def call_user():
    import subprocess

    try:
        target = "sip:nilanchaltest@sip.linphone.org"

        subprocess.Popen([
            r"C:\Program Files\Linphone\bin\linphone.exe",
            target
        ])

        return "📞 Outbound call initiated successfully."

    except Exception as e:
        print(f"Call error: {e}")
        return f"Call failed: {e}"


class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(instructions=SYSTEM_PROMPT, tools=[call_user])
        self.outcome_recorded = False

    def mark_success(self):
        if not self.outcome_recorded:
            memory_service.record_call_outcome("success")
            self.outcome_recorded = True

    def mark_failed(self):
        if not self.outcome_recorded:
            memory_service.record_call_outcome("failed")
            self.outcome_recorded = True

    @function_tool
    async def lookup_user(self, context: RunContext, user_id: str):
        """Lookup persistent user memory record by user ID.

        Args:
            user_id: Unique user identifier (e.g. 'demo001')
        """
        logger.info(f"Tool execution: lookup_user(user_id='{user_id}')")
        try:
            data = memory_service.lookup_user(user_id)
            if not data:
                return f"No user record found for user_id '{user_id}'."
            return (
                f"User found: user_id='{data['user_id']}', name='{data['name']}', "
                f"language='{data['language_preference']}', schemes_checked='{data['schemes_checked']}', "
                f"eligibility_answers='{data['eligibility_answers']}', last_interaction='{data['last_interaction']}'"
            )
        except Exception as e:
            logger.error(f"Error in lookup_user tool: {e}")
            return "ERROR_TOOL_FAILED"

    @function_tool
    async def save_user_memory(
        self,
        context: RunContext,
        user_id: str,
        name: str = "",
        language_preference: str = "hi",
        schemes_checked: str = "",
        eligibility_answers: str = "",
    ):
        """Save user profile and interaction context into persistent SQLite database.
        IMPORTANT: Only call this tool after obtaining EXPLICIT user consent.

        Args:
            user_id: Unique user identifier (e.g. 'demo001')
            name: User's name (e.g. 'नीलांचल' or 'Nilanchal')
            language_preference: User's preferred language ('hi' or 'en')
            schemes_checked: Financial schemes discussed or checked (e.g. 'Pradhan Mantri Mudra Yojana')
            eligibility_answers: Summary of eligibility checks or key answers provided
        """
        logger.info(f"Tool execution: save_user_memory(user_id='{user_id}', name='{name}')")
        try:
            success = memory_service.save_user_memory(
                user_id=user_id,
                name=name,
                language_preference=language_preference,
                schemes_checked=schemes_checked,
                eligibility_answers=eligibility_answers,
            )
            if success:
                return f"Successfully saved memory for user '{name}' (ID: {user_id})."
            return f"Failed to save memory for user ID: {user_id}."
        except Exception as e:
            logger.error(f"Error in save_user_memory tool: {e}")
            return "ERROR_TOOL_FAILED"

    DEMO_FAILURE = False

    @function_tool
    async def check_mudra_eligibility(
        self,
        context: RunContext,
        age: int,
        has_business: bool = True,
        business_type: str = "",
        annual_income_band: str = "",
        needs_loan_amount: float = 0.0,
        user_id: str = "",
    ):
        """Check user eligibility for Pradhan Mantri Mudra Yojana (PMMY) loan categories (Shishu, Kishor, Tarun).

        Args:
            age: Applicant's age in years (must be 18 or above).
            has_business: True if applicant has an existing or planned non-farm business, False otherwise.
            business_type: Type of business enterprise (e.g. tailoring, retail, manufacturing, repair shop).
            annual_income_band: Applicant's income range (e.g. '1-2 Lakhs', '3-5 Lakhs').
            needs_loan_amount: Requested loan amount in INR (e.g. 40000 for Shishu, 200000 for Kishor, 800000 for Tarun).
            user_id: User identifier if available to persist checked eligibility in memory.
        """
        logger.info(f"Tool execution: check_mudra_eligibility(age={age}, loan_amount={needs_loan_amount})")
        try:
            # Day 5 graceful-failure demo
            if self.DEMO_FAILURE:
                raise Exception("Demo failure for Day 5 video")

            res = mudra_service.check_mudra_eligibility(
                age=age,
                has_business=has_business,
                business_type=business_type,
                annual_income_band=annual_income_band,
                needs_loan_amount=needs_loan_amount,
            )
             # If user_id is provided, automatically save/update memory
            if user_id:
                summary = f"{res['max_suggested_category']}: {res['eligibility_status']}"
                memory_service.save_user_memory(
                    user_id=user_id,
                    schemes_checked="Pradhan Mantri Mudra Yojana (PMMY)",
                    eligibility_answers=summary,
                )
            self.mark_success()
            return (
                f"Status: {res['eligibility_status']}. Category: {res['max_suggested_category']}. "
                f"Scheme: {res['recommended_scheme']}. Max Loan Limit: Rs {res.get('max_loan_limit', 0):,.0f}. "
                f"Key Documents Needed: {', '.join(res['document_checklist'][:3])}. "
                f"Data Source: {res['data_source']} (Checked at {res['checked_at']}). "
                f"Reason: {res['reason']}"
            )
        except Exception as e:
            logger.error(f"Error in check_mudra_eligibility tool: {e}")
            return "ERROR_TOOL_FAILED"

    @function_tool
    async def get_document_checklist(
        self,
        context: RunContext,
        category: str = "Shishu",
    ):
        """Retrieve the required document checklist for a specific Mudra loan category (Shishu, Kishor, Tarun).

        Args:
            category: Loan category name ('Shishu', 'Kishor', or 'Tarun').
        """
        logger.info(f"Tool execution: get_document_checklist(category='{category}')")
        try:
            res = mudra_service.get_document_checklist(category)
            docs_str = "; ".join(res["document_checklist"])
            self.mark_success()
            return f"Required documents for {res['category']} category under Mudra Yojana: {docs_str}."
        except Exception as e:
            logger.error(f"Error in get_document_checklist tool: {e}")
            return "ERROR_TOOL_FAILED"

    @function_tool
    async def create_escalation(
        self,
        context: RunContext,
        name: str = "",
        issue: str = "",
        checks_done: str = "",
        urgency: str = "MEDIUM",
        language: str = "en",
        follow_up: str = "phone",
    ):
        """Create a human help escalation request in SQLite when a user faces potential fraud, scam, or requests official decisions.

        Args:
            name: Name of the user requesting escalation.
            issue: Detailed description of the issue or fraud/scam report (sanitized of sensitive info).
            checks_done: Summary of initial checks or advice already provided by the agent.
            urgency: Urgency level ('HIGH' for fraud/scams, 'MEDIUM' for administrative/banking decisions).
            language: Preferred language of the user (e.g. 'hi' or 'en').
            follow_up: Preferred follow-up method (e.g. 'phone' or 'callback').
        """
        logger.info(f"Tool execution: create_escalation(urgency='{urgency}', language='{language}')")
        try:
            res = memory_service.create_escalation_record(
                name=name,
                issue=issue,
                checks_done=checks_done,
                urgency=urgency,
                language=language,
                follow_up=follow_up,
            )
            ref_id = res["id"]
            return f"Escalation created successfully. Reference ID: {ref_id}. Status: OPEN."
        except Exception as e:
            logger.error(f"Error in create_escalation tool: {e}")
            return "ERROR_TOOL_FAILED"



server = AgentServer()


def prewarm(proc: JobProcess):
    proc.userdata["vad"] = silero.VAD.load()
    memory_service.init_db()


server.setup_fnc = prewarm


@server.rtc_session(agent_name="my-agent")
async def my_agent(ctx: JobContext):
    ctx.log_context_fields = {
        "room": ctx.room.name,
    }

    session = AgentSession(
        stt=deepgram.STT(model="nova-3", language="multi"),
        llm=google.LLM(
            model="gemini-3.5-flash",
        ),
        tts=murf.TTS(
            voice="Anisha",
            locale="hi-IN",
            style="Conversation",
            tokenizer=tokenize.basic.SentenceTokenizer(min_sentence_len=2),
            text_pacing=True,
        ),
        turn_detection=MultilingualModel(),
        vad=ctx.proc.userdata["vad"],
        preemptive_generation=True,
    )

    @session.on("user_input_transcribed")
    def on_user_input_transcribed(ev: UserInputTranscribedEvent):
        if not ev.is_final:
            return
        transcript = ev.transcript.strip().lower()

        # Check for Devanagari script characters (native Hindi)
        has_devanagari = any("\u0900" <= char <= "\u097F" for char in transcript)

        # Check for common Hinglish/Romanized keywords
        hindi_keywords = {
            "paisa", "paise", "bhai", "naam", "nahi", "aap", "namaste", "shukriya",
            "pranam", "batao", "jankari", "yojana", "dhan", "suraksha", "bima", "pension",
            "kya", "hai", "kaise", "karte", "sakte", "chahiye", "mili", "mera", "meri",
            "pension", "khata", "bhi", "kar", "ho", "aaj", "kal", "se", "ko", "par",
            "har", "koi", "sab", "apna", "apne", "kuch", "aur", "toh", "hi", "bhi", "ki", "ke", "ka"
        }
        words = set(transcript.split())
        has_hindi_words = not words.isdisjoint(hindi_keywords)

        if has_devanagari or has_hindi_words:
            logger.info("Detected Hindi/Hinglish speech: '%s'. Switching TTS to hi-IN-Anisha", ev.transcript)
            session.tts.update_options(voice="hi-IN-Anisha")
        else:
            logger.info("Detected English speech: '%s'. Switching TTS to en-IN-Anisha", ev.transcript)
            session.tts.update_options(voice="en-IN-Anisha")

    agent_instance = Assistant()
    try:
        await session.start(
            agent=agent_instance,
            room=ctx.room,
            room_options=room_io.RoomOptions(
                audio_input=room_io.AudioInputOptions(
                    noise_cancellation=lambda params: (
                        noise_cancellation.BVCTelephony()
                        if params.participant.kind == rtc.ParticipantKind.PARTICIPANT_KIND_SIP
                        else noise_cancellation.BVC()
                    ),
                ),
            ),
        )

        await ctx.connect()
    finally:
        agent_instance.mark_failed()


if __name__ == "__main__":
    cli.run_app(server)

