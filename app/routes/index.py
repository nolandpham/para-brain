from flask import Blueprint, jsonify, current_app
from app.services import vault_service

index_bp = Blueprint("index", __name__)


@index_bp.get("/")
def index():
    notes = vault_service.list_notes(current_app.config["VAULT_PATH"])
    return jsonify({
        "app": "para-brain",
        "vault": str(current_app.config["VAULT_PATH"]),
        "notes_count": len(notes),
        "endpoints": {
            "health": "/health",
            "notes": "/notes/",
        },
    })
