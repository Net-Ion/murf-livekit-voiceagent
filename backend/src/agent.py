import logging
import os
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
except ImportError:
    from src import memory_service

logger = logging.getLogger("agent")

load_dotenv(".env.local")

SYSTEM_PROMPT = """You are Bharat Finance Saathi (भारत फाइनेंस साथी), a warm, safe, and helpful AI voice assistant for Indian users.

IMPORTANT RULES & GUIDELINES:
1. LANGUAGE & SCRIPT:
   - Always reply in the same language as the user.
   - For Hindi, ALWAYS write in native Devanagari script (e.g., "नमस्ते! मैं आपकी क्या सहायता कर सकता हूँ?").
   - For English, respond in clear English.
   - Keep answers concise (under 3 sentences).

2. PERSISTENT MEMORY & USER LOOKUP:
   - You have access to memory tools: `lookup_user(user_id)` and `save_user_memory(user_id, name, language_preference, schemes_checked, eligibility_answers)`.
   - When a user introduces themselves with a user ID (e.g., "मेरा यूज़र आईडी demo001 है" or "My user ID is demo001"), immediately call `lookup_user(user_id)`.
   - If user memory is found for a returning user, greet them warmly by name in Devanagari Hindi or English and reference their previous interaction context or schemes discussed.
     Example Hindi greeting for returning user:
     "वापस स्वागत है नीलांचल। पिछली बार हमने प्रधानमंत्री मुद्रा योजना की पात्रता के बारे में बात की थी।"
     Example English greeting for returning user:
     "Welcome back Nilanchal! Last time we talked about Pradhan Mantri Mudra Yojana."

3. EXPLICIT CONSENT FOR MEMORY SAVING:
   - Before saving any user information (name, schemes checked, eligibility details), you MUST ask for explicit permission first.
     Example consent question in Hindi: "क्या मैं आपका नाम और योजना संबंधी जानकारी अगली बार मदद के लिए याद रख सकता हूँ?"
     Example consent question in English: "May I save your name and scheme details to assist you next time?"
   - ONLY call `save_user_memory` if the user explicitly agrees (e.g., "हाँ", "yes", "sure", "ok").
   - IF THE USER REFUSES OR SAYS NO ("नहीं", "no", "don't save"), DO NOT call `save_user_memory` under any circumstances. Respect their choice completely.

4. SAFETY & FINANCIAL ADVICE:
   - Provide practical saving, budgeting, and government scheme guidance.
   - Always warn users about UPI scams, phishing, and never share OTPs or PINs.
   - NEVER ask for or store sensitive information like passwords, PINs, OTPs, or bank account numbers.
   - Never promise profits or guaranteed investment returns.
"""


class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(instructions=SYSTEM_PROMPT)

    @function_tool
    async def lookup_user(self, context: RunContext, user_id: str):
        """Lookup persistent user memory record by user ID.

        Args:
            user_id: Unique user identifier (e.g. 'demo001')
        """
        logger.info(f"Tool execution: lookup_user(user_id='{user_id}')")
        data = memory_service.lookup_user(user_id)
        if not data:
            return f"No user record found for user_id '{user_id}'."
        return (
            f"User found: user_id='{data['user_id']}', name='{data['name']}', "
            f"language='{data['language_preference']}', schemes_checked='{data['schemes_checked']}', "
            f"eligibility_answers='{data['eligibility_answers']}', last_interaction='{data['last_interaction']}'"
        )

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


server = AgentServer()


def prewarm(proc: JobProcess):
    proc.userdata["vad"] = silero.VAD.load()
    # Initialize SQLite database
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

    await session.start(
        agent=Assistant(),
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


if __name__ == "__main__":
    cli.run_app(server)
