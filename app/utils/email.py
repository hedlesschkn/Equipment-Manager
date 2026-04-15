from flask import current_app, render_template_string
from flask_mail import Message


def _mail():
    from app import mail
    return mail


LOAN_TEMPLATE = """
Hi {{ user_name }},

A {{ item_name }} has been checked out to you from the {{ makerspace_name }}.

  📦 Item:     {{ item_name }} ({{ quantity }} unit{{ 's' if quantity > 1 else '' }})
  📅 Due date: {{ due_date }}
  📍 Location: {{ location }}

Please return it on time so others can use it too.
If you need an extension, contact the makerspace staff.

Need help? Scan the QR code on the item or visit:
{{ item_url }}

Thanks,
{{ makerspace_name }}
"""

RETURN_TEMPLATE = """
Hi {{ user_name }},

Your loan has been returned — thank you!

  ✅ Item returned: {{ item_name }}
  📅 Returned on:  {{ return_date }}

Thanks for keeping our inventory in good shape.

{{ makerspace_name }}
"""

REMINDER_TEMPLATE = """
Hi {{ user_name }},

This is a friendly reminder that your borrowed item is due soon.

  📦 Item:     {{ item_name }}
  📅 Due date: {{ due_date }}

Please return it to the {{ makerspace_name }} by the due date.

{{ item_url }}

Thanks,
{{ makerspace_name }}
"""

OVERDUE_TEMPLATE = """
Hi {{ user_name }},

The following item borrowed from the {{ makerspace_name }} is OVERDUE.

  📦 Item:      {{ item_name }}
  📅 Was due:   {{ due_date }}
  📅 Days late: {{ days_late }}

Please return it as soon as possible.

{{ item_url }}

{{ makerspace_name }}
"""


def _render(template_str, **kwargs):
    from jinja2 import Environment
    env = Environment()
    tmpl = env.from_string(template_str)
    return tmpl.render(**kwargs)


def _base_ctx(loan):
    makerspace_name = current_app.config.get('MAKERSPACE_NAME', 'Makerspace')
    base_url = current_app.config.get('BASE_URL', 'http://localhost:5000')
    item_url = f"{base_url.rstrip('/')}/items/{loan.item.slug}"
    due_str  = loan.due_date.strftime('%B %d, %Y') if loan.due_date else 'No due date'
    return dict(
        user_name      = loan.user.name,
        item_name      = loan.item.name,
        quantity       = loan.quantity,
        due_date       = due_str,
        location       = loan.item.location or 'Makerspace',
        item_url       = item_url,
        makerspace_name = makerspace_name,
    )


def send_loan_email(loan):
    if not current_app.config.get('MAIL_USERNAME'):
        return
    ctx  = _base_ctx(loan)
    body = _render(LOAN_TEMPLATE, **ctx)
    msg  = Message(
        subject   = f'[{ctx["makerspace_name"]}] Item checked out: {loan.item.name}',
        recipients = [loan.user.email],
        body       = body,
    )
    _mail().send(msg)


def send_return_email(loan):
    if not current_app.config.get('MAIL_USERNAME'):
        return
    ctx = _base_ctx(loan)
    ctx['return_date'] = loan.return_date.strftime('%B %d, %Y') if loan.return_date else 'Today'
    body = _render(RETURN_TEMPLATE, **ctx)
    msg  = Message(
        subject   = f'[{ctx["makerspace_name"]}] Item returned: {loan.item.name}',
        recipients = [loan.user.email],
        body       = body,
    )
    _mail().send(msg)


def send_reminder_email(loan):
    if not current_app.config.get('MAIL_USERNAME'):
        return
    ctx  = _base_ctx(loan)
    body = _render(REMINDER_TEMPLATE, **ctx)
    msg  = Message(
        subject   = f'[{ctx["makerspace_name"]}] Reminder: {loan.item.name} due soon',
        recipients = [loan.user.email],
        body       = body,
    )
    _mail().send(msg)
    loan.reminder_sent = True


def send_overdue_email(loan):
    if not current_app.config.get('MAIL_USERNAME'):
        return
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc)
    due = loan.due_date.replace(tzinfo=timezone.utc) if loan.due_date else now
    days_late = (now - due).days

    ctx = _base_ctx(loan)
    ctx['days_late'] = days_late
    body = _render(OVERDUE_TEMPLATE, **ctx)
    msg  = Message(
        subject   = f'[{ctx["makerspace_name"]}] OVERDUE: {loan.item.name}',
        recipients = [loan.user.email],
        body       = body,
    )
    _mail().send(msg)
    loan.overdue_sent = True
