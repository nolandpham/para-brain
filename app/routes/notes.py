from flask import Blueprint, jsonify, request
from app.services import vault_service
from flask import current_app

notes_bp = Blueprint("notes", __name__)


@notes_bp.get("/")
def list_notes():
    notes = vault_service.list_notes(current_app.config["VAULT_PATH"])
    return jsonify(notes)


@notes_bp.post("/")
def create_note():
    data = request.get_json(force=True)
    note = vault_service.create_note(
        vault_path=current_app.config["VAULT_PATH"],
        category=data["category"],
        title=data["title"],
        content=data.get("content", ""),
        tags=data.get("tags", []),
    )
    return jsonify(note), 201
