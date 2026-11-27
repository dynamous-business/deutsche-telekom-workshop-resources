"""Telegram entry point for the DGX Smart Home bot.

Requires TELEGRAM_BOT_TOKEN and TELEGRAM_ALLOWED_USER_IDS in .env (see
.env.example). Run with:
    python bot.py

Smart-home requests are submitted synchronously (fast) via agent.py's
pipeline_gateway_mcp tool call, but their result arrives later, out of
band, on the magic_loop_layer Kafka pipeline's response topic — this file
also runs a background consumer (started in post_init, stopped in
post_shutdown) that pushes that result into the right chat whenever it
shows up, independent of any incoming Telegram update.
"""

import asyncio
import json
import logging
import os
from pathlib import Path

from aiokafka import AIOKafkaConsumer, AIOKafkaProducer
from dotenv import load_dotenv
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import Application, ContextTypes, MessageHandler, filters
from telegram.ext import CommandHandler

from agent import build_runner, generate_reply, reset_session
from dialogs import reply_for, update_dialogs

load_dotenv(Path(__file__).parent / ".env")

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("dgx_smart_home.bot")

ALLOWED_USER_IDS = {
    int(uid) for uid in os.environ.get("TELEGRAM_ALLOWED_USER_IDS", "").split(",") if uid.strip()
}

REDPANDA_BOOTSTRAP_SERVERS = os.environ.get("REDPANDA_BOOTSTRAP_SERVERS", "192.168.2.230:9092")
# Each pipeline stage that can produce a customer-facing message gets its
# own topic; the bot listens to all of them and just needs chat_id +
# message in the payload. trailblazer (charting_agent) only publishes for
# the plausible=true tickets it actually charts. Add further stages'
# topics here as they're built.
#
# Deliberately NOT "pipeline.smart_home.prefiltered" directly: pre_filter
# verdicts are relayed synchronously by pipeline_gateway_mcp's
# submit_smart_home_request tool call in the same Telegram turn whenever
# they arrive in time (see that file). Only verdicts that arrive too late
# for that wait get forwarded here, once, on the fallback topic below —
# listening to the raw prefiltered topic here too used to show the user
# every in-time verdict twice.
# Dialogs (see dialogs.py): question_resolver and the triage loop open one
# with a chat on this topic; the chat's replies go to the topic the dialog
# names (question_resolver's question_reply by default).
TOPIC_QUESTION_PROMPT = "pipeline.smart_home.question_prompt"
TOPIC_PREFILTERED_FALLBACK = "pipeline.smart_home.prefiltered_fallback"
# Published by summarizer_agent once every ticket in an effort has
# closed and it has written PRD.md + spec.md — see
# magic_loop_layer/trailblazer/summarizer_agent/consumer.py.
TOPIC_EFFORT_SUMMARIZED = "pipeline.smart_home.summarized"
# Published by development_agent once it has driven Pi to build/install the
# resolved spec into smart_home_center/ — see
# magic_loop_layer/development_loop/development_agent/consumer.py.
TOPIC_EFFORT_DEVELOPED = "pipeline.smart_home.developed"
# Published by any effort stage (environment, tests, development) that
# stops the pipeline for an effort — a spec gap, an untestable spec, a
# rejected result — so the customer learns what needs a human — see
# magic_loop_layer/development_loop/effort_stage_consumer.py.
TOPIC_EFFORT_BLOCKED = "pipeline.smart_home.blocked"
PIPELINE_RESPONSE_TOPICS = (
    TOPIC_PREFILTERED_FALLBACK,
    "pipeline.smart_home.charted",
    TOPIC_QUESTION_PROMPT,
    TOPIC_EFFORT_SUMMARIZED,
    TOPIC_EFFORT_DEVELOPED,
    TOPIC_EFFORT_BLOCKED,
)
PIPELINE_CONSUMER_GROUP = "dgx-smart-home-bot"


def _is_allowed(user_id: int) -> bool:
    return user_id in ALLOWED_USER_IDS


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not _is_allowed(update.effective_user.id):
        logger.warning("Ignoring /start from unauthorized user_id=%s", update.effective_user.id)
        return
    await update.message.reply_text("Hi! I'm the DGX Smart Home bot. Just write me a message.")


async def reset_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not _is_allowed(update.effective_user.id):
        logger.warning("Ignoring /reset from unauthorized user_id=%s", update.effective_user.id)
        return
    chat_id = str(update.effective_chat.id)
    runner = context.application.bot_data["runner"]
    await reset_session(runner, user_id=chat_id, session_id=chat_id)
    await update.message.reply_text("History cleared. Let's start fresh!")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    if not _is_allowed(user_id):
        logger.warning("Ignoring message from unauthorized user_id=%s", user_id)
        return

    chat_id = str(update.effective_chat.id)

    # A pipeline service (question_resolver, the triage loop) may have an
    # open dialog with this chat — see TOPIC_QUESTION_PROMPT handling in
    # consume_pipeline_responses(). While one is open, this chat's
    # messages are that dialog's replies, not general chatbot input; route
    # them to the dialog's reply topic instead of running the normal agent.
    active_dialogs = context.application.bot_data["active_question_dialogs"]
    dialog = active_dialogs.get(chat_id)
    if dialog is not None:
        producer = context.application.bot_data["producer"]
        await context.bot.send_chat_action(chat_id=update.effective_chat.id, action=ChatAction.TYPING)
        await producer.send_and_wait(*reply_for(dialog, chat_id, update.message.text))
        return

    runner = context.application.bot_data["runner"]

    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action=ChatAction.TYPING)
    try:
        reply = await generate_reply(runner, update.message.text, user_id=chat_id, session_id=chat_id)
    except Exception:
        logger.exception("Failed to generate a reply for chat_id=%s", chat_id)
        await update.message.reply_text("Sorry, something went wrong talking to the model. Please try again.")
        return

    await update.message.reply_text(reply)


async def consume_pipeline_responses(application: Application) -> None:
    """Push pipeline results into their originating chat as they arrive."""
    consumer = AIOKafkaConsumer(
        *PIPELINE_RESPONSE_TOPICS,
        bootstrap_servers=REDPANDA_BOOTSTRAP_SERVERS,
        group_id=PIPELINE_CONSUMER_GROUP,
        value_deserializer=lambda v: json.loads(v.decode("utf-8")),
        auto_offset_reset="latest",
        enable_auto_commit=True,
    )
    active_dialogs = application.bot_data["active_question_dialogs"]

    await consumer.start()
    logger.info("Listening for pipeline responses on %s", ", ".join(PIPELINE_RESPONSE_TOPICS))
    try:
        async for record in consumer:
            result = record.value
            chat_id = result.get("chat_id")
            message = result.get("message", "")
            if not chat_id or not message:
                logger.warning("Skipping malformed pipeline response: %r", result)
                continue

            if record.topic == TOPIC_QUESTION_PROMPT:
                # "open" = a service is waiting on this chat's next reply —
                # handle_message() routes there instead of the general
                # chatbot. "closed" = the dialog ended; back to normal chat.
                update_dialogs(active_dialogs, result)

            try:
                await application.bot.send_message(chat_id=int(chat_id), text=message)
            except Exception:
                logger.exception("Failed to deliver pipeline response to chat_id=%s", chat_id)
    finally:
        await consumer.stop()


async def post_init(application: Application) -> None:
    application.bot_data["runner"] = await build_runner()
    application.bot_data["active_question_dialogs"] = {}
    producer = AIOKafkaProducer(
        bootstrap_servers=REDPANDA_BOOTSTRAP_SERVERS,
        value_serializer=lambda v: json.dumps(v).encode("utf-8"),
    )
    await producer.start()
    application.bot_data["producer"] = producer
    application.bot_data["pipeline_consumer_task"] = asyncio.create_task(
        consume_pipeline_responses(application)
    )


async def post_shutdown(application: Application) -> None:
    task = application.bot_data.get("pipeline_consumer_task")
    if task:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass
    producer = application.bot_data.get("producer")
    if producer:
        await producer.stop()


def main() -> None:
    if not ALLOWED_USER_IDS:
        logger.warning(
            "TELEGRAM_ALLOWED_USER_IDS is not set — the bot will not respond to anyone. "
            "Set it in .env to your Telegram user id(s)."
        )

    token = os.environ["TELEGRAM_BOT_TOKEN"]
    application = (
        Application.builder()
        .token(token)
        .post_init(post_init)
        .post_shutdown(post_shutdown)
        .build()
    )

    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("reset", reset_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("Starting DGX Smart Home bot (long polling)...")
    application.run_polling()


if __name__ == "__main__":
    main()
