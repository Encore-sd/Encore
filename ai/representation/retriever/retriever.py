import os 
import requests
from representation import text_embedder # imported module

# search URL for back end to make the request
SEARCH_URL = os.environ.get("SEARCH_URL" , "PLACEHOLDER") # TODO: update placeholder to backend link

def make_request(question, embedded, topK, userID):
    body = {"k": topK, "queryVector": embedded} # backend takes userID in the URL and does not read the question

    # read on every call, the backend's token rotates and tests set it after import
    token = os.environ.get("BACKEND_JWT")
    if not token:
        raise RuntimeError("BACKEND_JWT is not set, the backend search needs it (see .env.example)")

    # make the call
    response = requests.post(f"{SEARCH_URL}/{userID}", json=body, headers={"Authorization": f"Bearer {token}"}, timeout=120)
    response.raise_for_status()

    # the answer model reads only transcript_string
    return [{"transcript_string": row["memorytranscription"]} for row in response.json()["memories"]]

def retrieve_info(query, topK, userID):
    embedding = text_embedder.embed_query(query) # embed query using embedder
    
    # call backend for transcript rows
    response = make_request(query, embedding, topK, userID)
    return response

if __name__ == "__main__":
    print("Hello World")
