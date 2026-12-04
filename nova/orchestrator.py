from nova.brain import generate_response
from nova.database import database
from nova.intent import detect_intent
from nova.memory import search_memories
from nova.tools import create_folder, open_application, system_status
from nova.internet import search_web


async def handle_message(message: str) -> dict:
    database.execute(
        "INSERT INTO messages(role, content) VALUES (?, ?)",
        ("user", message),
    )
    normalized = message.lower().strip()
    intent = detect_intent(message)

    if intent.name == "system_status":
        data = system_status()
        answer = (
            f"NOVA system status: CPU {data['cpu_percent']}%, "
            f"memory {data['memory']['percent']}%, "
            f"disk {data['disk']['percent']}%."
        )
    elif intent.name == "open_application":
        app_name = intent.entities["application"]
        try:
            result = open_application(app_name)
            answer = f"Opened {app_name}."
        except (ValueError, OSError) as exc:
            answer = f"I could not open that application: {exc}"
    elif intent.name == "create_folder":
        name = intent.entities["name"]
        try:
            result = create_folder(name)
            answer = f"Created folder: {result['path']}"
        except (ValueError, PermissionError, FileExistsError) as exc:
            answer = f"I could not create the folder: {exc}"
    elif intent.name == "search_web":
        try:
            results = search_web(intent.entities["query"])
            answer = "\n".join(
                f"- {item['title']}: {item['url']}" for item in results
            ) or "No search results were found."
        except Exception as exc:
            answer = f"Web search failed: {exc}"
    else:
        memories = search_memories(message, 5)
        context = "\n".join(memory["content"] for memory in memories)
        answer = await generate_response(
            f"{message}\n\nRelevant approved memories:\n{context}" if context else message
        )

    database.execute(
        "INSERT INTO messages(role, content) VALUES (?, ?)",
        ("assistant", answer),
    )
    return {"response": answer}
