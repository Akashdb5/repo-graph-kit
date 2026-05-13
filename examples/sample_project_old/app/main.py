from app.service import generate_response


def route_handler(user_prompt: str) -> str:
    return generate_response(user_prompt)


def unused_helper() -> str:
    return "I might be dead code"
