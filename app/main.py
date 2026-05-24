from rich.console import Console
from rich.panel import Panel

from app.config import SOP_PATH
from app.domain.models import ConversationState
from app.providers.llm_provider import LocalFallbackProvider
from app.services.conversation import ConversationService
from app.services.sop_loader import load_sop


console = Console()


def main() -> None:
    sop = load_sop(SOP_PATH)
    llm_provider = LocalFallbackProvider()

    service = ConversationService(
        sop=sop,
        llm_provider=llm_provider,
    )

    state = ConversationState()

    console.print(
        Panel.fit(
            "Closira / Breakout AI Support Workflow Prototype\n\n"
            "Business: Bloom Aesthetics Clinic\n"
            "Mode: Local fallback engine\n\n"
            "Type 'summary' to generate final conversation summary.\n"
            "Type 'quit' to exit without summary.",
            title="Stage 1 CLI",
        )
    )

    while True:
        user_message = console.input("\n[bold cyan]Customer:[/bold cyan] ").strip()

        if not user_message:
            console.print("[yellow]Please enter a message.[/yellow]")
            continue

        if user_message.lower() == "quit":
            console.print("[yellow]Exited without summary.[/yellow]")
            break

        state = service.process_user_message(state, user_message)

        console.print("\n[bold green]AI Assistant:[/bold green]")
        console.print(state.last_ai_response)

        if state.session_complete:
            console.print("\n[bold yellow]Session complete.[/bold yellow]")
            break


if __name__ == "__main__":
    main()