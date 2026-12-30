# ============================
# database.py — Version PRO
# ============================

import json
import os
from typing import Any, Dict


class Database:
    """
    Gestionnaire PRO de fichiers JSON.
    - Auto-création du fichier
    - Lecture sécurisée
    - Anti-crash si JSON corrompu
    - Méthodes get/set/delete propres
    """

    def __init__(self, path: str):
        self.path = path

        # Si le fichier n'existe pas → on le crée proprement
        if not os.path.exists(path):
            self.save({})

    # ============================
    # Charger le JSON (sécurisé)
    # ============================
    def load(self) -> Dict[str, Any]:
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            # JSON corrompu → on évite un crash
            return {}

    # ============================
    # Sauvegarder le JSON
    # ============================
    def save(self, data: Dict[str, Any]):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

    # ============================
    # Récupérer une valeur
    # ============================
    def get(self, key: str, default=None):
        data = self.load()
        return data.get(key, default)

    # ============================
    # Définir une valeur
    # ============================
    def set(self, key: str, value: Any):
        data = self.load()
        data[key] = value
        self.save(data)

    # ============================
    # Supprimer une valeur
    # ============================
    def delete(self, key: str):
        data = self.load()
        if key in data:
            del data[key]
            self.save(data)
