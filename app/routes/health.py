from flask import Blueprint, current_app, jsonify
from app.services import vault_service

health_bp = Blueprint("health", __name__)


@health_bp.get("/health")
def health():
    vault_ok, detail = vault_service.check_vault_health(current_app.config["VAULT_PATH"])
    if not vault_ok:
        return jsonify({"status": "error", "detail": detail}), 503
    return jsonify({"status": "ok", "vault": str(current_app.config["VAULT_PATH"])}), 200
