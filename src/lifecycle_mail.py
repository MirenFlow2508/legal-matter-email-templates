from __future__ import annotations

from dataclasses import dataclass

from .infrai_email import InfraiEmail, Template


@dataclass(frozen=True)
class Matter:
    matter_id: str
    recipient: str
    stage: str
    deadline: str | None = None


TEMPLATES = {
    "intake": ("Matter intake received", "<p>We received matter {{matter_id}} for {{recipient}}.</p>"),
    "signed": ("Signed document ready", "<p>Your signed document for {{matter_id}} is ready.</p>"),
    "deadline": ("Deadline follow-up", "<p>The {{matter_id}} deadline is {{deadline}}.</p>"),
}


def template_for(matter: Matter) -> tuple[str, str]:
    if matter.stage not in TEMPLATES:
        raise ValueError("stage must be intake, signed, or deadline")
    return TEMPLATES[matter.stage]


def prepare_lifecycle_mail(client: InfraiEmail, matter: Matter) -> tuple[Template, str]:
    subject, html = template_for(matter)
    template = client.create_template(f"legal-matter-{matter.matter_id}-{matter.stage}", subject, html)
    values = {"matter_id": matter.matter_id, "recipient": matter.recipient}
    if matter.deadline is not None:
        values["deadline"] = matter.deadline
    return template, client.preview_template(template.template_id, values)
