import requests
import io

def main():
    print("Secure Model Inference Client")
    print("-----------------------------")
    
    url = "http://localhost:8080/infer"
    
    # In a production environment with Azure Confidential Computing:
    # 1. TLS certificates would be provisioned via attestation.
    # 2. This client would verify the server's identity and enclave quote.
    # 3. Communication would be strictly HTTPS.
    # For this local demonstration, we use HTTP.
    
    # Create a dummy image (valid 1x1 GIF) to pass PIL validation
    # This avoids needing to install Pillow on the client just for a test
    dummy_image = b'GIF89a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff!\xf9\x04\x01\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x01D\x00;'
    
    files = {
        'file': ('test_image.gif', dummy_image, 'image/gif')
    }
    
    try:
        print(f"Sending request to {url}...")
        # verify=True is default, but for HTTP it's irrelevant. 
        # In prod, verify='/path/to/ca.pem' would be used.
        response = requests.post(url, files=files)
        
        if response.status_code == 200:
            result = response.json()
            print("Success!")
            print(f"Prediction: {result['prediction']}")
        else:
            print(f"Error: {response.status_code}")
            print(response.text)
            
    except requests.exceptions.ConnectionError:
        print("Failed to connect. Is the server running?")

if __name__ == "__main__":
    main()
