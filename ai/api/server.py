from fastapi import FastAPI, UploadFile, HTTPException
from threading import Lock, Thread
from pipeline.data_pipeline import data_transport # imported module
from pipeline.query_pipeline import query_transport  #imported module 
from trigger_model import retry_queue # imported module
from pydantic import BaseModel
import requests

app = FastAPI()
locker = Lock()
Thread(target=retry_queue.worker, daemon=True).start() # retries segments Jev failed on, in the background

# shape of the /audio response, shown on the /docs page and checked on every reply
# everything except transcript_string is None when the audio has no speech
class AudioResult(BaseModel):
    transcript_string: str
    start_time: float | None
    end_time: float | None
    keep: bool | None
    confidence: float | None
    reason: str | None
    embedding: list[float] | None

# class to store a users ID and question to be processed through the pipeline
class QueryRequest(BaseModel):
    question : str
    userID : int 

# class to return the string from the query pipeline
class QueryResult(BaseModel):
    answer : str

## from docs for init testing 
@app.get("/")
def root():
    return {"message": "Hello World"}


@app.post("/audio")
def process_audio(file: UploadFile) -> AudioResult:
    try:
        with locker: # a second request waits here until the first one is done
            response = data_transport(file.file.read())

            # error handling
            if response is None:
                return {
                    "transcript_string" : "",
                    "start_time" : None,
                    "end_time" : None,
                    "keep" : None,
                    "confidence" : None,
                    "reason" : None,
                    "embedding" : None
                }
            # end if

            #unpack response into 3 different vars
            transcript_data, cheap_classification_data, vector_data = response

            #return response
            return {
                    "transcript_string" : transcript_data["transcript_string"], # the transcription as a string 
                    "start_time" : transcript_data["start_time"], #transscription start time 
                    "end_time" : transcript_data["end_time"], # transcriptipn end time
                    "keep" : cheap_classification_data["keep"], # boolean variable for expensive classifier
                    "confidence" : cheap_classification_data["confidence"], # a score from 0-1 based on how confident Jev is 
                    "reason" : cheap_classification_data["reason"], # reason from Jev Classifier, 6 labels
                    "embedding" : vector_data # large dimensional vector 
            }
    # before ValueError: a bad JSON reply from the embedder is both, and it is not the caller's fault
    except requests.RequestException:
        # no embedding means no row, so the backend keeps the audio and sends it again later
        raise HTTPException(503, "The embedding model is unavailable, send the file again later")
    except ValueError:
        raise HTTPException(415, "A complete audio file is required (wav, mp3, m4a, ogg, flac, webm, aiff)")

@app.post("/query")
def process_query(userRequest: QueryRequest) -> QueryResult:
    model_response = query_transport(userRequest.question, userRequest.userID)

    return {
        "answer" : model_response
    }

