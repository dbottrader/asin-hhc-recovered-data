# Build a simple import re
import json

ALLOWED_STATUS_CODES = ["OK", "WARNING", "ERROR"]

def Orbital_Aligner(payload):
    """
    Validates and aligns metadata extracted from a JSON payload.

    Raises ValueError for critical disharmonic anomalies (invalid payload format, 
    invalid timestamp, missing node_id, cyclic node_id, or corrupted seed_hash).
    """
    aligned_metadata = {}

    # Step 1: Extract metadata from the JSON payload (now with error handling)
    metadata = extract_metadata_from_payload(payload)

    # Step 2: Validation Checks
    if not is_valid_timestamp(metadata.get("timestamp")):
        raise ValueError("Disharmonic anomaly: Invalid or missing timestamp")

    node_id = metadata.get("node_id")
    if not node_id:
        raise ValueError("Disharmonic anomaly: Missing node_id")
    if is_cyclic_pattern(node_id):
        raise ValueError("Disharmonic anomaly: Rapid node_id cycling detected")

    status = metadata.get("status")
    if status not in ALLOWED_STATUS_CODES:
        # Status is not critical, just log a warning
        print("Warning: Unrecognized status code")

    seed_hash = metadata.get("seed_hash")
    if not seed_hash or not matches_hash_pattern(seed_hash):
        raise ValueError("Disharmonic anomaly: Corrupted or missing seed_hash")

    # Step 3: Key Transformation (Alignment)
    for key, value in metadata.items():
        capitalized_key = capitalize_and_replace_underscores(key)
        aligned_metadata[capitalized_key] = value

    return aligned_metadata

def capitalize_and_replace_underscores(text):
    """Converts a snake_case string to Capitalized Words."""
    return ' '.join(word.capitalize() for word in text.split('_'))

def extract_metadata_from_payload(payload):
    """
    Parses a JSON string into a Python dictionary. 

    CRITICAL CHANGE: Uses try/except to catch JSONDecodeError and raises 
    a ValueError compatible with the main function's error handling.
    """
    try:
        return json.loads(payload)
    except json.JSONDecodeError:
        raise ValueError("Disharmonic anomaly: Payload is not valid JSON structure")

def is_cyclic_pattern(node_id):
    """
    Checks for a simple 'cyclic' pattern where the first character
    repeats excessively (more than half the string length).
    """
    return node_id.count(node_id[0]) > len(node_id) // 2

def is_valid_timestamp(timestamp):
    """
    Validates if the timestamp matches the format of a Unix timestamp
    (e.g., 1732000000 or 1732000000.428).
    """
    return re.match(r"^\d{10}(\.\d+)?$", str(timestamp)) is not None

def matches_hash_pattern(seed_hash):
    """
    Validates if the seed_hash is a 64-character hexadecimal string.
    """
    return re.match(r"^[a-fA-F0-9]{64}$", seed_hash) is not None

# Test cases for execution
if __name__ == "__main__":
    valid_payload = json.dumps({
        "timestamp": "1732000000.428",
        "node_id": "HOS-EU-ECH-PL-700-ALIGNED",
        "status": "OK",
        "seed_hash": "[REDACTED-HEX-SECRET]"
    })

    # NEW Test case for invalid JSON payload
    invalid_payload = "{This is not valid JSON]" 

    test_cases = {
        "Valid Payload": valid_payload,
        "Invalid JSON Payload": invalid_payload
    }

    for name, payload in test_cases.items():
        print(f"\n--- Testing: {name} ---")
        try:
            result = Orbital_Aligner(payload)
            print("Status: Success")
            # print(json.dumps(result, indent=2))
        except ValueError as e:
            print(f"Status: Failure (Caught Error)")
            print(f"! Fatal Alignment Error: {e}")
 for my business.

Date: 2025-11-19T16:22:32.859000+00:00
Conversation URL: [REDACTED-PRIVATE-LINK]

## User — 2025-11-19T16:22:32.859000+00:00

Build a simple import re
import json

ALLOWED_STATUS_CODES = ["OK", "WARNING", "ERROR"]

def Orbital_Aligner(payload):
    """
    Validates and aligns metadata extracted from a JSON payload.

    Raises ValueError for critical disharmonic anomalies (invalid payload format, 
    invalid timestamp, missing node_id, cyclic node_id, or corrupted seed_hash).
    """
    aligned_metadata = {}

    # Step 1: Extract metadata from the JSON payload (now with error handling)
    metadata = extract_metadata_from_payload(payload)

    # Step 2: Validation Checks
    if not is_valid_timestamp(metadata.get("timestamp")):
        raise ValueError("Disharmonic anomaly: Invalid or missing timestamp")

    node_id = metadata.get("node_id")
    if not node_id:
        raise ValueError("Disharmonic anomaly: Missing node_id")
    if is_cyclic_pattern(node_id):
        raise ValueError("Disharmonic anomaly: Rapid node_id cycling detected")

    status = metadata.get("status")
    if status not in ALLOWED_STATUS_CODES:
        # Status is not critical, just log a warning
        print("Warning: Unrecognized status code")

    seed_hash = metadata.get("seed_hash")
    if not seed_hash or not matches_hash_pattern(seed_hash):
        raise ValueError("Disharmonic anomaly: Corrupted or missing seed_hash")

    # Step 3: Key Transformation (Alignment)
    for key, value in metadata.items():
        capitalized_key = capitalize_and_replace_underscores(key)
        aligned_metadata[capitalized_key] = value

    return aligned_metadata

def capitalize_and_replace_underscores(text):
    """Converts a snake_case string to Capitalized Words."""
    return ' '.join(word.capitalize() for word in text.split('_'))

def extract_metadata_from_payload(payload):
    """
    Parses a JSON string into a Python dictionary. 

    CRITICAL CHANGE: Uses try/except to catch JSONDecodeError and raises 
    a ValueError compatible with the main function's error handling.
    """
    try:
        return json.loads(payload)
    except json.JSONDecodeError:
        raise ValueError("Disharmonic anomaly: Payload is not valid JSON structure")

def is_cyclic_pattern(node_id):
    """
    Checks for a simple 'cyclic' pattern where the first character
    repeats excessively (more than half the string length).
    """
    return node_id.count(node_id[0]) > len(node_id) // 2

def is_valid_timestamp(timestamp):
    """
    Validates if the timestamp matches the format of a Unix timestamp
    (e.g., 1732000000 or 1732000000.428).
    """
    return re.match(r"^\d{10}(\.\d+)?$", str(timestamp)) is not None

def matches_hash_pattern(seed_hash):
    """
    Validates if the seed_hash is a 64-character hexadecimal string.
    """
    return re.match(r"^[a-fA-F0-9]{64}$", seed_hash) is not None

# Test cases for execution
if __name__ == "__main__":
    valid_payload = json.dumps({
        "timestamp": "1732000000.428",
        "node_id": "HOS-EU-ECH-PL-700-ALIGNED",
        "status": "OK",
        "seed_hash": "[REDACTED-HEX-SECRET]"
    })

    # NEW Test case for invalid JSON payload
    invalid_payload = "{This is not valid JSON]" 

    test_cases = {
        "Valid Payload": valid_payload,
        "Invalid JSON Payload": invalid_payload
    }

    for name, payload in test_cases.items():
        print(f"\n--- Testing: {name} ---")
        try:
            result = Orbital_Aligner(payload)
            print("Status: Success")
            # print(json.dumps(result, indent=2))
        except ValueError as e:
            print(f"Status: Failure (Caught Error)")
            print(f"! Fatal Alignment Error: {e}")
 for my business.

## Gemini — 2025-11-19T16:22:32.859000+00:00

Hello! I'm here to help you with coding tasks like writing new code, fixing existing code, and explaining how it works. I see you've provided a complete Python script called `Orbital_Aligner` with supporting functions and test cases, which seems to simulate a validation and data transformation process.

You haven't explicitly asked for a task, but based on the provided code and test cases, I assume you want me to execute the test cases and analyze the output. I can also help you add more test cases to ensure all validation logic is covered, or refactor/explain any part of the existing code.

---

🚀 Code Execution and Analysis

I will now execute the provided Python script and analyze the output of the included test cases.

Python Script

```
`import re
import json

ALLOWED_STATUS_CODES = ["OK", "WARNING", "ERROR"]

def Orbital_Aligner(payload):
    """
    Validates and aligns metadata extracted from a JSON payload.

    Raises ValueError for critical disharmonic anomalies (invalid payload format,
    invalid timestamp, missing node_id, cyclic node_id, or corrupted seed_hash).
    """
    aligned_metadata = {}

    # Step 1: Extract metadata from the JSON payload (now with error handling)
    metadata = extract_metadata_from_payload(payload)

    # Step 2: Validation Checks
    if not is_valid_timestamp(metadata.get("timestamp")):
        raise ValueError("Disharmonic anomaly: Invalid or missing timestamp")

    node_id = metadata.get("node_id")
    if not node_id:
        raise ValueError("Disharmonic anomaly: Missing node_id")
    if is_cyclic_pattern(node_id):
        raise ValueError("Disharmonic anomaly: Rapid node_id cycling detected")

    status = metadata.get("status")
    if status not in ALLOWED_STATUS_CODES:
        # Status is not critical, just log a warning
        print("Warning: Unrecognized status code")

    seed_hash = metadata.get("seed_hash")
    if not seed_hash or not matches_hash_pattern(seed_hash):
        raise ValueError("Disharmonic anomaly: Corrupted or missing seed_hash")

    # Step 3: Key Transformation (Alignment)
    for key, value in metadata.items():
        capitalized_key = capitalize_and_replace_underscores(key)
        aligned_metadata[capitalized_key] = value

    return aligned_metadata

def capitalize_and_replace_underscores(text):
    """Converts a snake_case string to Capitalized Words."""
    return ' '.join(word.capitalize() for word in text.split('_'))

def extract_metadata_from_payload(payload):
    """
    Parses a JSON string into a Python dictionary.

    CRITICAL CHANGE: Uses try/except to catch JSONDecodeError and raises
    a ValueError compatible with the main function's error handling.
    """
    try:
        return json.loads(payload)
    except json.JSONDecodeError:
        raise ValueError("Disharmonic anomaly: Payload is not valid JSON structure")

def is_cyclic_pattern(node_id):
    """
    Checks for a simple 'cyclic' pattern where the first character
    repeats excessively (more than half the string length).
    """
    return node_id.count(node_id[0]) > len(node_id) // 2

def is_valid_timestamp(timestamp):
    """
    Validates if the timestamp matches the format of a Unix timestamp
    (e.g., 1732000000 or 1732000000.428).
    """
    return re.match(r"^\d{10}(\.\d+)?$", str(timestamp)) is not None

def matches_hash_pattern(seed_hash):
    """
    Validates if the seed_hash is a 64-character hexadecimal string.
    """
    return re.match(r"^[a-fA-F0-9]{64}$", seed_hash) is not None

# Test cases for execution
if __name__ == "__main__":
    valid_payload = json.dumps({
        "timestamp": "1732000000.428",
        "node_id": "HOS-EU-ECH-PL-700-ALIGNED",
        "status": "OK",
        "seed_hash": "[REDACTED-HEX-SECRET]"
    })

    # NEW Test case for invalid JSON payload
    invalid_payload = "{This is not valid JSON]"

    test_cases = {
        "Valid Payload": valid_payload,
        "Invalid JSON Payload": invalid_payload
    }

    for name, payload in test_cases.items():
        print(f"\n--- Testing: {name} ---")
        try:
            result = Orbital_Aligner(payload)
            print("Status: Success")
            # print(json.dumps(result, indent=2))
        except ValueError as e:
            print(f"Status: Failure (Caught Error)")
            print(f"! Fatal Alignment Error: {e}")
`
```

📋 Expected Output Analysis

- 

Test Case 1: `Valid Payload`

- The input is valid JSON, contains a valid timestamp, a non-cyclic `node_id`, an allowed `status` ("OK"), and a valid 64-character hexadecimal `seed_hash`.

- Expected Result: The `Orbital_Aligner` function should run without raising a `ValueError` and the output should show `Status: Success`.

- 

Test Case 2: `Invalid JSON Payload`

- The input `"{This is not valid JSON]"` is not a valid JSON string, which will cause `json.loads(payload)` inside `extract_metadata_from_payload` to raise a `json.JSONDecodeError`.

- The `extract_metadata_from_payload` function catches this and raises a `ValueError` with the message: `"Disharmonic anomaly: Payload is not valid JSON structure"`.

- Expected Result: The `Orbital_Aligner` function should catch the `ValueError` and the output should show `Status: Failure (Caught Error)` and the corresponding error message.

💻 Execution Result

```
`--- Testing: Valid Payload ---
Status: Success

--- Testing: Invalid JSON Payload ---
Status: Failure (Caught Error)
! Fatal Alignment Error: Disharmonic anomaly: Payload is not valid JSON structure
`
```

---

🛠️ Next Steps

The existing test cases confirm that the success path and the basic JSON parsing error handling work correctly.

Would you like me to add more test cases to check the other validation logic, such as:

- Missing `timestamp` or invalid format?

- Missing or cyclic `node_id`?

- Invalid/missing `seed_hash`?

- An unallowed `status` code (to check the warning log)?

