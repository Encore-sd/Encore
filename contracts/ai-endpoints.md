# AI service endpoints

## POST /audio (backend → AI)

Form upload, field `file`: one complete audio file (wav, mp3, m4a, ogg, flac, webm, aiff).

```json
{
  "transcript_string": "text, or \"\" if no speech",
  "start_time": 0.0,
  "end_time": 6.4,
  "keep": true,
  "confidence": 0.82,
  "reason": "label",
  "embedding": [768 numbers]
}
```

No speech: `transcript_string` is `""`, everything else is `null`. Times are seconds within the file.
TypeSafeError(s) raised during Trigger Model classification: `keep` and `confidence` are `null`, `reason` contains the exception/type of error
Errors: 415 not an audio file, 422 no `file` field, 503 embedding model unavailable (keep the file and send it again later).

## POST /query (backend → AI)

```json
{ "question": "where is my locker", "userID": 7 }
```
```json
{ "answer": "text, or \"I don't have a memory of that.\"" }
```

Errors: 422 bad body, 500 search or answer model unavailable.

## POST /query/retriever/{userId} (AI → backend)

Header: `Authorization: Bearer <BACKEND_JWT>`, the service token the backend issues to the AI service (the backend rotates it).

```json
{ "k": int, "queryVector": float[768] }
```

Returns up to `k` memories for that user, closest first by cosine distance:

```json
{
  "success": bool,
  "userId": int,
  "k": int,
  "count": int,
  "memories": [
    {
      "memoryid": int,
      "userid": int,
      "memorytranscription": string,
      "imagefilelocation": string,
      "gpslongitude": float,
      "gpslatitude": float,
      "timecaptured": timestamp,
      "distance": float
    }
  ]
}
```

No rows: `memories` is `[]` with status 200. The AI service keeps only `memorytranscription` for now.
Errors: 401 missing token, 403 invalid token or caller isn't role `ai`, 400 bad `k` or `queryVector`, 404 bad `userId`.
