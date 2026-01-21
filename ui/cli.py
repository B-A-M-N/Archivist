import sys
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.theme import Theme
from rich.align import Align
from core.loop import run_research

# Matrix Theme definition
matrix_theme = Theme({
    "info": "bold bright_green",
    "warning": "bold yellow",
    "error": "bold red",
    "matrix.header": "bold bright_green",
    "matrix.border": "bright_green",
    "matrix.text": "bright_green",
    "matrix.dim": "dim bright_green",
    "matrix.highlight": "bold white on green",
})

console = Console(theme=matrix_theme)

def print_banner():
    banner = """
 █████╗ ██████╗  ██████╗██╗  ██╗██╗██╗   ██╗██╗███████╗████████╗
██╔══██╗██╔══██╗██╔════╝██║  ██║██║██║   ██║██║██╔════╝╚══██╔══╝
███████║██████╔╝██║     ███████║██║██║   ██║██║███████╗   ██║   
██╔══██║██╔══██╗██║     ██╔══██║██║╚██╗ ██╔╝██║╚════██║   ██║   
██║  ██║██║  ██║╚██████╗██║  ██║██║ ╚████╔╝ ██║███████║   ██║   
╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝╚═╝  ╚═╝╚═╝  ╚═══╝  ╚═╝╚══════╝   ╚═╝   
"""
    console.print(Panel(Align.center(banner), style="matrix.border", title="[matrix.header] SYSTEM ONLINE [/]", subtitle="[matrix.dim] v1.0.0 [/]"))
    console.print(Align.center("[matrix.dim]THE LOCAL DEEP RESEARCH ENGINE[/]"))
    console.print(Align.center("[matrix.dim]--------------------------------[/]"))

def get_multiline_input():
    console.print("\n[matrix.text]INPUT REQUIRED. ENTER RESEARCH PARAMETERS.[/]")
    console.print("[matrix.dim](Type [bold white]'END'[/] on a new line to execute protocol)[/]")
    lines = []
    try:
        while True:
            line = console.input("[matrix.text]>[/] ")
            if line.strip().upper() == 'END':
                break
            lines.append(line)
    except EOFError:
        pass
    return "\n".join(lines).strip()

def start():
    print_banner()
    
    while True:
        question = get_multiline_input()
        
        if not question:
            continue
            
        if question.lower() in ['exit', 'quit']:
            console.print("[matrix.text]TERMINATING UPLINK...[/]")
            break
            
        with console.status("[bold bright_green]NAVIGATING INFORMATION STREAM...[/]", spinner="dots2", spinner_style="bright_green"):
            try:
                answer_data = run_research(question)
            except Exception as e:
                console.print(f"[error]SYSTEM FAILURE: {e}[/]")
                import traceback
                traceback.print_exc()
                continue

        console.print("\n")
        console.print(Panel(Markdown(answer_data["answer"]), title="[matrix.header] FINAL REPORT [/]", style="matrix.border"))
        
        sources = answer_data.get("sources", [])
        if sources:
            console.print("\n[matrix.header]--- DATA ORIGINS ---[/]")
            for s in sources:
                console.print(f"[matrix.dim]- {s}[/]")
        console.print("\n[matrix.dim]" + "="*40 + "[/]\n")

if __name__ == "__main__":
    start()