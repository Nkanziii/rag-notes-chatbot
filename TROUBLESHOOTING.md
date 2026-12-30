# Troubleshooting log: RAG notes Chatbot goes down (29 DEC 2026)

## What happened
My live chatbot (https://rag-notes-chatbot.onrender.com) stopped answering questions. The page loaded fine, but pressing Ask showed a raw "500 Internal Server Error" page instead of an answer.

## How I investigated
1. The page itself loaded, so I knew Render was running my app and the problem was inside the `/ask` route.
2. I opened the Application Logs in Render and found the real error:
   `402 Payment Required` from the Hugging Face embedding endpoint.
3. My first guess was that my Hugging Face token had expired, because I might have set a 3-month limit on it. The log disproved that. An expired token returns 401. A 402 means the token is valid, but the free monthly allowance for hosted models is used up.
4. I realised that when creating a project I have to consider the cost effectiveness and the longevity of the project itself, in my previous attempt it was a temporary quick project, I want to improve it.

## Root cause
My app depended on Hugging Face's hosted Inference API for two steps:
- embedding the user's question (all-MiniLM-L6-v2)
- generating the answer (Qwen 2.5 7B Instruct)
  
Both calls spend a small amount of a free monthly credit allowance. Once that ran out, the first call failed and the whole request crashed. I also had no error handling, so visitors saw a raw server error page.

## Why not just pay?
Paying would work, but it would turn a free portfolio demo into a monthly cost, and a demo with open access could get more expensive over time. I wanted something that stays free and keeps running.

## The fix (plan)
1. **Embeddings: run the same model inside my app using FastEmbed**, a lightweight library that runs it without PyTorch. This keeps the same all-MiniLM-L6-v2 model (so my saved `embeddings.npy` stays valid), removes a paid API call, and should fit in Render's 512MB free-tier memory. I will check that vectors match my existing embeddings and monitor memory.
2. **Answer generation: move to Groq's free tier**, which needs no credit card. This has rate limits (about 100 requests a day), so it suits a demo but isn't unlimited.
3. **Error handling:** wrap the external calls in `try/except` and make the frontend check `response.ok`. If anything fails, users see a friendly message instead of a raw server error.

## What I learned
- Read the logs before guessing. My first theory (expired token) was wrong, and the logs told me the real cause in seconds.
- HTTP status codes carry meaning: 401 is a bad credential, 402 is a billing or quota problem.
- Free tiers have limits. A production system needs a plan for what happens when they run out, and the app should never show users a raw error.
- Depending on a hosted API adds a failure point. Running a small model locally is cheaper but costs memory, so there is a trade-off.

## Result (30 Dec 2026)
**Status: Fixed, with a few improvements still to do.**

- **Embeddings:** I replaced Hugging Face's hosted embedding API with FastEmbed, which runs the same all-MiniLM-L6-v2 model inside my own app. It costs no credits and doesn't need PyTorch.
- **Checking it was safe:** I embedded the first chunk of my notes with FastEmbed and compared it to the vector I had already saved, using cosine similarity. The score was 1.0, meaning the vectors are identical, so my saved `embeddings.npy` stays valid and retrieval is unchanged.
- **Answers:** I switched answer generation from Hugging Face (Qwen 2.5 7B) to Groq's free tier (`openai/gpt-oss-20b`). This meant changing the client, the call (`client.chat.completions.create`) and the model name, and storing a new `GROQ_API_KEY` in Render's environment variables.
- **Deploy:** The new version went live on Render's 512MB free tier without running out of memory, and I removed the unused `HF_TOKEN`.
- **Live test:** I asked the live site two different questions ("what is a tensor", "what is a vector") and both returned grounded answers.
- **Security:** I noticed an API key in one of my screenshots, so I deleted it and created a new one right away.

## Still to do
- Add `try/except` around the Groq call in `app.py`, so failures return a friendly message. The frontend already shows one if the server errors.
- Tell the model in the prompt to answer only from my notes. One answer drifted into general knowledge.
- Render formatting (bold, lists) properly instead of showing raw `**` symbols.

## Trade-off
Groq's free tier has a daily request limit (roughly 100 a day), so this suits a demo, not heavy traffic.
