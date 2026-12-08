---
post: rag-beyond-knowledge-graphs
added: 2026-12-08
---
<post>
Before you build a RAG knowledge graph, fix your retrieval

I've been reading up on RAG architecture, and most of the buzz is about knowledge graphs. The promise is that the system follows defined links and pulls exactly the right enterprise facts. But the retrieval underneath, like hybrid search, reranking and query reformulation, gets little attention. For most questions, that's where the bigger and cheaper gains are, so fix your retrieval before you build a graph.

My own RAG work went step by step, starting with knowledge base content in the prompt as few-shot examples next to the user's question. Then I filtered the knowledge base with keyword search. Next came naive RAG (chunks in a vector database, fetched by similarity), and after that different hybrid search and filter approaches. Each step was a retrieval fix that gave me better answers, and none of them needed a graph.

Hybrid search means keyword search next to vector search. On data the models weren't trained on, it beats either one alone by roughly 10 to 20% in retrieval scores. A cross-encoder reranker over the top hits improves retrieval again, at a cost of a few hundred milliseconds per query.

Then there's query reformulation. People rarely phrase a question the way the documents are written: a user asks why the VPN won't connect, while the answer sits in a page called "remote access troubleshooting". Query reformulation rewrites the user's question before retrieval, with a small trained model or a plain LLM prompt.

On simple fact lookup, naive RAG with a reranker matches or beats graph-based RAG, with around 40 times fewer prompt tokens per query. Graphs win when a question needs several linked facts, or asks about the whole corpus, such as the themes across all incidents.

Add hybrid search, and rerank the top 20 to 50 hits with a cross-encoder. Put query reformulation in front of the index. Then check whether the right passage is in the top five hits for a few dozen real user questions, before and after each change. Only reach for a graph when the questions that still fail need several linked facts.
</post>

<teaser>
Knowledge graphs get the RAG buzz, but every gain in my own RAG work came from retrieval. On simple fact lookup, naive RAG with a reranker matches or beats a graph, with around 40 times fewer prompt tokens. So add hybrid search, rerank the top hits and reformulate the query first. Keep the graph for questions that need several linked facts.

Full post: https://oliverblms.github.io/posts/rag-beyond-knowledge-graphs/
</teaser>
