// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract CertificateStore {
    address public owner;
    
    // Mapping from document hash to registration timestamp
    mapping(bytes32 => uint256) public certificates;

    event CertificateRegistered(bytes32 indexed docHash, uint256 timestamp);

    constructor() {
        owner = msg.sender;
    }

    modifier onlyOwner() {
        require(msg.sender == owner, "Only owner can register certificates");
        _;
    }

    function registerCertificate(bytes32 _docHash) public onlyOwner {
        require(certificates[_docHash] == 0, "Certificate already registered");
        certificates[_docHash] = block.timestamp;
        emit CertificateRegistered(_docHash, block.timestamp);
    }

    function verifyCertificate(bytes32 _docHash) public view returns (bool) {
        return certificates[_docHash] != 0;
    }
}
