
from datetime import datetime

EVENTS = [
    {
        "pk": 1,
        "timestamp": datetime(2026, 10, 4, 2, 14, 0),
        "source_ip": "203.0.113.45",
        "username": "admin",
        "event_type": "LOGIN_FAILED",
        "event_type_label": "Сәтсіз кіру әрекеті",
        "severity": "medium",
        "severity_label": "Орташа",
        "message": "Қате құпиясөз енгізілді"
    },
    {
        "pk": 2,
        "timestamp": datetime(2026, 10, 4, 2, 22, 0),
        "source_ip": "203.0.113.45",
        "username": "admin",
        "event_type": "LOGIN_SUCCESS",
        "event_type_label": "Сәтті кіру",
        "severity": "critical",
        "severity_label": "Критикалық",
        "message": "Көптеген сәтсіз әрекеттен кейін сәтті кіру"
    },
    {
        "pk": 3,
        "timestamp": datetime(2026, 10, 5, 10, 15, 0),
        "source_ip": "10.10.1.22",
        "username": "aigerim",
        "event_type": "LOGIN_SUCCESS",
        "event_type_label": "Сәтті кіру",
        "severity": "low",
        "severity_label": "Төмен",
        "message": "Жүйеге сәтті кіру"
    },
    {
        "pk": 4,
        "timestamp": datetime(2026, 10, 6, 3, 40, 0),
        "source_ip": "198.51.100.23",
        "username": "",
        "event_type": "PORT_SCAN",
        "event_type_label": "Порттарды сканерлеу",
        "severity": "high",
        "severity_label": "Жоғары",
        "message": "Көп портқа қысқа мерзімде сұраныс жіберілді"
    },
    {
        "pk": 5,
        "timestamp": datetime(2026, 10, 7, 9, 48, 0),
        "source_ip": "10.10.1.44",
        "username": "nurbek",
        "event_type": "FILE_ACCESS",
        "event_type_label": "Құпия файлға қолжетімділік",
        "severity": "low",
        "severity_label": "Төмен",
        "message": "Құпия каталогтағы файл ашылды"
    },
    {
        "pk": 6,
        "timestamp": datetime(2026, 10, 9, 22, 5, 0),
        "source_ip": "198.51.100.77",
        "username": "guest",
        "event_type": "LOGIN_FAILED",
        "event_type_label": "Сәтсіз кіру әрекеті",
        "severity": "medium",
        "severity_label": "Орташа",
        "message": "Қате құпиясөз енгізілді"
    },
    {
        "pk": 7,
        "timestamp": datetime(2026, 10, 10, 14, 2, 0),
        "source_ip": "192.0.2.77",
        "username": "",
        "event_type": "SQL_INJECTION",
        "event_type_label": "SQL-инъекция әрекеті",
        "severity": "critical",
        "severity_label": "Критикалық",
        "message": "Сұраныста ' OR 1=1 -- үлгісі табылды"
    },
    {
        "pk": 8,
        "timestamp": datetime(2026, 10, 12, 11, 30, 0),
        "source_ip": "10.10.1.37",
        "username": "sanzhar",
        "event_type": "MALWARE",
        "event_type_label": "Зиянды бағдарлама",
        "severity": "critical",
        "severity_label": "Критикалық",
        "message": "Антивирус зиянды файлды анықтады"
    },
]
