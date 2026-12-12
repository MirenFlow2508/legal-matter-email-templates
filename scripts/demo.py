import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.infrai_email import InfraiEmail
from src.lifecycle_mail import Matter, prepare_lifecycle_mail


def main() -> None:
    recipient = os.environ["DEMO_EMAIL_TO"]
    matter = Matter("MAT-104", recipient, "deadline", "2026-11-14")
    template, rendered = prepare_lifecycle_mail(InfraiEmail(), matter)
    print({"template_id": template.template_id, "name": template.name, "preview": rendered})


if __name__ == "__main__":
    main()
