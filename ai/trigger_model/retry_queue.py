#   retry_queue.py: holds segments Jev could not score (keep is None) and sends them again once Jev is back
#   queued segments stay out of the KG until Jev scores them, then go through the normal keep/discard flow
#   worker() runs in a background thread started by api/server.py

import uuid
import threading
import time
from datetime import datetime
from trigger_model import jev_api

START_WAIT = 30 # seconds before the first retry, and again after a success
MAX_WAIT = 600 # wait doubles after each failed pass, up to 10 min

# shortcut: in memory, lost on restart; move to a file or the backend once segments have a stored id
queue = {} # segment_id -> segment, keyed so a segment can't be scored twice
queue_lock = threading.Lock() # /audio requests and the worker both touch the queue


# puts a segment Jev could not score into the queue
def add(transcript_string):
    segment_id = str(uuid.uuid4())
    segment = {
        "segment_id": segment_id,
        "transcript_string": transcript_string,
        "queued_at": datetime.now(),
        "status": "queued",
    }
    with queue_lock:
        queue[segment_id] = segment
    print(f"{segment['status']}: {segment_id} at {segment['queued_at']}")


# endless loop: wait, then send every queued segment to Jev again
def worker():
    wait = START_WAIT
    while True:
        time.sleep(wait)

        with queue_lock:
            segments = list(queue.values()) # copy, so /audio can still add while Jev is called

        for segment in segments:
            cheap_classification = jev_api.is_memorable_transcription(segment["transcript_string"])
            if cheap_classification["keep"] is None: # Jev still down, stop this pass and wait longer
                wait = min(wait * 2, MAX_WAIT)
                print(f"Jev still unreachable, next retry in {wait}s")
                break

            wait = START_WAIT # Jev is back
            segment["status"] = "scored"
            print(f"{segment['status']}: {segment['segment_id']} queued at {segment['queued_at']}, scored at {datetime.now()}, keep {cheap_classification['keep']}")
            if cheap_classification["keep"]: # if true continue pipeline to KG
                print("PLACEHOLDER: Update when rest of pipeline is developed.")

            # scored either way, so it leaves the queue (discarded ones are just dropped)
            with queue_lock:
                del queue[segment["segment_id"]]


if __name__ == "__main__":
    print("Hello World")
