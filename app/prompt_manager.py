from app.config import BASE_DIR

BOT_REGISTRY = {

    "restaurant": {
        "name": "Restaurant Ordering Assistant",
        "description": "Food and ordering guidance",
        "folder": "usecase_1_restaurant"
    },

    "movie": {
        "name": "Movie Booking Assistant",
        "description": "Movie ticket booking guidance",
        "folder": "usecase_2_movie_booking"
    },

    "it_helpdesk": {
        "name": "IT Helpdesk Assistant",
        "description": "Technical troubleshooting",
        "folder": "usecase_3_it_helpdesk"
    },

    "credit_card": {
        "name": "Bank Credit Card Assistant",
        "description": "Credit card information",
        "folder": "usecase_4_credit_card"
    },

    "course_advisor": {
        "name": "College Course Advisor",
        "description": "Academic course guidance",
        "folder": "usecase_5_course_advisor"
    }
}

class BotNotFoundError(Exception):
    pass

class PromptManager:

    def __init__(self):

        self.prompts: dict[str, str] = {}

    def load_prompts(self) -> None:

        loaded_prompts = {}

        for bot_id, details in BOT_REGISTRY.items():

            prompt_path = (
                BASE_DIR
                / details["folder"]
                / "system_prompt.txt"
            )

            if not prompt_path.is_file():

                raise RuntimeError(
                    f"Prompt file not found: {prompt_path}"
                )

            prompt = prompt_path.read_text(
                encoding="utf-8"
            ).strip()

            if not prompt:

                raise RuntimeError(
                    f"System prompt is empty: {bot_id}"
                )

            loaded_prompts[bot_id] = prompt

        self.prompts = loaded_prompts

    def get_prompt(self, bot_id: str) -> str:

        if bot_id not in self.prompts:

            raise BotNotFoundError(
                f"Invalid chatbot: {bot_id}"
            )

        return self.prompts[bot_id]

    def get_available_bots(self) -> list[dict]:

        return [
            {
                "id": bot_id,
                "name": details["name"],
                "description": details["description"]
            }

            for bot_id, details in BOT_REGISTRY.items()
        ]

prompt_manager = PromptManager()