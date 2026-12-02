from fastapi import HTTPException

ROLE_ALIASES = {
    "administrator": "admin",
    "accessibility trainer": "trainer",
}


def _normalize_role(role: str) -> str:
    cleaned = (role or "").strip().lower()
    return ROLE_ALIASES.get(cleaned, cleaned)


def check_role(user, allowed_roles):
    user_role = _normalize_role(user.get("role", "") if isinstance(user, dict) else "")
    normalized_allowed = {_normalize_role(r) for r in allowed_roles}

    if user_role not in normalized_allowed:
        raise HTTPException(
            status_code=403,
            detail="Permission denied",
        )

    return True
