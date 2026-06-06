import time
import replicate


MAX_RETRIES = 5
RETRY_DELAY = 12  # seconds — comfortably above the 10s reset window Replicate enforces


def run_with_retry(model: str, input: dict):
    """
    Call replicate.run() and retry on rate-limit (429) errors.
    Waits RETRY_DELAY seconds between attempts.
    """
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return replicate.run(model, input=input)
        except replicate.exceptions.ReplicateError as e:
            if e.status == 429 and attempt < MAX_RETRIES:
                print(f"  Rate limited — waiting {RETRY_DELAY}s before retry {attempt}/{MAX_RETRIES - 1}...")
                time.sleep(RETRY_DELAY)
            else:
                raise
