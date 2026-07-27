from __future__ import annotations

from dataclasses import dataclass


SUPPORTED_LOCALES = ("en", "ar", "es", "fr", "de", "ru", "tr", "pt", "hi", "ur", "fa")


@dataclass(frozen=True)
class LocalePack:
    code: str
    name: str
    texts: dict[str, str]


CATALOG: dict[str, LocalePack] = {
    "en": LocalePack("en", "English", {"start": "Welcome to the marketplace.", "secure_chat": "Secure anonymous escrow chat is active.", "promo": "Fresh listings and live deals are now available.", "payment": "Choose Stars or USDT for checkout.", "language": "Language updated successfully."}),
    "ar": LocalePack("ar", "العربية", {"start": "أهلاً بك في السوق.", "secure_chat": "الدردشة الآمنة المشفرة مفعلة.", "promo": "تمت إضافة عروض جديدة وصفقات مباشرة.", "payment": "اختر النجوم أو USDT للدفع.", "language": "تم تحديث اللغة بنجاح."}),
    "es": LocalePack("es", "Español", {"start": "Bienvenido al mercado.", "secure_chat": "El chat seguro y anónimo ya está activo.", "promo": "Ya hay nuevos anuncios y ofertas en vivo.", "payment": "Elige Stars o USDT para pagar.", "language": "Idioma actualizado correctamente."}),
    "fr": LocalePack("fr", "Français", {"start": "Bienvenue sur la marketplace.", "secure_chat": "Le chat sécurisé anonyme est actif.", "promo": "De nouvelles annonces et offres sont disponibles.", "payment": "Choisissez Stars ou USDT pour payer.", "language": "Langue mise à jour avec succès."}),
    "de": LocalePack("de", "Deutsch", {"start": "Willkommen auf dem Marktplatz.", "secure_chat": "Der anonyme sichere Chat ist aktiv.", "promo": "Neue Angebote und Live-Deals sind verfügbar.", "payment": "Wähle Stars oder USDT zum Bezahlen.", "language": "Sprache erfolgreich aktualisiert."}),
    "ru": LocalePack("ru", "Русский", {"start": "Добро пожаловать на маркетплейс.", "secure_chat": "Безопасный анонимный чат активен.", "promo": "Появились новые лоты и живые предложения.", "payment": "Выберите Stars или USDT для оплаты.", "language": "Язык успешно обновлён."}),
    "tr": LocalePack("tr", "Türkçe", {"start": "Pazaryerine hoş geldiniz.", "secure_chat": "Güvenli anonim sohbet aktif.", "promo": "Yeni ilanlar ve canlı fırsatlar yayında.", "payment": "Ödeme için Stars veya USDT seçin.", "language": "Dil başarıyla güncellendi."}),
    "pt": LocalePack("pt", "Português", {"start": "Bem-vindo ao marketplace.", "secure_chat": "O chat seguro e anônimo está ativo.", "promo": "Novos anúncios e ofertas ao vivo estão disponíveis.", "payment": "Escolha Stars ou USDT para pagar.", "language": "Idioma atualizado com sucesso."}),
    "hi": LocalePack("hi", "हिन्दी", {"start": "मार्केटप्लेस में आपका स्वागत है।", "secure_chat": "सुरक्षित गुमनाम चैट सक्रिय है।", "promo": "नई लिस्टिंग और लाइव डील्स उपलब्ध हैं।", "payment": "भुगतान के लिए Stars या USDT चुनें।", "language": "भाषा सफलतापूर्वक अपडेट हुई।"}),
    "ur": LocalePack("ur", "اردو", {"start": "مارکیٹ پلیس میں خوش آمدید۔", "secure_chat": "محفوظ گمنام چیٹ فعال ہے۔", "promo": "نئی لسٹنگز اور لائیو ڈیلز دستیاب ہیں۔", "payment": "ادائیگی کے لیے Stars یا USDT منتخب کریں۔", "language": "زبان کامیابی سے اپ ڈیٹ ہوگئی۔"}),
    "fa": LocalePack("fa", "فارسی", {"start": "به مارکت‌پلیس خوش آمدید.", "secure_chat": "چت امن و ناشناس فعال است.", "promo": "آگهی‌های تازه و پیشنهادهای زنده در دسترس هستند.", "payment": "برای پرداخت Stars یا USDT را انتخاب کنید.", "language": "زبان با موفقیت به‌روزرسانی شد."}),
}


def resolve_locale(locale_code: str | None, fallback: str = "en") -> str:
    if not locale_code:
        return fallback
    normalized = locale_code.split("-")[0].lower()
    return normalized if normalized in CATALOG else fallback


def t(locale_code: str | None, key: str, fallback: str = "en") -> str:
    resolved = resolve_locale(locale_code, fallback)
    pack = CATALOG.get(resolved) or CATALOG[fallback]
    return pack.texts.get(key, CATALOG[fallback].texts.get(key, key))
