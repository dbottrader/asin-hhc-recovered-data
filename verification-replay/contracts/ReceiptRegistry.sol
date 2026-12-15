// SPDX-License-Identifier: MIT
pragma solidity ^0.8.26;

/// ASIN-HHC settlement-receipt registry on Celo.
/// Anchors ledger heads and records independent-replay verdicts.
/// Verdicts: 1=MATCH, 2=REFUSAL, 3=CANNOT_VERIFY. Anyone may anchor/record;
/// records are claims with timestamps, verification happens off-chain by replay.
contract ReceiptRegistry {
    struct Anchor { bytes32 head; uint64 seq; address by; uint64 at; }
    struct Verdict { bytes32 workId; bytes32 head; uint64 seq; uint8 verdict; address verifier; uint64 at; }

    Anchor[] public anchors;
    Verdict[] public verdicts;
    mapping(bytes32 => uint256) public verdictCountByWork;

    event Anchored(uint256 indexed idx, bytes32 head, uint64 seq, address by);
    event VerdictRecorded(uint256 indexed idx, bytes32 indexed workId, bytes32 head, uint64 seq, uint8 verdict, address verifier);

    function anchor(bytes32 head, uint64 seq) external returns (uint256) {
        anchors.push(Anchor(head, seq, msg.sender, uint64(block.timestamp)));
        emit Anchored(anchors.length - 1, head, seq, msg.sender);
        return anchors.length - 1;
    }

    function recordVerdict(bytes32 workId, bytes32 head, uint64 seq, uint8 verdict) external returns (uint256) {
        require(verdict >= 1 && verdict <= 3, "verdict 1..3");
        verdicts.push(Verdict(workId, head, seq, verdict, msg.sender, uint64(block.timestamp)));
        verdictCountByWork[workId]++;
        emit VerdictRecorded(verdicts.length - 1, workId, head, seq, verdict, msg.sender);
        return verdicts.length - 1;
    }

    function anchorCount() external view returns (uint256) { return anchors.length; }
    function verdictCount() external view returns (uint256) { return verdicts.length; }
    function latestAnchor() external view returns (Anchor memory) {
        require(anchors.length > 0, "none");
        return anchors[anchors.length - 1];
    }
}
