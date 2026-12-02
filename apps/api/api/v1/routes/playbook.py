from typing import Optional

from fastapi import APIRouter
from pydantic import BaseModel

from apps.api.db.playbook_store import (
    custom_playbook_problem,
    load_playbook,
    reset_playbook,
    save_playbook,
)
from apps.api.models.playbook import Playbook

router = APIRouter(prefix="/playbook", tags=["Playbook"])


class PlaybookResponse(BaseModel):
    playbook: Playbook
    is_custom: bool
    warning: Optional[str] = None


@router.get("", response_model=PlaybookResponse)
def get_playbook():
    """The playbook used for reviews: your saved one, or the built-in default."""
    playbook, is_custom = load_playbook()
    return PlaybookResponse(
        playbook=playbook, is_custom=is_custom, warning=custom_playbook_problem()
    )


@router.put("", response_model=PlaybookResponse)
def update_playbook(playbook: Playbook):
    """Save your own playbook. It applies to the next review."""
    save_playbook(playbook)
    return PlaybookResponse(playbook=playbook, is_custom=True)


@router.delete("", response_model=PlaybookResponse)
def restore_default_playbook():
    """Discard your saved playbook and go back to the built-in default."""
    reset_playbook()
    playbook, is_custom = load_playbook()
    return PlaybookResponse(playbook=playbook, is_custom=is_custom)
