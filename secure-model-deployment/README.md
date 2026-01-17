# Secure Model Deployment with Confidential Computing

## Project Overview
This project implements a secure machine learning inference service designed for Azure Confidential Computing (ACC). It demonstrates how to protect sensitive intellectual property (ML model weights) from unauthorized access—including from cloud infrastructure administrators, root users, and malicious actors.

## Security Architecture

### 1. Trusted Execution Environment (TEE)
The service is designed to run inside an **Azure Confidential VM (AMD SEV-SNP)**.
- **Data-in-Use Protection:** System memory is encrypted by the CPU.
- **Attestation:** The application only starts after the hardware verifies its integrity.

### 2. Confidentiality Constraints
- **Encrypted Storage:** The model is stored as `model.enc` (AES-256-CBC).
- **Transient Decryption:** Plaintext weights exist ONLY in volatile enclave memory during the loading phase and rely on temporary files that are immediately unlinked.
- **No Persistence:** Plaintext model is never written to disk.

### 3. Trust Boundary
- **Trusted:** The CPU Package (AMD SEV), the Guest OS Kernel (verified via Secure Boot), and the Application Process.
- **Untrusted:** The Cloud Hypervisor, Host Admin, Disk Storage, Network Network.

## Project Structure

- `app.py`: FastAPI inference service. Handles secure decryption and loading.
- `model.enc`: The encrypted TensorFlow model (simulating a high-value medical imaging model).
- `Dockerfile`: Secure container definition (minimal, no SSH, no root shell exposure).
- `client.py`: Reference client implementation.
- `deployment.md`: Detailed deployment guide for Azure Confidential VMs.
- `security-validation.md`: Threat model and security analysis.
- `requirements.txt`: Python dependencies.

## How It Works

1.  **Boot:** The Confidential VM boots and authenticates itself via Remote Attestation.
2.  **Key Injection:** Upon successful attestation, the `MODEL_KEY` is securely injected into the environment.
3.  **Start:** The Docker container starts.
4.  **Decryption:** `app.py` reads `MODEL_KEY`, invokes `openssl` to decrypt `model.enc` to a transient location, loads the model, and immediately wipes the temporary file.
5.  **Inference:** The API accepts images at `/infer` and returns predictions without ever exposing the model.

## Running Locally (Step-by-Step Guide)

**Prerequisites:**
- Docker Desktop installed and running.
- Python 3.10+ installed.

### 1. Build the Secure Container
Navigate to the project directory and build the Docker image.
```bash
cd secure-model-deployment
docker build -t secure-model .
```
*Note: Ensure `model.enc` is present in the directory.*

### 2. Run the Service
Start the secure container. We must provide the `MODEL_KEY` environment variable.

**Trust Logic:**
- **Locally:** We use `MODEL_KEY=mysecretkey`.
- **Production:** This is securely injected by Azure Attestation.

```bash
docker run -d -p 8080:8080 -e MODEL_KEY=mysecretkey --name secure-inference secure-model
```

### 3. Test Inference
Run the client script to verify the service.
```bash
# Ensure dependencies are installed (pip install requests)
# If using venv: .\venv\Scripts\Activate
python client.py
```
**Expected Output:**
```
Secure Model Inference Client
-----------------------------
Sending request to http://localhost:8080/infer...
Success!
Prediction: 0.4005...
```

### 4. Cleanup
```bash
docker rm -f secure-inference
```

## Deliverables Checklist
- [x] Secure Inference API (`app.py`)
- [x] Hardened Dockerfile
- [x] Encrypted Model Artifact (`model.enc`)
- [x] Client Verification Script (`client.py`)
- [x] Deployment Documentation (`deployment.md`)
- [x] Security Analysis (`security-validation.md`)
