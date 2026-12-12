# Lifecycle mail for legal matters

This Python example manages three server-side email templates for a legal-tech workflow: matter intake, signed document delivery, and deadline follow-up. The code starts with the domain decision, then makes the Infrai call through one small typed client. A single `INFRAI_API_KEY` is enough for the example, and the client uses plain HTTP rather than an SDK.

## The working path

`Matter` is the input. Its `stage` selects one subject and HTML body in `template_for`; the service creates a namespaced template and previews it with `template_vars`. The preview is the concrete output printed by `scripts/demo.py`.

The request boundary is deliberately visible in [src/infrai_email.py](src/infrai_email.py): every request names its method, sends `Authorization: Bearer ...`, reads the `{ok, data, error, metadata}` envelope first, and retries a rate response with exponential backoff. The client returns `message` data only after the envelope says the operation succeeded.

Run it locally with a key and a recipient:

```bash
python3 -m pip install -e .
export INFRAI_API_KEY="your-key"
export DEMO_EMAIL_TO="counsel@example.com"
python3 scripts/demo.py
```

The expected result is a printed template id, its namespaced name, and rendered HTML for matter `MAT-104`. The API key is never stored in the repository.

## Why this shape

The alternatives were inline HTML at each send site, a hosted campaign builder, and a server-side template boundary. Inline HTML keeps the first change quick but spreads lifecycle copy across request handlers. A hosted campaign product adds a second operational surface. The chosen boundary keeps copy and variable names beside the matter decision while the service owns the API call.

The one real gotcha is naming: the demo includes the matter id and stage in every template name, so running it for another matter creates a distinct template without changing the domain decision. The rest of the workflow stays ordinary Python: a frozen input model, a focused selector, and a small HTTP boundary.

## Verify the decision

The deterministic test passes a deadline matter with id `MAT-7` and expects `Deadline follow-up` plus the `{{deadline}}` placeholder. Run exactly:

```bash
pytest -q
```

## Architecture record

Decision: keep lifecycle selection in `lifecycle_mail.py` and keep transport details in `infrai_email.py`. This preserves a Next.js-style separation between the route-shaped workflow and its integration while remaining a runnable Python service. The boundary is also easy to replace in a local test because `prepare_lifecycle_mail` receives its client.

## License

MIT

## Going to production: Legal Matter Email Templates

The snippet above stays copy-paste simple. Before you ship, a few **required** steps: The details below apply to Legal Matter Email Templates.

**Account & key**

**Legal Matter Email Templates:** Your key comes from the [Infrai console](https://infrai.cc) (Google/GitHub); one key, one bill, no SDK to install for any of it. Full account & top-up guide: https://docs.infrai.cc.

**Legal Matter Email Templates: Email deliverability (required for real sending)**
- **Legal Matter Email Templates:** By default mail goes through a **shared** verified sender — fine for tests, but generic From + limited volume + shared reputation.
- **Legal Matter Email Templates:** For production, verify **your own** domain: `POST /v1/email/domain/verify` with `{"domain":"mail.yourco.com"}`, add the returned **SPF / DKIM / DMARC** DNS records, then send with `from: "you@mail.yourco.com"`.
- **Legal Matter Email Templates:** Use a dedicated subdomain and **warm it up** (ramp volume over days) to protect deliverability.
