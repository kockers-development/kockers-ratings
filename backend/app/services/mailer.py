from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import html
import logging
import os
import smtplib

import httpx

from app.config import settings

logger = logging.getLogger("kockers.mailer")

_INK = "#0B0B0D"
_CREAM = "#F6F2E9"
_OUTER_BG = "#EAE4D7"
_YELLOW = "#F7D13E"
_BLUE = "#1646CE"
_RED = "#D92D20"
_RED_SOFT = "#FEF2F2"
_SURFACE_SOFT = "#ECE7DA"
_MUTED = "#4A4A55"


def _public_base_url() -> str:
    if settings.PUBLIC_BASE_URL and settings.PUBLIC_BASE_URL.strip():
        return settings.PUBLIC_BASE_URL.strip().rstrip("/")
    for env_key in ("VERCEL_PROJECT_PRODUCTION_URL", "VERCEL_URL"):
        raw = os.environ.get(env_key, "").strip()
        if raw:
            return raw.rstrip("/") if "://" in raw else f"https://{raw.rstrip('/')}"
    return "https://kockers.app"


def _render_email_html(
    *,
    eyebrow: str,
    title: str,
    accent_color: str,
    accent_ink: str,
    paragraphs_html: list[str],
    highlight_title: str | None = None,
    highlight_body_html: str | None = None,
    highlight_bg: str = _SURFACE_SOFT,
    cta_label: str | None = None,
    cta_url: str | None = None,
    cta_bg: str = _BLUE,
    cta_ink: str = "#FFFFFF",
    footer_note: str = "Это автоматическое письмо от Kockers Ratings.",
) -> str:
    safe_eyebrow = html.escape(eyebrow, quote=True)
    safe_title = html.escape(title, quote=True)
    safe_footer = html.escape(footer_note, quote=True)

    body_blocks = "".join(
        f'<tr><td style="padding:0 0 14px 0;font-family:-apple-system,BlinkMacSystemFont,\'Segoe UI\',Roboto,Arial,sans-serif;'
        f'font-size:15px;line-height:1.55;color:{_INK};">{p}</td></tr>'
        for p in paragraphs_html
    )

    highlight_block = ""
    if highlight_body_html:
        safe_hl_title = html.escape(highlight_title or "", quote=True)
        title_line = (
            f'<div style="font-family:\'Courier New\',Courier,monospace;font-size:11px;font-weight:700;'
            f'letter-spacing:0.08em;text-transform:uppercase;color:{accent_color};margin-bottom:8px;">'
            f'{safe_hl_title}</div>'
            if safe_hl_title
            else ""
        )
        highlight_block = (
            f'<tr><td style="padding:4px 0 18px 0;">'
            f'<table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" '
            f'style="background-color:{highlight_bg};border:2px solid {_INK};border-radius:20px;">'
            f'<tr><td style="padding:16px 18px;font-family:-apple-system,BlinkMacSystemFont,\'Segoe UI\',Roboto,Arial,sans-serif;'
            f'font-size:14px;line-height:1.55;color:{_INK};">'
            f'{title_line}{highlight_body_html}'
            f'</td></tr></table></td></tr>'
        )

    cta_block = ""
    if cta_label and cta_url:
        safe_cta_label = html.escape(cta_label, quote=True)
        safe_cta_url = html.escape(cta_url, quote=True)
        cta_block = (
            f'<tr><td style="padding:6px 0 18px 0;" align="left">'
            f'<table role="presentation" cellspacing="0" cellpadding="0" border="0">'
            f'<tr><td align="center" style="border-radius:999px;background-color:{cta_bg};'
            f'border:2px solid {_INK};box-shadow:4px 4px 0 {_INK};">'
            f'<a href="{safe_cta_url}" target="_blank" rel="noopener noreferrer" '
            f'style="display:inline-block;padding:13px 28px;font-family:-apple-system,BlinkMacSystemFont,\'Segoe UI\',Roboto,Arial,sans-serif;'
            f'font-size:14px;font-weight:700;color:{cta_ink};text-decoration:none;border-radius:999px;">'
            f'{safe_cta_label}</a></td></tr></table></td></tr>'
        )

    return f"""<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>{safe_title}</title>
</head>
<body style="margin:0;padding:0;background-color:{_OUTER_BG};color:{_INK};">
  <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="background-color:{_OUTER_BG};">
    <tr>
      <td align="center" style="padding:32px 16px;">
        <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="max-width:580px;">
          <tr>
            <td style="background-color:{_CREAM};border:2px solid {_INK};border-radius:24px;box-shadow:6px 6px 0 {_INK};padding:28px 26px;">
              <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0">
                <tr>
                  <td style="padding:0 0 18px 0;">
                    <table role="presentation" cellspacing="0" cellpadding="0" border="0">
                      <tr>
                        <td style="background-color:{_YELLOW};border:2px solid {_INK};border-radius:999px;padding:5px 14px;font-family:'Courier New',Courier,monospace;font-size:11px;font-weight:700;letter-spacing:0.08em;color:{_INK};">
                          KOCKERS RATINGS
                        </td>
                        <td width="8"></td>
                        <td style="background-color:{accent_color};border:2px solid {_INK};border-radius:999px;padding:5px 14px;font-family:'Courier New',Courier,monospace;font-size:11px;font-weight:700;letter-spacing:0.06em;text-transform:uppercase;color:{accent_ink};">
                          {safe_eyebrow}
                        </td>
                      </tr>
                    </table>
                  </td>
                </tr>
                <tr>
                  <td style="padding:0 0 14px 0;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Arial,sans-serif;font-size:24px;line-height:1.25;font-weight:800;color:{_INK};">
                    {safe_title}
                  </td>
                </tr>
                {body_blocks}
                {highlight_block}
                {cta_block}
                <tr>
                  <td style="padding:14px 0 0 0;border-top:2px solid {_INK};font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Arial,sans-serif;font-size:12px;line-height:1.5;color:{_MUTED};">
                    {safe_footer}
                  </td>
                </tr>
              </table>
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>"""


def send_email(
    to_email: str,
    subject: str,
    html_body: str,
    text_body: str,
) -> bool:
    """Send an email via Resend API or SMTP; logs warning and returns False if unconfigured or failed."""
    resend_key = (settings.RESEND_API_KEY or "").strip()
    if resend_key:
        try:
            resp = httpx.post(
                "https://api.resend.com/emails",
                headers={
                    "Authorization": f"Bearer {resend_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "from": settings.MAIL_FROM,
                    "to": [to_email],
                    "subject": subject,
                    "html": html_body,
                    "text": text_body,
                },
                timeout=10.0,
            )
            if 200 <= resp.status_code < 300:
                return True
            logger.warning(
                "Resend API rejected email (%s): status=%s body=%s",
                subject,
                resp.status_code,
                resp.text[:300],
            )
            return False
        except Exception as exc:
            logger.warning("Resend API error sending email (%s): %s", subject, exc)
            return False

    smtp_host = (settings.SMTP_HOST or "").strip()
    smtp_user = (settings.SMTP_USER or "").strip()
    smtp_password = settings.SMTP_PASSWORD or ""
    if smtp_host and smtp_user and smtp_password:
        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = settings.MAIL_FROM or smtp_user
            msg["To"] = to_email
            msg.attach(MIMEText(text_body, "plain", "utf-8"))
            msg.attach(MIMEText(html_body, "html", "utf-8"))

            if settings.SMTP_USE_SSL:
                with smtplib.SMTP_SSL(smtp_host, settings.SMTP_PORT, timeout=10) as server:
                    server.login(smtp_user, smtp_password)
                    server.send_message(msg)
            else:
                with smtplib.SMTP(smtp_host, settings.SMTP_PORT, timeout=10) as server:
                    if settings.SMTP_USE_TLS:
                        server.ehlo()
                        server.starttls()
                        server.ehlo()
                    server.login(smtp_user, smtp_password)
                    server.send_message(msg)
            return True
        except Exception as exc:
            logger.warning("SMTP error sending email (%s): %s", subject, exc)
            return False

    logger.warning(
        "Email delivery skipped (%s): neither RESEND_API_KEY nor SMTP credentials are configured.",
        subject,
    )
    return False


def send_registration_approved(email: str, username: str) -> bool:
    """Send account approval email in Kockers Ratings Premium Street style."""
    safe_user = html.escape(username, quote=True)
    login_url = f"{_public_base_url()}/login"
    subject = "Заявка в Kockers Ratings одобрена"

    html_body = _render_email_html(
        eyebrow="Доступ открыт",
        title="Заявка одобрена",
        accent_color=_BLUE,
        accent_ink="#FFFFFF",
        paragraphs_html=[
            f"Привет, <strong>@{safe_user}</strong>.",
            "Администратор проверил твою заявку — аккаунт в Kockers Ratings активирован.",
            "Теперь можно войти на сайт, добавлять новые объекты, собирать коллекции и выставлять оценки по 7 критериям.",
        ],
        cta_label="Войти в аккаунт",
        cta_url=login_url,
        cta_bg=_BLUE,
        cta_ink="#FFFFFF",
    )
    text_body = (
        f"Привет, @{username}.\n\n"
        "Администратор проверил твою заявку — аккаунт в Kockers Ratings активирован.\n"
        f"Войти можно по ссылке: {login_url}\n"
    )
    return send_email(email, subject, html_body, text_body)


def send_registration_rejected(email: str, username: str, reason: str) -> bool:
    """Send account rejection email with highlighted reason block."""
    safe_user = html.escape(username, quote=True)
    safe_reason = html.escape(reason, quote=True).replace("\n", "<br />")
    subject = "Заявка в Kockers Ratings отклонена"

    html_body = _render_email_html(
        eyebrow="Отказ",
        title="Заявка отклонена",
        accent_color=_RED,
        accent_ink="#FFFFFF",
        paragraphs_html=[
            f"Привет, <strong>@{safe_user}</strong>.",
            "Администратор рассмотрел твою заявку на регистрацию и отклонил её.",
        ],
        highlight_title="Причина отказа",
        highlight_body_html=safe_reason,
        highlight_bg=_RED_SOFT,
        footer_note="Если у тебя есть вопросы по решению, напиши администратору площадки.",
    )
    text_body = (
        f"Привет, @{username}.\n\n"
        "Администратор отклонил твою заявку на регистрацию в Kockers Ratings.\n"
        f"Причина отказа: {reason}\n"
    )
    return send_email(email, subject, html_body, text_body)


def send_password_reset(email: str, username: str, reset_url: str) -> bool:
    """Send password reset email with one-time link (valid for 30 minutes)."""
    safe_user = html.escape(username, quote=True)
    safe_url = html.escape(reset_url, quote=True)
    subject = "Сброс пароля — Kockers Ratings"

    html_body = _render_email_html(
        eyebrow="Пароль",
        title="Сброс пароля",
        accent_color=_YELLOW,
        accent_ink=_INK,
        paragraphs_html=[
            f"Привет, <strong>@{safe_user}</strong>.",
            "Мы получили запрос на смену пароля для твоего аккаунта в Kockers Ratings.",
            "Задай новый пароль по ссылке ниже — она действует 30 минут.",
        ],
        cta_label="Сменить пароль",
        cta_url=reset_url,
        cta_bg=_BLUE,
        cta_ink="#FFFFFF",
        highlight_title="Если кнопка не открывается",
        highlight_body_html=(
            f'Скопируй ссылку в браузер:<br />'
            f'<a href="{safe_url}" style="color:{_BLUE};word-break:break-all;">{safe_url}</a>'
        ),
        footer_note="Если ты не запрашивал смену пароля, проигнорируй это письмо — текущий пароль продолжит работать.",
    )
    text_body = (
        f"Привет, @{username}.\n\n"
        "Мы получили запрос на смену пароля в Kockers Ratings.\n"
        f"Перейди по ссылке (действует 30 минут): {reset_url}\n\n"
        "Если ты не запрашивал сброс пароля, проигнорируй это письмо.\n"
    )
    return send_email(email, subject, html_body, text_body)
