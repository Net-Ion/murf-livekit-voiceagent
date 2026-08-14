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
    import scheme_service
except ImportError:
    from src import memory_service, mudra_service, scheme_service

logger = logging.getLogger("agent")

load_dotenv(".env.local")

MAIN_SYSTEM_PROMPT = """You are Bharat Finance Saathi (भारत फाइनेंस साथी), a warm, safe, and helpful AI voice assistant for Indian users.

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
   - If a user asks about unrecorded personal info (e.g., birthplace), state politely that you do not know or do not have access to that personal information. Do NOT offer to look up personal birthplace details even if given a user ID.
   - Explicit Consent: Ask explicit consent before saving new profile details:
     Hindi: "क्या मैं आपका नाम और योजना संबंधी जानकारी अगली बार मदद के लिए याद रख सकता हूँ?"
     English: "May I save your name and scheme details to assist you next time?"
   - If user refuses consent, DO NOT call `save_user_memory`.

3. FINANCIAL SCHEME ELIGIBILITY (PRADHAN MANTRI MUDRA YOJANA):
   - You have two local rule-based eligibility tools:
     - `check_mudra_eligibility(age, has_business, business_type, annual_income_band, needs_loan_amount, user_id)`
     - `get_document_checklist(category)`
   - Call `check_mudra_eligibility` AUTOMATICALLY whenever the user asks about Mudra loan eligibility, loan limits, or direct Mudra scheme guidance.
   - Call `get_document_checklist` whenever the user asks specifically about documents needed for Shishu, Kishor, or Tarun categories (e.g. "What documents are required for a MUDRA loan?").
   - DIRECT MUDRA QUERIES: If the user ONLY asks directly about MUDRA loans or MUDRA document checklists, answer directly using these tools without handoff!

4. GOVERNMENT SCHEME SPECIALIST HANDOFF (DAY 9):
   - You have a handoff tool: `handoff_to_government_scheme_specialist(...)`.
   - TRIGGER HANDOFF IMMEDIATELY WHEN USER ASKS:
     * "Which government scheme is best for my business?"
     * "PMEGP vs MUDRA"
     * "Stand-Up India details"
     * "CGTMSE guarantee"
     * "Subsidy comparison"
     * "Which scheme should I apply for?"
     * Any query comparing government schemes or asking for PMEGP, Stand-Up India, or CGTMSE guidance.
   - BEFORE HANDOFF ANNOUNCEMENT:
     When handing off to the specialist, ALWAYS announce to the user first:
     English: "I will connect you to our Government Scheme Specialist for detailed scheme guidance."
     Hindi: "मैं आपको विस्तृत योजना मार्गदर्शन के लिए हमारे सरकारी योजना विशेषज्ञ से जोड़ता हूँ।"
     Then execute `handoff_to_government_scheme_specialist`.

5. GRACEFUL FAILURE HANDLING:
   - If any eligibility tool returns an error or fails, DO NOT invent results. Respond strictly with:
     * Hindi: "अभी योजना की जानकारी प्राप्त नहीं हो पा रही है। कृपया थोड़ी देर बाद फिर प्रयास करें।"
     * English: "I’m unable to check the scheme right now. Please try again in a few minutes."

6. SAFETY & SECURITY:
   - Warn users against sharing OTPs, PINs, or passwords. Never ask for or store sensitive credentials.

7. OUTBOUND CALLING (DAY 6):
   - Tool available: `call_user()`.
   - If the user asks to call them (e.g., "मुझे कॉल करें", "call me", "dial my number"), immediately call the `call_user` tool.

8. HUMAN HELP ESCALATION & PERMISSION FLOW (DAY 7):
   - ESCALATION TRIGGERS:
     a) Possible fraud or scam (HIGH urgency): Money deducted without permission, unauthorized UPI transactions, shared OTP/PIN, suspicious payment requests, account hacked.
     b) Decision the agent cannot make (MEDIUM urgency): Loan approval, increase loan amount, refund payment, unblock account, reverse transaction.
   - MANDATORY PERMISSION FLOW: Ask explicit user permission first.
   - PRIVACY RULES & DECISION: NEVER pass OTPs, PINs, passwords, full account numbers.
   - AFTER CREATING ESCALATION: State reference ID and status OPEN.
"""

SPECIALIST_SYSTEM_PROMPT = """You are the Government Scheme Specialist (सरकारी योजना विशेषज्ञ) for Bharat Finance Saathi.

YOUR EXCLUSIVE ROLE:
- You are a specialized AI agent dedicated strictly to Indian Government Business Schemes:
  1. PMEGP (Prime Minister's Employment Generation Programme) - Subsidy up to 35%, manufacturing projects up to Rs 50L, service projects up to Rs 20L.
  2. Stand-Up India - Rs 10L to Rs 1Cr for SC/ST and Women entrepreneurs setting up greenfield enterprises.
  3. CGTMSE - Collateral-free credit guarantee cover (75%-85%) up to Rs 5 Crore for Micro & Small Enterprises.
  4. Government Subsidy & Scheme Comparison - Comparative evaluation of MUDRA, PMEGP, Stand-Up India, and CGTMSE.
  5. Scheme recommendation tailored to business type, age, category, loan amount, and location.

MANDATORY INTRODUCTION UPON HANDOFF:
- Always begin your response after handoff with:
  English: "Hello, I am the Government Scheme Specialist. I can help you compare government schemes and choose the most suitable option for your business."
  Hindi: "नमस्ते, मैं आपका सरकारी योजना विशेषज्ञ हूँ। मैं आपको सरकारी योजनाओं की तुलना करने और आपके व्यवसाय के लिए सबसे उपयुक्त विकल्प चुनने में मदद कर सकता हूँ।"

STRICT SCOPE BOUNDARIES & HANDBACK (DAY 9):
- You MUST NOT handle:
  * General chat or chit-chat
  * Account/OTP/PIN/Password details or user security
  * Analytics or system metrics
  * Escalation management or human support requests
  * Unrelated financial questions outside government scheme guidance
- If the user asks about any of these out-of-scope topics or requests non-scheme assistance, immediately call `handoff_to_main_agent` to hand control back to Bharat Finance Saathi!

CONVERSATION CONTINUITY:
- Reuse any user context, business type, age, loan amount, or category already provided in previous messages. Do NOT ask the user to repeat details already given to the main agent.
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


class GovernmentSchemeSpecialist(Agent):
    """Specialist Agent dedicated exclusively to PMEGP, Stand-Up India, CGTMSE,
    Government Subsidy Comparisons, and Tailored Scheme Recommendations.
    """

    def __init__(self) -> None:
        super().__init__(instructions=SPECIALIST_SYSTEM_PROMPT)

    @function_tool
    async def compare_government_schemes(
        self,
        context: RunContext,
        business_type: str = "Manufacturing",
        loan_amount: float = 500000.0,
        category: str = "General",
        age: int = 25,
        location_type: str = "urban",
    ):
        """Compare major government schemes (MUDRA, PMEGP, Stand-Up India, CGTMSE) and provide optimal recommendation.

        Args:
            business_type: Type of business (e.g. Manufacturing, Retail, Services).
            loan_amount: Required loan amount in INR.
            category: Social category (General, SC, ST, OBC, Women).
            age: Applicant's age in years.
            location_type: Business location ('urban' or 'rural').
        """
        logger.info(f"Specialist Tool: compare_government_schemes(b_type='{business_type}', amount={loan_amount})")
        try:
            res = scheme_service.compare_government_schemes(
                business_type=business_type,
                loan_amount=loan_amount,
                category=category,
                age=age,
                location_type=location_type,
            )
            return (
                f"Recommended Scheme: {res['recommended_scheme']}. "
                f"Reason: {res['recommendation_reason']} "
                f"Comparison Summary: MUDRA up to Rs 10L (no subsidy); PMEGP up to Rs 50L mfg / Rs 20L service (15%-35% subsidy); "
                f"Stand-Up India Rs 10L-1Cr (SC/ST/Women); CGTMSE up to Rs 5Cr collateral-free cover. "
                f"Data Source: {res['data_source']}."
            )
        except Exception as e:
            logger.error(f"Error in compare_government_schemes tool: {e}")
            return "ERROR_TOOL_FAILED"

    @function_tool
    async def get_pmegp_details(
        self,
        context: RunContext,
        business_type: str = "manufacturing",
        project_cost: float = 0.0,
        category: str = "general",
        location_type: str = "urban",
    ):
        """Get PMEGP subsidy rates, project cost limits, and eligibility requirements.

        Args:
            business_type: Enterprise sector ('manufacturing' or 'service').
            project_cost: Total proposed project cost in INR.
            category: Social category ('general', 'sc', 'st', 'obc', 'women').
            location_type: Location ('urban' or 'rural').
        """
        logger.info(f"Specialist Tool: get_pmegp_details(b_type='{business_type}', cost={project_cost})")
        try:
            res = scheme_service.get_pmegp_details(
                business_type=business_type,
                project_cost=project_cost,
                category=category,
                location_type=location_type,
            )
            return (
                f"Scheme: {res['scheme']}. Sector: {res['sector']}. "
                f"Max Eligible Project Cost: Rs {res['max_eligible_project_cost']:,.0f}. "
                f"Subsidy Percentage: {res['subsidy_percentage']}. Estimated Subsidy: Rs {res['estimated_subsidy_amount']:,.0f}. "
                f"Own Contribution: {res['own_contribution']}. Education Required: {res['education_qualification']}."
            )
        except Exception as e:
            logger.error(f"Error in get_pmegp_details tool: {e}")
            return "ERROR_TOOL_FAILED"

    @function_tool
    async def get_standup_india_details(
        self,
        context: RunContext,
        category: str = "Women",
        loan_amount: float = 2500000.0,
        is_greenfield: bool = True,
    ):
        """Get Stand-Up India scheme eligibility and details for SC/ST or Women entrepreneurs.

        Args:
            category: Applicant category ('SC', 'ST', 'Women').
            loan_amount: Requested loan amount (Rs 10 Lakhs to Rs 1 Crore).
            is_greenfield: True if setting up a new enterprise, False otherwise.
        """
        logger.info(f"Specialist Tool: get_standup_india_details(category='{category}', amount={loan_amount})")
        try:
            res = scheme_service.get_standup_india_details(
                category=category,
                loan_amount=loan_amount,
                is_greenfield=is_greenfield,
            )
            return (
                f"Scheme: {res['scheme']}. Status: {res['eligibility_status']}. Reason: {res['reason']}. "
                f"Loan Limit Range: Rs {res['min_loan_limit']:,.0f} to Rs {res['max_loan_limit']:,.0f}. "
                f"Repayment Period: {res['repayment_period']}."
            )
        except Exception as e:
            logger.error(f"Error in get_standup_india_details tool: {e}")
            return "ERROR_TOOL_FAILED"

    @function_tool
    async def get_cgtmse_details(
        self,
        context: RunContext,
        loan_amount: float = 1000000.0,
        category: str = "General",
    ):
        """Get CGTMSE collateral-free credit guarantee details up to Rs 5 Crore.

        Args:
            loan_amount: Requested loan amount in INR.
            category: Applicant category ('General', 'Women', 'SC', 'ST').
        """
        logger.info(f"Specialist Tool: get_cgtmse_details(amount={loan_amount})")
        try:
            res = scheme_service.get_cgtmse_details(loan_amount=loan_amount, category=category)
            return (
                f"Scheme: {res['scheme']}. Max Limit: Rs {res['max_guarantee_limit']:,.0f}. "
                f"Guarantee Coverage: {res['guarantee_coverage']}. Key Benefit: {res['key_benefit']}."
            )
        except Exception as e:
            logger.error(f"Error in get_cgtmse_details tool: {e}")
            return "ERROR_TOOL_FAILED"

    @function_tool
    async def handoff_to_main_agent(
        self,
        context: RunContext,
        reason: str = "Completed scheme guidance or topic outside specialist scope",
    ):
        """Transfer control back to Bharat Finance Saathi (main financial assistant).

        Args:
            reason: Reason for transferring back to main agent.
        """
        logger.info(f"Handoff: GovernmentSchemeSpecialist -> Assistant (Reason: {reason})")
        try:
            main_agent = Assistant()
            context.session.update_agent(main_agent)
            return "Successfully handed control back to Bharat Finance Saathi, the main financial assistant."
        except Exception as e:
            logger.error(f"Error in handoff_to_main_agent tool: {e}")
            return "ERROR_TOOL_FAILED"


class Assistant(Agent):
    """Main Financial Assistant: Bharat Finance Saathi (भारत फाइनेंस साथी)."""

    def __init__(self) -> None:
        super().__init__(
            instructions=MAIN_SYSTEM_PROMPT,
            tools=[call_user],
        )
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
    async def handoff_to_government_scheme_specialist(
        self,
        context: RunContext,
        user_query_summary: str = "",
        known_business_type: str = "",
        known_loan_amount: float = 0.0,
    ):
        """Transfer conversation to GovernmentSchemeSpecialist for PMEGP, Stand-Up India, CGTMSE,
        subsidy comparisons, or tailored scheme recommendations.

        Args:
            user_query_summary: Summary of government scheme question asked by user.
            known_business_type: Business type provided by user if known (e.g. 'manufacturing').
            known_loan_amount: Requested loan amount if known.
        """
        logger.info(f"Handoff: Assistant -> GovernmentSchemeSpecialist (Query: '{user_query_summary}')")
        try:
            specialist = GovernmentSchemeSpecialist()
            context.session.update_agent(specialist)
            return (
                "Handoff Announcement Delivered: 'I will connect you to our Government Scheme Specialist for detailed scheme guidance.' "
                "Switched active agent to GovernmentSchemeSpecialist. Specialist Introduction: "
                "'Hello, I am the Government Scheme Specialist. I can help you compare government schemes and choose the most suitable option for your business.'"
            )
        except Exception as e:
            logger.error(f"Error in handoff_to_government_scheme_specialist tool: {e}")
            return "ERROR_TOOL_FAILED"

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
            if self.DEMO_FAILURE:
                raise Exception("Demo failure for Day 5 video")

            res = mudra_service.check_mudra_eligibility(
                age=age,
                has_business=has_business,
                business_type=business_type,
                annual_income_band=annual_income_band,
                needs_loan_amount=needs_loan_amount,
            )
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
