"""Every word the extension shows, in English, Arabic and French."""

TEXTS = {
    "ok": ("OK", "حسنًا", "OK"),
    "title": ("Domain expiry dates", "تواريخ انتهاء الدومينات", "Dates d'expiration des domaines"),
    # The four columns
    "expires": ("Expires", "ينتهي في", "Expire le"),
    "days": ("Days left", "الأيام الباقية", "Jours restants"),
    "registrar": ("Registrar", "المسجل", "Bureau d'enregistrement"),
    "notes": ("Notes", "ملاحظات", "Remarques"),
    # The notes
    "not_a_domain": ("This is not a domain.", "هذا ليس اسم دومين.", "Ce n'est pas un nom de domaine."),
    "unknown": ("The registry has no such domain.", "لا يوجد دومين بهذا الاسم في السجل.", "Le registre ne connaît pas ce domaine."),
    "unpublished": ("The registry keeps the date private.", "السجل لا ينشر تاريخ الانتهاء.", "Le registre ne publie pas la date."),
    "no_registry": ("The registry of this ending publishes nothing.", "سجل هذا الامتداد لا ينشر بياناته.", "Le registre de cette extension ne publie rien."),
    "unreachable": ("The registry did not answer. Try again later.", "السجل لم يرد. حاول لاحقًا.", "Le registre n'a pas répondu. Réessayez plus tard."),
    "busy": ("The registry asks to wait. Try again later.", "السجل يطلب الانتظار. حاول لاحقًا.", "Le registre demande d'attendre. Réessayez plus tard."),
    "held": ("Stopped: the site and mail of this domain do not work.", "موقوف: موقع هذا الدومين وبريده لا يعملان.",
             "Suspendu : le site et le courrier de ce domaine ne marchent pas."),
    "redemption": ("Ended. Its owner can still get it back, for a fee.", "انتهى، ويمكن لصاحبه استرجاعه مقابل رسوم.",
                   "Expiré. Son titulaire peut encore le récupérer, contre des frais."),
    "deleted_soon": ("Ended, and will be deleted within days.", "انتهى، وسيُحذف خلال أيام.", "Expiré, il sera supprimé dans quelques jours."),
    # While it works, and after
    "asking": ("Asking the registries", "نسأل السجلات", "Interrogation des registres"),
    "select": ("Select the cells that hold the domains first.", "حدد أولًا الخلايا التي فيها أسماء الدومينات.",
               "Sélectionnez d'abord les cellules qui contiennent les domaines."),
    "protected": ("This sheet is protected.", "هذه الورقة محمية من التعديل.", "Cette feuille est protégée."),
    "too_many": ("Select at most %d domains at once.", "حدد %d دومين على الأكثر في المرة.", "Sélectionnez au plus %d domaines à la fois."),
    "offline": ("The list of registries could not be read. Is this computer connected to the internet?",
                "لم نتمكن من قراءة قائمة السجلات. هل الجهاز متصل بالإنترنت؟",
                "La liste des registres n'a pas pu être lue. Cet ordinateur est-il connecté à internet ?"),
    "done": ("Dates found: %d.", "التواريخ التي وجدناها: %d.", "Dates trouvées : %d."),
    "without": ("Domains without a date: %d. The last column says why.", "دومينات بلا تاريخ: %d، والسبب في العمود الأخير.",
                "Domaines sans date : %d. La dernière colonne dit pourquoi."),
    "soon": ("Ending within 30 days: %d.", "تنتهي خلال 30 يومًا: %d.", "Expirent sous 30 jours : %d."),
    # The two styles of the column of days
    "style_30": ("Domain ends within 30 days", "دومين ينتهي خلال 30 يومًا", "Domaine qui expire sous 30 jours"),
    "style_60": ("Domain ends within 60 days", "دومين ينتهي خلال 60 يومًا", "Domaine qui expire sous 60 jours"),
}
LANGUAGES = ("en", "ar", "fr")


def say(language, key):
    return TEXTS[key][LANGUAGES.index(language) if language in LANGUAGES else 0]
