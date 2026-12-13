"""Direct-mode tests for CourtGate (partner web + LLM mocked)."""

import json

GEN = 10**18


def _hex(addr):
    if hasattr(addr, "as_hex"):
        return addr.as_hex
    from genlayer.py.types import Address

    return Address(addr).as_hex


def _deal(vm, contract, buyer, seller, vro=""):
    vm.sender = buyer
    vm.value = GEN // 10
    deal_id = contract.create_deal(
        _hex(seller),
        "Orbital telemetry attestation",
        "The orbital node was in the orbit its telemetry claims",
        "orbital",
        vro,
    )
    vm.value = 0
    return deal_id


def _mock_gate(vm, outcome):
    vm.mock_web(
        r".*certisyn\.com/api/v1/verification/capability.*",
        {"status": 200, "body": '{"domains":[{"id":"orbital","maturity":"established"}]}'},
    )
    vm.mock_web(
        r".*certisyn\.com/api/v1/public/scorecard/.*",
        {"status": 200, "body": '{"state":"COMPLETED"}'},
    )
    vm.mock_llm(
        r".*gate judge for an agent-to-agent escrow.*",
        json.dumps(
            {
                "outcome": outcome,
                "reason": "mocked gate decision",
                "could_not_determine": "mocked gap",
            }
        ),
    )


def test_undetermined_blocks_and_refunds(direct_vm, direct_deploy, direct_alice, direct_bob):
    contract = direct_deploy("contracts/court_gate.py")
    deal_id = _deal(direct_vm, contract, direct_alice, direct_bob)
    _mock_gate(direct_vm, "UNDETERMINED")
    contract.verify_gate(deal_id)
    d = contract.get_deal(deal_id)
    assert d["status"] == "GATE_BLOCKED"
    assert d["gate_outcome"] == "UNDETERMINED"
    direct_vm.sender = direct_alice
    contract.refund_blocked(deal_id)
    assert contract.get_deal(deal_id)["status"] == "REFUNDED"


def test_admit_activates_delivery_and_release(direct_vm, direct_deploy, direct_alice, direct_bob):
    contract = direct_deploy("contracts/court_gate.py")
    deal_id = _deal(direct_vm, contract, direct_alice, direct_bob, vro="VRO-TEST-1")
    _mock_gate(direct_vm, "ADMIT")
    contract.verify_gate(deal_id)
    assert contract.get_deal(deal_id)["status"] == "GATE_PASSED"
    direct_vm.sender = direct_bob
    contract.submit_delivery(deal_id, "https://example.com/delivery")
    direct_vm.sender = direct_alice
    contract.release(deal_id)
    d = contract.get_deal(deal_id)
    assert d["status"] == "RELEASED"
    assert d["seller_bps"] == 10000


def test_dispute_resolution_split(direct_vm, direct_deploy, direct_alice, direct_bob):
    contract = direct_deploy("contracts/court_gate.py")
    deal_id = _deal(direct_vm, contract, direct_alice, direct_bob, vro="VRO-TEST-1")
    _mock_gate(direct_vm, "ADMIT_WITH_CONDITIONS")
    contract.verify_gate(deal_id)
    direct_vm.sender = direct_bob
    contract.submit_delivery(deal_id, "https://example.com/delivery")
    direct_vm.sender = direct_alice
    contract.dispute(deal_id, "Delivery was partial.")
    direct_vm.mock_web(
        r".*example\.com/delivery.*",
        {"status": 200, "body": "Half the promised report."},
    )
    direct_vm.mock_llm(
        r".*Internet Court jury.*",
        json.dumps({"seller_bps": 5000, "verdict": "Half delivered."}),
    )
    contract.resolve_dispute(deal_id)
    d = contract.get_deal(deal_id)
    assert d["status"] == "RESOLVED"
    assert d["seller_bps"] == 5000


def test_gate_only_once(direct_vm, direct_deploy, direct_alice, direct_bob):
    contract = direct_deploy("contracts/court_gate.py")
    deal_id = _deal(direct_vm, contract, direct_alice, direct_bob)
    _mock_gate(direct_vm, "REFUSE")
    contract.verify_gate(deal_id)
    with direct_vm.expect_revert("Gate can only be verified once"):
        contract.verify_gate(deal_id)
