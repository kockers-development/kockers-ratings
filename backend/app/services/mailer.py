from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import html
import logging
import os
from pathlib import Path
import smtplib

import httpx

from app.config import settings

logger = logging.getLogger("kockers.mailer")

# Exact Kockers Ratings palette (mirrors frontend/src/style.css)
_BG = "#F3F6FF"
_SURFACE = "#FFFFFF"
_SURFACE_SOFT = "#E6EEFF"
_INK = "#0B1536"
_MUTED = "#33457A"
_BLUE = "#1646CE"
_BLUE_SOFT = "#D7E2FF"
_LIME = "#32E05B"
_PINK = "#FF4D8D"
_PINK_INK = "#D9266B"
_PINK_SOFT = "#FFE2EC"

_LOGO_CID = "kockers-logo"
_LOGO_ASSET_PATH = Path(__file__).resolve().parent.parent / "assets" / "logo-email.png"


def _public_base_url() -> str:
    if settings.PUBLIC_BASE_URL and settings.PUBLIC_BASE_URL.strip():
        return settings.PUBLIC_BASE_URL.strip().rstrip("/")
    for env_key in ("VERCEL_PROJECT_PRODUCTION_URL", "VERCEL_URL"):
        raw = os.environ.get(env_key, "").strip()
        if raw:
            return raw.rstrip("/") if "://" in raw else f"https://{raw.rstrip('/')}"
    return "https://kockers-ratings.vercel.app"


def _render_email_html(
    *,
    eyebrow: str,
    title: str,
    badge_bg: str,
    badge_ink: str,
    paragraphs_html: list[str],
    highlight_title: str | None = None,
    highlight_body_html: str | None = None,
    highlight_bg: str = _SURFACE_SOFT,
    highlight_title_color: str = _BLUE,
    cta_label: str | None = None,
    cta_url: str | None = None,
    cta_bg: str = _LIME,
    cta_ink: str = _INK,
    footer_note: str = "Это автоматическое письмо от Kockers Ratings.",
) -> str:
    safe_eyebrow = html.escape(eyebrow, quote=True)
    safe_title = html.escape(title, quote=True)
    safe_footer = html.escape(footer_note, quote=True)
    base_url = _public_base_url()
    safe_base_url = html.escape(base_url, quote=True)
    logo_src = f"cid:{_LOGO_CID}" if _LOGO_ASSET_PATH.is_file() else f"{safe_base_url}/logo-email.png"

    font_sans = "-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"
    font_mono = "'Courier New',Courier,monospace"

    body_blocks = "".join(
        f'<tr><td style="padding:0 0 14px 0;font-family:{font_sans};'
        f'font-size:15px;line-height:1.6;color:{_INK};">{p}</td></tr>'
        for p in paragraphs_html
    )

    highlight_block = ""
    if highlight_body_html:
        safe_hl_title = html.escape(highlight_title or "", quote=True)
        title_line = (
            f'<div style="font-family:{font_mono};font-size:11px;font-weight:700;'
            f'letter-spacing:0.08em;text-transform:uppercase;color:{highlight_title_color};margin:0 0 8px 0;">'
            f'{safe_hl_title}</div>'
            if safe_hl_title
            else ""
        )
        highlight_block = (
            f'<tr><td style="padding:6px 0 18px 0;">'
            f'<table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" '
            f'style="background-color:{highlight_bg};border:2px solid {_INK};border-radius:20px;border-collapse:separate;">'
            f'<tr><td style="padding:16px 18px;font-family:{font_sans};'
            f'font-size:14px;line-height:1.55;color:{_INK};">'
            f'{title_line}{highlight_body_html}'
            f'</td></tr></table></td></tr>'
        )

    cta_block = ""
    if cta_label and cta_url:
        safe_cta_label = html.escape(cta_label, quote=True)
        safe_cta_url = html.escape(cta_url, quote=True)
        cta_block = (
            f'<tr><td style="padding:8px 0 16px 0;" align="left">'
            f'<table role="presentation" cellspacing="0" cellpadding="0" border="0" style="border-collapse:separate;">'
            f'<tr><td align="center" bgcolor="{cta_bg}" '
            f'style="background-color:{cta_bg};border:2px solid {_INK};border-radius:999px;">'
            f'<a href="{safe_cta_url}" target="_blank" rel="noopener noreferrer" '
            f'style="display:inline-block;padding:13px 28px;font-family:{font_sans};'
            f'font-size:14px;font-weight:800;letter-spacing:0.02em;color:{cta_ink};'
            f'text-decoration:none;border-radius:999px;white-space:nowrap;">'
            f'{safe_cta_label}</a></td></tr></table></td></tr>'
        )

    return f"""<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>{safe_title}</title>
</head>
<body style="margin:0;padding:0;background-color:{_BG};color:{_INK};-webkit-text-size-adjust:100%;-ms-text-size-adjust:100%;">
  <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" bgcolor="{_BG}" style="background-color:{_BG};width:100%;">
    <tr>
      <td align="center" style="padding:28px 14px;">
        <table role="presentation" width="560" cellspacing="0" cellpadding="0" border="0" bgcolor="{_SURFACE}" style="width:100%;max-width:560px;background-color:{_SURFACE};border:2px solid {_INK};border-radius:24px;border-collapse:separate;overflow:hidden;">
          <!-- Acid Lime top accent bar -->
          <tr>
            <td bgcolor="{_LIME}" height="8" style="background-color:{_LIME};height:8px;font-size:0;line-height:0;border-bottom:2px solid {_INK};">&nbsp;</td>
          </tr>
          <!-- Poster Blue brand header with Kockers logo -->
          <tr>
            <td bgcolor="{_BLUE}" style="background-color:{_BLUE};padding:18px 24px;border-bottom:2px solid {_INK};">
              <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0">
                <tr>
                  <td align="left" valign="middle" width="52" style="width:52px;padding-right:12px;">
                    <a href="{safe_base_url}" target="_blank" rel="noopener noreferrer" style="text-decoration:none;">
                      <img src="{logo_src}" width="42" height="42" alt="Kockers Ratings" style="display:block;width:42px;height:42px;border:0;outline:none;text-decoration:none;" />
                    </a>
                  </td>
                  <td align="left" valign="middle">
                    <div style="font-family:{font_sans};font-size:15px;font-weight:800;letter-spacing:0.06em;color:#FFFFFF;line-height:1.2;">
                      KOCKERS RATINGS
                    </div>
                    <div style="font-family:{font_mono};font-size:10px;font-weight:700;letter-spacing:0.08em;color:{_BLUE_SOFT};margin-top:3px;">
                      BETA 0.2.0
                    </div>
                  </td>
                  <td align="right" valign="middle" style="padding-left:10px;">
                    <span style="display:inline-block;background-color:{badge_bg};color:{badge_ink};border:2px solid {_INK};border-radius:999px;padding:5px 12px;font-family:{font_mono};font-size:11px;font-weight:700;letter-spacing:0.06em;text-transform:uppercase;white-space:nowrap;">
                      {safe_eyebrow}
                    </span>
                  </td>
                </tr>
              </table>
            </td>
          </tr>
          <!-- Main content body -->
          <tr>
            <td bgcolor="{_SURFACE}" style="background-color:{_SURFACE};padding:26px 24px 20px 24px;">
              <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0">
                <tr>
                  <td style="padding:0 0 14px 0;font-family:{font_sans};font-size:24px;line-height:1.25;font-weight:800;color:{_INK};">
                    {safe_title}
                  </td>
                </tr>
                {body_blocks}
                {highlight_block}
                {cta_block}
              </table>
            </td>
          </tr>
          <!-- Soft blue footer -->
          <tr>
            <td bgcolor="{_SURFACE_SOFT}" style="background-color:{_SURFACE_SOFT};padding:16px 24px;border-top:2px solid {_INK};">
              <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0">
                <tr>
                  <td style="font-family:{font_sans};font-size:12px;line-height:1.5;color:{_MUTED};">
                    {safe_footer}<br />
                    <a href="{safe_base_url}" target="_blank" rel="noopener noreferrer" style="color:{_BLUE};font-weight:700;text-decoration:none;">{safe_base_url}</a>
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
    *,
    timeout: float = 10.0,
) -> bool:
    """Send an email via Resend API or SMTP; logs warning and returns False if unconfigured or failed."""
    resend_key = (settings.RESEND_API_KEY or "").strip()
    if resend_key:
        public_logo_url = f"{_public_base_url()}/logo-email.png"
        resend_html = html_body.replace(f"cid:{_LOGO_CID}", public_logo_url)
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
                    "html": resend_html,
                    "text": text_body,
                },
                timeout=timeout,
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
            use_inline_logo = f"cid:{_LOGO_CID}" in html_body and _LOGO_ASSET_PATH.is_file()
            if use_inline_logo:
                msg = MIMEMultipart("related")
                alt = MIMEMultipart("alternative")
                alt.attach(MIMEText(text_body, "plain", "utf-8"))
                alt.attach(MIMEText(html_body, "html", "utf-8"))
                msg.attach(alt)
                logo_img = MIMEImage(_LOGO_ASSET_PATH.read_bytes(), _subtype="png")
                logo_img.add_header("Content-ID", f"<{_LOGO_CID}>")
                logo_img.add_header("Content-Disposition", "inline", filename="logo-email.png")
                msg.attach(logo_img)
            else:
                msg = MIMEMultipart("alternative")
                msg.attach(MIMEText(text_body, "plain", "utf-8"))
                msg.attach(MIMEText(html_body, "html", "utf-8"))

            msg["Subject"] = subject
            msg["From"] = settings.MAIL_FROM or smtp_user
            msg["To"] = to_email

            if settings.SMTP_USE_SSL:
                with smtplib.SMTP_SSL(smtp_host, settings.SMTP_PORT, timeout=timeout) as server:
                    server.login(smtp_user, smtp_password)
                    server.send_message(msg)
            else:
                with smtplib.SMTP(smtp_host, settings.SMTP_PORT, timeout=timeout) as server:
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
    """Send account approval email in Kockers Ratings style."""
    safe_user = html.escape(username, quote=True)
    login_url = f"{_public_base_url()}/login"
    subject = "Заявка в Kockers Ratings одобрена"

    html_body = _render_email_html(
        eyebrow="Доступ открыт",
        title="Заявка одобрена",
        badge_bg=_LIME,
        badge_ink=_INK,
        paragraphs_html=[
            f"Привет, <strong>@{safe_user}</strong>.",
            "Администратор проверил твою заявку — аккаунт в Kockers Ratings активирован.",
            "Теперь можно войти на сайт, добавлять новые объекты, собирать коллекции и выставлять оценки по 7 критериям.",
        ],
        cta_label="Войти в аккаунт",
        cta_url=login_url,
        cta_bg=_LIME,
        cta_ink=_INK,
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
        badge_bg=_PINK,
        badge_ink="#FFFFFF",
        paragraphs_html=[
            f"Привет, <strong>@{safe_user}</strong>.",
            "Администратор рассмотрел твою заявку на регистрацию и отклонил её.",
        ],
        highlight_title="Причина отказа",
        highlight_body_html=safe_reason,
        highlight_bg=_PINK_SOFT,
        highlight_title_color=_PINK_INK,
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
        badge_bg=_SURFACE_SOFT,
        badge_ink=_INK,
        paragraphs_html=[
            f"Привет, <strong>@{safe_user}</strong>.",
            "Мы получили запрос на смену пароля для твоего аккаунта в Kockers Ratings.",
            "Задай новый пароль по ссылке ниже — она действует 30 минут.",
        ],
        cta_label="Сменить пароль",
        cta_url=reset_url,
        cta_bg=_LIME,
        cta_ink=_INK,
        highlight_title="Если кнопка не открывается",
        highlight_body_html=(
            f"Скопируй ссылку в браузер:<br />"
            f'<a href="{safe_url}" style="color:{_BLUE};font-weight:700;word-break:break-all;">{safe_url}</a>'
        ),
        highlight_bg=_SURFACE_SOFT,
        highlight_title_color=_BLUE,
        footer_note="Если ты не запрашивал смену пароля, проигнорируй это письмо — текущий пароль продолжит работать.",
    )
    text_body = (
        f"Привет, @{username}.\n\n"
        "Мы получили запрос на смену пароля в Kockers Ratings.\n"
        f"Перейди по ссылке (действует 30 минут): {reset_url}\n\n"
        "Если ты не запрашивал сброс пароля, проигнорируй это письмо.\n"
    )
    return send_email(email, subject, html_body, text_body)


def send_error_alert_email(
    to_email: str,
    *,
    incident_id: str,
    source: str,
    title: str,
    occurred_at_utc: str,
    method_and_path: str,
    user_label: str,
    user_agent: str,
    query_summary: str,
    details_text: str,
    suppressed_count: int = 0,
    timeout: float | None = None,
) -> bool:
    short_title = " ".join(title.split())[:120] or "Неизвестная ошибка"
    is_backend = source.startswith("Backend")
    eyebrow = "Сбой бэкенда" if is_backend else "Сбой фронтенда"
    source_label = "Бэкенд (500)" if is_backend else "Фронтенд"
    subject = f"{eyebrow} #{incident_id}: {short_title}"
    heading = f"Инцидент #{incident_id}: {short_title}"

    meta_lines = [
        f"<strong>Время (UTC):</strong> {html.escape(occurred_at_utc, quote=True)}",
        f"<strong>Маршрут:</strong> {html.escape(method_and_path, quote=True)}",
        f"<strong>Пользователь:</strong> {html.escape(user_label, quote=True)}",
    ]
    if query_summary:
        meta_lines.append(f"<strong>Параметры запроса:</strong> {html.escape(query_summary, quote=True)}")
    if user_agent:
        meta_lines.append(f"<strong>User-Agent:</strong> {html.escape(user_agent, quote=True)}")
    if suppressed_count > 0:
        meta_lines.append(f"<strong>Повторов с прошлого письма:</strong> {suppressed_count}")

    safe_details = html.escape(details_text or "Подробностей нет", quote=True)
    highlight_html = (
        '<pre style="margin:0;white-space:pre-wrap;word-break:break-word;'
        f'font-family:\'Courier New\',Courier,monospace;font-size:12px;">{safe_details}</pre>'
    )

    html_body = _render_email_html(
        eyebrow=eyebrow,
        title=heading,
        badge_bg=_PINK,
        badge_ink="#FFFFFF",
        paragraphs_html=["<br />".join(meta_lines)],
        highlight_title="Стек ошибки",
        highlight_body_html=highlight_html,
        highlight_bg=_PINK_SOFT,
        highlight_title_color=_PINK_INK,
        cta_label="Открыть сайт",
        cta_url=_public_base_url(),
        cta_bg=_LIME,
        cta_ink=_INK,
        footer_note="Это автоматическое письмо для администраторов Kockers Ratings.",
    )

    text_lines = [
        heading,
        f"Источник: {source_label}",
        f"Время (UTC): {occurred_at_utc}",
        f"Маршрут: {method_and_path}",
        f"Пользователь: {user_label}",
    ]
    if query_summary:
        text_lines.append(f"Параметры запроса: {query_summary}")
    if user_agent:
        text_lines.append(f"User-Agent: {user_agent}")
    if suppressed_count > 0:
        text_lines.append(f"Повторов с прошлого письма: {suppressed_count}")
    text_lines.extend(["", "Стек ошибки:", details_text or "Подробностей нет"])

    effective_timeout = (
        float(timeout) if timeout is not None else float(settings.ERROR_ALERT_TIMEOUT_SECONDS)
    )
    return send_email(
        to_email,
        subject,
        html_body,
        "\n".join(text_lines),
        timeout=effective_timeout,
    )
