import pytest
from pydantic import ValidationError

from apps.api.db.playbook_store import load_default_playbook
from apps.api.models.playbook import Playbook, PlaybookRule


def rule(**kw) -> PlaybookRule:
    return PlaybookRule(**{"rule_id": "x", "topic": "T", "standard_position": "S", **kw})


def test_rule_id_is_slugified():
    assert rule(rule_id=" Limitation of Liability! ").rule_id == "limitation-of-liability"
    with pytest.raises(ValidationError):
        rule(rule_id="!!!")


def test_duplicate_rule_ids_are_rejected():
    with pytest.raises(ValidationError, match="Duplicate rule_id"):
        Playbook(rules=[rule(rule_id="a"), rule(rule_id="A")])


def test_applies_to_matches_contract_type():
    r = rule(applies_to=["services", "NDA"])
    assert r.applies("Master Services Agreement")
    assert r.applies("Mutual nda")
    assert not r.applies("Commercial Lease")
    assert r.applies(None)  # unknown type: check everything
    assert rule().applies("Lease")  # no filter: all contracts


def test_default_playbook_is_valid_and_complete():
    playbook = load_default_playbook()
    assert len(playbook.rules) >= 10
    assert all(r.standard_position and r.topic for r in playbook.rules)
    assert {"limitation-of-liability", "governing-law", "data-protection"} <= {
        r.rule_id for r in playbook.rules
    }


def test_playbook_size_and_text_are_bounded():
    with pytest.raises(ValidationError):
        Playbook(rules=[rule(rule_id=f"r{i}") for i in range(51)])
    with pytest.raises(ValidationError):
        rule(standard_position="x" * 2001)
    with pytest.raises(ValidationError):
        rule(topic="")
