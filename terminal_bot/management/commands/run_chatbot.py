"""
Django management command to run a ChatterBot-based chatbot
in the terminal.

Run with:
    python manage.py run_chatbot
"""

import random
from django.core.management.base import BaseCommand
from chatterbot import ChatBot
from chatterbot.trainers import ListTrainer


class Command(BaseCommand):
    help = "Run a terminal-based chatbot using ChatterBot."

    def handle(self, *args, **options):

        chatbot = ChatBot(
            "TerminalBot",
            storage_adapter="chatterbot.storage.SQLStorageAdapter",
            database_uri="sqlite:///chatbot_database.sqlite3",
            logic_adapters=[
                "chatterbot.logic.BestMatch",
                "chatterbot.logic.MathematicalEvaluation",
                "chatterbot.logic.TimeLogicAdapter",
            ],
        )

        trainer = ListTrainer(chatbot)

        # Basic example training - simple, not overlinked
        trainer.train([
            "Good morning!",
            "Good morning! How are you doing?",
        ])

        trainer.train([
            "Good morning! How are you doing?",
            "I am doing very well, thank you for asking.",
        ])

        trainer.train([
            "How are you?",
            "I am doing very well, thank you for asking.",
        ])

        trainer.train([
            "Hi",
            "Hello!",
        ])

        trainer.train([
            "Bye",
            "Goodbye! Have a great day.",
        ])

        self.stdout.write(self.style.SUCCESS("Chatbot is ready!"))
        self.stdout.write(self.style.WARNING("Type 'quit' or 'exit' to stop.\n"))

        # We use this to know what the bot said last
        last_bot_message = ""

        # Predefined random hat responses
        hat_responses = [
            "That’s awesome! I like hats with simple, clean designs.",
            "Nice! Do you prefer caps, beanies, or bucket hats?",
            "Great choice! Patterned caps can look really stylish.",
            "Cool! Hats with minimal logos are my favorite.",
        ]

        try:
            while True:
                user_input = input("user: ").strip()

                if user_input.lower() in ("quit", "exit", "q"):
                    bot_text = "Goodbye! 👋"
                    self.stdout.write(f"bot: {bot_text}")
                    break

                if not user_input:
                    continue

                lower_input = user_input.lower()

                # 1) Any "welcome" phrase -> Do you like hats?
                if "welcome" in lower_input:
                    bot_text = "Do you like hats?"
                    self.stdout.write(f"bot: {bot_text}")
                    last_bot_message = bot_text
                    continue

                # 2) If last bot message was "Do you like hats?" and user says yes
                if lower_input in ("yes", "yeah", "yup", "of course", "sure", "yes.", "yes!"):
                    if "do you like hats" in last_bot_message.lower():
                        bot_text = random.choice(hat_responses)
                        self.stdout.write(f"bot: {bot_text}")
                        last_bot_message = bot_text
                        continue

                # 3) Any message mentioning hat/cap directly -> random hat response
                if "hat" in lower_input or "cap" in lower_input:
                    bot_text = random.choice(hat_responses)
                    self.stdout.write(f"bot: {bot_text}")
                    last_bot_message = bot_text
                    continue

                # 4) Default: let ChatterBot respond
                bot_response = chatbot.get_response(user_input)
                bot_text = str(bot_response)
                self.stdout.write(f"bot: {bot_text}")
                last_bot_message = bot_text

        except KeyboardInterrupt:
            bot_text = "Chat ended by user. Goodbye!"
            self.stdout.write(f"\nbot: {bot_text}")