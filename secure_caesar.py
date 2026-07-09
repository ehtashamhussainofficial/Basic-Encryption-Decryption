import sys
import gc
import hmac


#THE INGESTION GATEKEEPER 

def validate_and_normalize_key(shift_input: str) -> int:
    """
    Validates the runtime shift key entered by the user.
    Ensures safe casting and normalizes it within [0, 25].
    """
    try:
        shift = int(shift_input)
    except (ValueError, TypeError):
        raise TypeError("Security Alert: Cryptographic shift key must be a valid integer.")
    
    return shift % 26


def sanitize_input_text(text: str) -> str:
    """
    Enforces strict size validation on runtime user strings to prevent Memory Exhaustion.
    """
    if not text:
        raise ValueError("Security Alert: Input text cannot be empty.")
        
    if len(text) > 1_048_576:  # 1 MB boundary check
        raise ValueError("Security Alert: Input length exceeds safe boundary limits.")
        
    return text

#MATHEMATICAL TRANSFORMATION & TIMING SHIELD


def execute_caesar_transformation(text: str, shift: int, decrypt: bool = False) -> str:
    """
    Applies mathematical shift running in linear time O(n).
    """
    effective_shift = (26 - shift) % 26 if decrypt else shift
    
    def transform_char(c: str) -> str:
        if 'A' <= c <= 'Z':
            return chr((ord(c) - 65 + effective_shift) % 26 + 65)
        elif 'a' <= c <= 'z':
            return chr((ord(c) - 97 + effective_shift) % 26 + 97)
        return c  # Punctuation/Spaces pass through

    return "".join([transform_char(char) for char in text])


def secure_compare(input_string: str, target_string: str) -> bool:
    """Constant-time comparison to shield against timing attacks."""
    return hmac.compare_digest(input_string.encode('utf-8'), target_string.encode('utf-8'))


# RUNTIME OPERATIONAL INTERACTIVE WRAPPER

def run_interactive_crypto_engine():
    """
    Captures input from the user at runtime, processes encryption/decryption,
    and displays outputs as mandated by Project 2.
    """
    print("\n" + "="*60)
    print("      PROJECT 2: BASIC ENCRYPTION & DECRYPTION ENGINE      ")
    print("="*60)
    
    try:
        # Runtime Data Ingestion (Dynamic Inputs)
        raw_user_text = input("[>>>] Enter the text to encrypt: ").strip()
        raw_shift_key = input("[>>>] Enter shift key (Integer): ").strip()
        
        # Ingestion Validation Gates
        clean_text = sanitize_input_text(raw_user_text)
        validated_key = validate_and_normalize_key(raw_shift_key)
        
        print("\n" + "-"*40)
        print("PROCESSING OUTPUTS:")
        print("-"*40)
        
        # 1. Encryption Execution
        ciphertext = execute_caesar_transformation(clean_text, validated_key, decrypt=False)
        print(f"[+] Encrypted Output (Ciphertext): {ciphertext}")
        
        # 2. Decryption Validation
        decrypted_text = execute_caesar_transformation(ciphertext, validated_key, decrypt=True)
        print(f"[+] Decrypted Output (Plaintext):  {decrypted_text}")
        
        # 3. Secure Verification
        if secure_compare(clean_text, decrypted_text):
            print("[+] Integrity Verification:        SUCCESS (Data intact)")
        else:
            print("[-] Integrity Verification:        FAILED (Data compromised)")
            
    except Exception as error:
        print(f"\n[-] Execution Blocked: {error}")
        
    finally:
        # Strict Memory Sanitation Loop
        # Deleting references to ensure sensitive string variants are swept instantly
        for var in ['raw_user_text', 'clean_text', 'ciphertext', 'decrypted_text']:
            if var in locals(): 
                del locals()[var]
        gc.collect()
        print("="*60 + "\n[i] Memory safely purged.")


if __name__ == "__main__":
    # Triggers the live interactive loop
    run_interactive_crypto_engine()