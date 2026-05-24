# 🔐 Certificate Verification System

An AI and Blockchain-based Certificate Verification System designed to detect forged or tampered certificates and verify document authenticity securely using Blockchain technology.

---

## 🚀 Features

✅ Certificate Upload and Verification  
✅ SHA-256 Hash Generation  
✅ Blockchain-based Certificate Authentication  
✅ AI-based Tampering Detection  
✅ Error Level Analysis (ELA)  
✅ Metadata Inspection  
✅ Smart Contract Verification  
✅ Responsive User Interface  
✅ Real-time Verification Result  

---

## 🛠️ Technologies Used

### 💻 Frontend
- HTML5
- CSS3
- JavaScript

### ⚙️ Backend
- Python
- Flask / FastAPI

### 🔗 Blockchain
- Solidity Smart Contract
- Ganache
- Web3.py

### 🧠 AI & Image Processing
- OpenCV
- Pillow (PIL)
- Hashlib

---

## 📂 Project Structure

```bash
certificate-verification-system/
│
├── backend/
│   ├── main.py
│   ├── tamper_detector.py
│   └── requirements.txt
│
├── blockchain/
│   ├── CertificateStore.sol
│   ├── contract_manager.py
│   └── contract_address.txt
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
│
└── README.md
```

---

## ⚡ How the System Works

### 1️⃣ Upload Certificate
The user uploads a certificate image or PDF document through the web interface.

### 2️⃣ Hash Generation
The system generates a unique SHA-256 hash for the uploaded certificate.

### 3️⃣ AI Tampering Detection
The system checks whether the certificate has been edited using:
- Error Level Analysis (ELA)
- Metadata Inspection
- Pixel Difference Analysis

### 4️⃣ Blockchain Verification
If the certificate is not tampered, the generated hash is compared with hashes stored in Blockchain.

### 5️⃣ Final Result
The system displays:
- ✅ Original & Verified
- ⚠️ Original but Not Verified
- ❌ Tampered / Forged

---

## 🔍 Tampering Detection Techniques

### 🖼️ Error Level Analysis (ELA)
Detects edited regions in an image by analyzing compression differences.

### 🏷️ Metadata Inspection
Checks hidden EXIF metadata to identify editing software such as Photoshop or Canva.

### 🔐 SHA-256 Hashing
Creates a unique digital fingerprint for every certificate.

---

## ▶️ How to Run the Project

### 1️⃣ Start Ganache
Run Ganache on:
```bash
http://127.0.0.1:8545
```

### 2️⃣ Activate Virtual Environment
```bash
.\venv\Scripts\activate
```

### 3️⃣ Install Dependencies
```bash
pip install -r backend/requirements.txt
```

### 4️⃣ Run Backend Server
```bash
python backend/main.py
```

### 5️⃣ Open Frontend
Open:
```bash
frontend/index.html
```

in your browser.

---

## 📌 Applications

- 🎓 University Certificate Verification
- 🏢 Employee Document Verification
- 📄 Digital Document Authentication
- 🔐 Fraud Prevention Systems

---

## 🌟 Future Enhancements

- Cloud Deployment
- QR Code Integration
- Multi-user Authentication
- Mobile Application Support
- Advanced Deep Learning-based Forgery Detection

---

## 👩‍💻 Developed By

### Subasri
Computer Science Engineering Student

---

## 📜 License

This project is developed for educational and academic purposes.
