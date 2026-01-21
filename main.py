import os
import sys
import warnings
from contextlib import redirect_stderr

# [SYSTEM: MASTER SILENCE PROTOCOL]
# This must execute before ANY other imports to prevent library leaks.
os.environ["PYTHONWARNINGS"] = "ignore"
os.environ["ANONYMIZED_TELEMETRY"] = "False"
os.environ["CHROMA_SERVER_NOINTERACTIVE"] = "True"
os.environ["PYTHONIOENCODING"] = "utf-8"

# Surgical suppression of the persistent Pydantic/Chroma leak
import sys
import warnings
# warnings.filterwarnings("ignore", message=".*model_fields.*")

warnings.filterwarnings("ignore", category=DeprecationWarning)

def main():
    # Redirect all library noise to a null sink
    with open(os.devnull, 'w') as fnull:
        with redirect_stderr(fnull):
            from ui import cli
            cli.start()

if __name__ == "__main__":
    main()
