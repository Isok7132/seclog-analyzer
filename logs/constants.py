"""Оқиға түрлері мен қауіп деңгейлері."""

EVENT_TYPE_LABELS = {
    "LOGIN_FAILED": "Сәтсіз кіру әрекеті",
    "LOGIN_SUCCESS": "Сәтті кіру",
    "PORT_SCAN": "Порттарды сканерлеу",
    "SQL_INJECTION": "SQL-инъекция әрекеті",
    "MALWARE": "Зиянды бағдарлама",
    "FILE_ACCESS": "Құпия файлға қолжетімділік",
}

SEVERITY_LABELS = {
    "low": "Төмен",
    "medium": "Орташа",
    "high": "Жоғары",
    "critical": "Критикалық",
}

EVENT_TYPES = list(EVENT_TYPE_LABELS)
SEVERITIES = list(SEVERITY_LABELS)

EVENT_TYPE_CHOICES = list(EVENT_TYPE_LABELS.items())
SEVERITY_CHOICES = list(SEVERITY_LABELS.items())