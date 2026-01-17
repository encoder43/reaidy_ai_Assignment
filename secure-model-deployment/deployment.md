# Secure Model Deployment on Azure Confidential Computing

## 1. Why Azure Confidential VMs?

Standard cloud VMs protect data at rest (disk encryption) and in transit (TLS). However, data in use (memory) is typically unencrypted, leaving it vulnerable to:
- Malicious administrators with hypervisor access.
- Kernel-level compromises on the host.
- Physical memory scraping.

**Azure Confidential VMs (DCsv3/DCdsv3-series)** use AMD SEV-SNP (Secure Encrypted Virtualization - Secure Nested Paging) to solve this.
- **Memory Encryption:** The entire memory of the VM is encrypted with a key managed by the processor's dedicated security processor.
- **Isolation:** The hypervisor cannot read the VM's memory.
- **Attestation:** The VM safeguards its integrity by generating a cryptographic quote proving it is a genuine, uncompromised AMD SEV-SNP instance.

## 2. Memory Encryption and Model Protection

In this architecture, the model weights exist in three states:
1.  **At Rest:** Encrypted as `model.enc` on disk.
2.  **During Decryption:** Decrypted transiently into a temporary file in memory-backed storage (tmpfs) or ephemeral disk.
3.  **In Use:** Loaded into TensorFlow's memory space.

Both states 2 and 3 occur strictly within the Confidential VM's RAM. Since the RAM is encrypted by hardware keys unknown to Azure/Microsoft, the plaintext weights are never exposed to the infrastructure provider.

## 3. Docker Containerization Strategy

We run the inference service inside a Docker container within the Confidential VM.
- **Minimal Attack Surface:** The container uses a stripped-down `python:3.10-slim` image with no SSH or unnecessary tools.
- **Process Isolation:** Provides an additional layer of separation from the guest OS.
- **Portability:** Ensures the environment is consistent and reproducible.

## 4. Deployment Steps

### Phase 1: Infrastructure Setup
1.  **Create Confidential VM:** Provision an Azure VM using the DCsv3-series with "Confidential Computing" enabled.
2.  **Enable Secure Boot:** Ensure vTPM and Secure Boot are active to protect the boot chain.

### Phase 2: Attestation & Key Release (The Critical Step)
*Note: In a full production setup, we use Azure Key Vault (AKV) with Managed HSM.*

1.  **VM Boot:** The VM boots and generates a hardware attestation quote.
2.  **Key Request:** The deployment script (or init process) sends this quote to the Key Management Service (AKV).
3.  **Policy Check:** The KMS verifies the quote:
    - Is it a genuine AMD SEV-SNP node?
    - Is the kernel/boot loader unmodified?
4.  **Key Release:** Only if verification passes, the `MODEL_KEY` is released to the VM process.

### Phase 3: Application Launch
1.  **Install Docker:** Standard Docker installation on the guest OS.
2.  **Pull Image:** `docker pull <registry>/secure-inference:latest`
3.  **Run Container:**
    ```bash
    docker run -d -p 8080:8080 -e MODEL_KEY=$RETRIEVED_KEY secure-inference
    ```
    *Note: The key is injected as an environment variable only after successful attestation.*

## 5. Why Environment Variables + Attestation?

Hardcoding keys is insecure. Storing keys on disk is insecure.
Passing `MODEL_KEY` as an environment variable is standard for containers, but on a *normal* VM, the host admin could inspect the process environment.
**On a Confidential VM:**
- The process memory (containing the environment variable) is encrypted.
- The Hypervisor cannot read the environment block of the guest process.

Thus, the environment variable is a secure transport mechanism *within* the trust boundary of the enclave.
