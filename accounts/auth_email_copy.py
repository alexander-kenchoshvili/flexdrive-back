from dataclasses import dataclass

from django.conf import settings
from django.utils.html import format_html


@dataclass(frozen=True)
class AuthEmailCopy:
    subject: str
    text_intro: str
    html_intro: str
    action: str
    security_note: str


COPY = {
    "activate": {
        "ka": AuthEmailCopy(
            "გაააქტიურე FlexDrive ანგარიში",
            "FlexDrive-ზე რეგისტრაციის დასასრულებლად დაადასტურე შენი ელფოსტა.",
            "FlexDrive-ზე რეგისტრაციის დასასრულებლად დაადასტურე შენი ელფოსტა.",
            "ანგარიშის გააქტიურება",
            "თუ FlexDrive ანგარიში შენ არ შეგიქმნია, ეს წერილი უგულებელყავი.",
        ),
        "en": AuthEmailCopy(
            "Activate your FlexDrive account",
            "Confirm your email address to finish creating your FlexDrive account.",
            "Confirm your email address to finish creating your FlexDrive account.",
            "Activate account",
            "If you did not create a FlexDrive account, you can ignore this email.",
        ),
        "ru": AuthEmailCopy(
            "Активируйте аккаунт FlexDrive",
            "Подтвердите электронную почту, чтобы завершить регистрацию в FlexDrive.",
            "Подтвердите электронную почту, чтобы завершить регистрацию в FlexDrive.",
            "Активировать аккаунт",
            "Если вы не создавали аккаунт FlexDrive, проигнорируйте это письмо.",
        ),
    },
    "reset-password": {
        "ka": AuthEmailCopy(
            "აღადგინე FlexDrive ანგარიშის პაროლი",
            "FlexDrive ანგარიშის პაროლის შესაცვლელად გახსენი ქვემოთ მოცემული ბმული.",
            "FlexDrive ანგარიშის პაროლის შესაცვლელად დააჭირე ღილაკს.",
            "პაროლის შეცვლა",
            "თუ პაროლის აღდგენა შენ არ მოგითხოვია, ეს წერილი უგულებელყავი.",
        ),
        "en": AuthEmailCopy(
            "Reset your FlexDrive password",
            "Open the link below to reset your FlexDrive account password.",
            "Use the button below to reset your FlexDrive account password.",
            "Reset password",
            "If you did not request a password reset, you can ignore this email.",
        ),
        "ru": AuthEmailCopy(
            "Восстановите пароль FlexDrive",
            "Перейдите по ссылке ниже, чтобы изменить пароль аккаунта FlexDrive.",
            "Нажмите кнопку ниже, чтобы изменить пароль аккаунта FlexDrive.",
            "Изменить пароль",
            "Если вы не запрашивали восстановление пароля, проигнорируйте это письмо.",
        ),
    },
    "confirm-email": {
        "ka": AuthEmailCopy(
            "დაადასტურე ახალი ელფოსტა | FlexDrive",
            "FlexDrive ანგარიშზე ახალი ელფოსტის დასადასტურებლად გახსენი ქვემოთ მოცემული ბმული.",
            "FlexDrive ანგარიშზე ახალი ელფოსტის დასადასტურებლად დააჭირე ღილაკს.",
            "ელფოსტის დადასტურება",
            "თუ ელფოსტის შეცვლა შენ არ მოგითხოვია, ეს წერილი უგულებელყავი.",
        ),
        "en": AuthEmailCopy(
            "Confirm your new email address | FlexDrive",
            "Open the link below to confirm the new email address for your FlexDrive account.",
            "Use the button below to confirm the new email address for your FlexDrive account.",
            "Confirm email address",
            "If you did not request an email address change, you can ignore this email.",
        ),
        "ru": AuthEmailCopy(
            "Подтвердите новый адрес электронной почты | FlexDrive",
            "Перейдите по ссылке ниже, чтобы подтвердить новый адрес электронной почты аккаунта FlexDrive.",
            "Нажмите кнопку ниже, чтобы подтвердить новый адрес электронной почты аккаунта FlexDrive.",
            "Подтвердить электронную почту",
            "Если вы не запрашивали смену адреса электронной почты, проигнорируйте это письмо.",
        ),
    },
}

LINK_COPY = {
    "ka": ("ბმული:", "თუ ღილაკი არ მუშაობს, გახსენი ქვემოთ მოცემული ბმული:"),
    "en": ("Link:", "If the button does not work, open the link below:"),
    "ru": ("Ссылка:", "Если кнопка не работает, откройте ссылку ниже:"),
}


def auth_email_payload(action, token, requested_locale):
    locale = requested_locale if requested_locale in ("en", "ru") else "ka"
    copy = COPY[action][locale]
    link_label, link_help = LINK_COPY[locale]
    prefix = f"/{locale}" if locale != "ka" and settings.DEBUG else ""
    url = f"{settings.FRONTEND_BASE_URL}{prefix}/{action}/{token}/"
    return {
        "subject": copy.subject,
        "text_content": f"{copy.text_intro}\n\n{link_label} {url}\n\n{copy.security_note}",
        "html_content": format_html(
            '<p>{}</p><p><a href="{}">{}</a></p><p>{}</p><p>{}</p><p>{}</p>',
            copy.html_intro, url, copy.action, link_help, url, copy.security_note,
        ),
    }
