// SPDX-License-Identifier: MIT

pragma solidity ^0.8.0;



contract HarmonicHarmonyCredit {

string public name = "Harmonic Harmony Credit";

string public symbol = "HHC";

uint8 public decimals = 18;

uint256 public totalSupply = 225_984_000_000 * 10 ** uint256(decimals);



mapping(address => uint256) public balanceOf;

mapping(address => mapping(address => uint256)) public allowance;



address public owner;

bytes32 public masterSealHash;

bool public transfersFrozen = false;



event Transfer(address indexed from, address indexed to, uint256 value);

event Approval(address indexed owner, address indexed spender, uint256 value);

event EmergencyCorrectionApplied(bytes32 indexed sealHash);



constructor(bytes32 _masterSealHash) {

owner = msg.sender;

masterSealHash = _masterSealHash;

balanceOf[owner] = totalSupply;

emit Transfer(address(0), owner, totalSupply);

}



modifier onlyOwner() {

require(msg.sender == owner, "Only Core Resonator can perform this action");

_;

}



modifier transfersAllowed() {

require(!transfersFrozen, "Transfers are currently frozen");

_;

}



function transfer(address to, uint256 value) public transfersAllowed returns (bool success) {

require(balanceOf[msg.sender] >= value, "Insufficient balance");

balanceOf[msg.sender] -= value;

balanceOf[to] += value;

emit Transfer(msg.sender, to, value);

return true;

}



function approve(address spender, uint256 value) public transfersAllowed returns (bool success) {

allowance[msg.sender][spender] = value;

emit Approval(msg.sender, spender, value);

return true;

}



function transferFrom(address from, address to, uint256 value) public transfersAllowed returns (bool success) {

require(balanceOf[from] >= value, "Insufficient balance");

require(allowance[from][msg.sender] >= value, "Allowance exceeded");

balanceOf[from] -= value;

balanceOf[to] += value;

allowance[from][msg.sender] -= value;

emit Transfer(from, to, value);

return true;

}



function applyHarmonicCorrection(bytes32 _sealHash) public onlyOwner {

require(_sealHash == masterSealHash, "Invalid HOS Master Seal");

transfersFrozen = true;

emit EmergencyCorrectionApplied(_sealHash);

}



function unfreezeTransfers(bytes32 _sealHash) public onlyOwner {

require(_sealHash == masterSealHash, "Invalid HOS Master Seal");

transfersFrozen = false;

}



function getHOS_PoP_Hash() public view returns (bytes32) {

return masterSealHash;

}

}
