"""Small, transparent text classifier trained on fictional support examples.

A multinomial Naive Bayes model with Laplace smoothing. This is an educational
baseline, not a production-grade support classifier. No external API required.
"""
from collections import Counter
import math
import re
import unicodedata

TRAINING = {
    "Security": [
        "phishing email asking for password",
        "malware alert infected laptop",
        "suspicious attachment credential theft",
        "account compromised unknown login",
        "ransomware encrypted files",
        "correo phishing enlace contraseña",
        "virus detectado malware",
        "credenciales robadas ataque cuenta",
        "fraudulent email impersonation",
        "unauthorized access security breach",
        "enlace fraudulento solicita credenciales",
        "suspicious login alert stolen password"
    ],
    "Network": [
        "vpn connection timeout office network",
        "wifi disconnects every five minutes",
        "internet outage router offline",
        "dns resolution fails network",
        "ethernet cable no connection",
        "no funciona conexión wifi",
        "vpn caída acceso remoto",
        "problemas de red router internet",
        "slow wireless connection",
        "network gateway unreachable",
        "no conecta red inalámbrica",
        "internet sin conexión router"
    ],
    "Software": [
        "application crashes when opening file",
        "login error in accounting application",
        "software update installation failed",
        "spreadsheet app freezes",
        "browser extension error",
        "aplicación se cierra al iniciar",
        "error de inicio de sesión portal",
        "actualización de software falla",
        "program hangs after update",
        "cannot open document application",
        "programa bloqueado error pantalla",
        "application error saving document"
    ],
    "Hardware": [
        "printer paper jam toner replacement",
        "keyboard keys not working",
        "laptop screen broken display",
        "battery not charging power adapter",
        "hard drive clicking noise",
        "impresora atasco papel",
        "teclado no funciona tecla",
        "pantalla rota portátil",
        "monitor flickering cable",
        "mouse button broken",
        "batería no carga portátil",
        "disco duro ruido físico"
    ],
    "Other": [
        "request information about office hours",
        "how to reserve a meeting room",
        "new employee orientation schedule",
        "request general policy document",
        "ask for contact details of support",
        "consulta horario oficina",
        "solicitud información administrativa",
        "reservar sala de reuniones",
        "where can I find staff handbook",
        "request stationery supplies",
        "pregunta sobre procedimiento general",
        "solicitud material oficina"
    ]
}
HELD_OUT = [
    [
        "Security",
        "phishing message requests credentials"
    ],
    [
        "Security",
        "correo fraudulento solicita contraseña"
    ],
    [
        "Security",
        "malware infected workstation"
    ],
    [
        "Network",
        "vpn timeout when connecting remotely"
    ],
    [
        "Network",
        "router sin conexión internet"
    ],
    [
        "Network",
        "wifi connection keeps dropping"
    ],
    [
        "Software",
        "application freezes after installation"
    ],
    [
        "Software",
        "error al iniciar sesión en portal"
    ],
    [
        "Software",
        "spreadsheet crashes saving file"
    ],
    [
        "Hardware",
        "printer jammed paper again"
    ],
    [
        "Hardware",
        "batería portátil no carga"
    ],
    [
        "Hardware",
        "broken keyboard keys"
    ],
    [
        "Other",
        "request office schedule information"
    ],
    [
        "Other",
        "reservar una sala de reuniones"
    ],
    [
        "Other",
        "solicitud de material de oficina"
    ]
]

def tokenize(text):
    normalized = unicodedata.normalize("NFKD", text.casefold())
    normalized = "".join(c for c in normalized if not unicodedata.combining(c))
    return re.findall(r"[a-z0-9]{2,}", normalized)

class NaiveBayes:
    def __init__(self, examples):
        self.counts = {label: Counter(word for phrase in phrases for word in tokenize(phrase))
                       for label, phrases in examples.items()}
        self.documents = {label: len(phrases) for label, phrases in examples.items()}
        self.vocab = set().union(*(set(c) for c in self.counts.values()))
        self.total = sum(self.documents.values())

    def predict(self, text):
        words = [w for w in tokenize(text) if w in self.vocab]
        if not words:
            return "Other"
        scores = {}
        for label, counts in self.counts.items():
            score = math.log(self.documents[label] / self.total)
            denominator = sum(counts.values()) + len(self.vocab)
            for word in words:
                score += math.log((counts[word] + 1) / denominator)
            scores[label] = score
        return max(scores, key=scores.get)

MODEL = NaiveBayes(TRAINING)

def evaluate():
    labels = list(TRAINING)
    matrix = {actual: {predicted: 0 for predicted in labels} for actual in labels}
    for actual, text in HELD_OUT:
        matrix[actual][MODEL.predict(text)] += 1
    correct = sum(matrix[label][label] for label in labels)
    return {"training_examples": sum(map(len, TRAINING.values())), "test_examples":len(HELD_OUT),
            "correct": correct, "accuracy": correct / len(HELD_OUT), "confusion_matrix":matrix}

if __name__ == "__main__":
    import json
    print(json.dumps(evaluate(), indent=2))
