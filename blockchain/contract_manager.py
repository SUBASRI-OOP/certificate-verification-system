import os
from solcx import install_solc, compile_source
from web3 import Web3
import web3

# Ensure we have the correct compiler version
install_solc('0.8.0')

def compile_contract(source_code):
    compiled_sol = compile_source(
        source_code,
        output_values=['abi', 'bin'],
        solc_version='0.8.0'
    )
    # The dictionary key is something like '<stdin>:CertificateStore'
    contract_id, contract_interface = compiled_sol.popitem()
    return contract_interface

class ContractManager:
    def __init__(self, contract_source_path):
        # We use Web3 with an external HTTP provider (Ganache)
        self.provider = web3.Web3.HTTPProvider('http://127.0.0.1:8545')
        self.w3 = Web3(self.provider)
        
        if not self.w3.is_connected():
            raise ConnectionError("Make sure Ganache is running on http://127.0.0.1:8545")
        
        # Set default account (owner)
        self.w3.eth.default_account = self.w3.eth.accounts[0]
        
        # Read and compile contract
        with open(contract_source_path, 'r') as f:
            source = f.read()
            
        self.interface = compile_contract(source)
        
        # Load or deploy contract
        self.address_file = os.path.join(os.path.dirname(contract_source_path), 'contract_address.txt')
        self.contract = self._load_or_deploy_contract()

    def _load_or_deploy_contract(self):
        if os.path.exists(self.address_file):
            with open(self.address_file, 'r') as f:
                saved_address = f.read().strip()
            if self.w3.eth.get_code(saved_address) != b'':
                contract = self.w3.eth.contract(address=saved_address, abi=self.interface['abi'])
                try:
                    owner = contract.functions.owner().call()
                    if owner == self.w3.eth.accounts[0]:
                        print(f"Loaded existing contract at {saved_address} (Owner verified)")
                        return contract
                    else:
                        print(f"Existing contract at {saved_address} is owned by {owner}. We are {self.w3.eth.accounts[0]}.")
                        print("Redeploying contract to gain ownership...")
                except Exception as e:
                    print(f"Error verifying contract owner: {e}. Redeploying...")
            else:
                print("Saved contract not found on blockchain. Deploying new one...")
                
        CertificateStore = self.w3.eth.contract(
            abi=self.interface['abi'], 
            bytecode=self.interface['bin']
        )
        tx_hash = CertificateStore.constructor().transact()
        tx_receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        
        new_address = tx_receipt.contractAddress
        with open(self.address_file, 'w') as f:
            f.write(new_address)
            
        print(f"Deployed new contract at {new_address}")
        return self.w3.eth.contract(
            address=new_address,
            abi=self.interface['abi']
        )
        
    def register_hash(self, doc_hash_hex):
        """Registers a 32-byte hash (passed as hex string without 0x)"""
        # Convert hex string to exactly 32 bytes
        if doc_hash_hex.startswith('0x'):
            doc_hash_hex = doc_hash_hex[2:]
        if len(doc_hash_hex) != 64:
            raise ValueError(f"Hash must be exactly 64 hex characters (32 bytes), got {len(doc_hash_hex)}")
            
        bytes32_hash = bytes.fromhex(doc_hash_hex)
            
        try:
            print(f"Blockchain: Registering certificate hash 0x{doc_hash_hex}...")
            tx_hash = self.contract.functions.registerCertificate(bytes32_hash).transact()
            self.w3.eth.wait_for_transaction_receipt(tx_hash)
            print(f"Blockchain: Successfully registered! TX Hash: {tx_hash.hex()}")
            return True
        except Exception as e:
            print(f"Blockchain: Error registering hash: {e}")
            return False

    def verify_hash(self, doc_hash_hex):
        """Verifies if a 32-byte hash exists"""
        if doc_hash_hex.startswith('0x'):
            doc_hash_hex = doc_hash_hex[2:]
        if len(doc_hash_hex) != 64:
            raise ValueError(f"Hash must be exactly 64 hex characters (32 bytes), got {len(doc_hash_hex)}")
            
        bytes32_hash = bytes.fromhex(doc_hash_hex)
        is_verified = self.contract.functions.verifyCertificate(bytes32_hash).call()
        
        if is_verified:
            print(f"Blockchain: [MATCH FOUND] Certificate hash 0x{doc_hash_hex} is authentic.")
        else:
            print(f"Blockchain: [NOT FOUND] Certificate hash 0x{doc_hash_hex} is not in registry.")
            
        return is_verified

# Singleton logic
_manager_instance = None

def get_contract_manager():
    global _manager_instance
    if _manager_instance is None:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        contract_path = os.path.join(current_dir, 'CertificateStore.sol')
        _manager_instance = ContractManager(contract_path)
    return _manager_instance
