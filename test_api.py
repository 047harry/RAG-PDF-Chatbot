from dotenv import load_dotenv
load_dotenv(override=True)
from src.rag_chain import RAGChain
rag = RAGChain()
rag.load_existing_index()
res = rag.ask("what is data engineering?")
print(res["answer"])
