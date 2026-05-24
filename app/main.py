import os

from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel

from app.config import ROOT_DIR, SOP_PATH
from app.domain.models import ConversationState
from app.providers.llm_provider import LocalFallbackProvider, LLMProvider
from app.services.conversation import ConversationService
from app.services.sop_loader import load_sop


console = Console()


def build_llm_provider() -> LLMProvider:
    env_path = ROOT_DIR / ".env"
    load_dotenv(dotenv_path=env_path, override=True)

    use_gemini = os.getenv("USE_GEMINI", "false").strip().lower() == "true"
    gemini_key_exists = bool(os.getenv("GEMINI_API_KEY"))
    gemini_model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    console.print(
        f"[dim]Provider config -> USE_GEMINI={use_gemini}, "
        f"GEMINI_API_KEY_PRESENT={gemini_key_exists}, "
        f"GEMINI_MODEL={gemini_model}[/dim]"
    )

    if not use_gemini:
        return LocalFallbackProvider()

    try:
        from app.providers.gemini_provider import GeminiProvider

        return GeminiProvider()
    except Exception as error:
        console.print(
            f"[yellow]Gemini unavailable. Falling back to local summary engine. "
            f"Reason: {error}[/yellow]"
        )
        return LocalFallbackProvider()


def main() -> None:
    sop = load_sop(SOP_PATH)
    llm_provider = build_llm_provider()

    service = ConversationService(
        sop=sop,
        llm_provider=llm_provider,
    )

    state = ConversationState()
    provider_name = llm_provider.__class__.__name__

    console.print(
        Panel.fit(
            "Closira / Breakout AI Support Workflow Prototype\n\n"
            "Business: Bloom Aesthetics Clinic\n"
            f"Summary Provider: {provider_name}\n\n"
            "Type 'summary' to generate final conversation summary.\n"
            "Type 'quit' to exit without summary.",
            title="Stage 2 CLI",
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