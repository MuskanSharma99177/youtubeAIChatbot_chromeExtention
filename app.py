from dotenv import load_dotenv


import threading
from flask import Flask, request, jsonify
from flask_cors import CORS
load_dotenv()

# LangChain and Core Components Imports
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableParallel, RunnablePassthrough, RunnableLambda
from langchain_core.output_parsers import StrOutputParser

# API Key Configuration
# os.environ["OPENAI_API_KEY"] = ""

app = Flask(__name__)
CORS(app)  # Chrome Extension se localhost requests allow karne ke liye

# Vector store memory cache setup
vector_store_cache = {}

def get_rag_chain(video_id):
    """Aapka LCEL LangChain RAG pipeline jo local engine par dynamically chalega"""
    if video_id in vector_store_cache:
        return vector_store_cache[video_id]
        
    try:
        # 1. Local execution ke liye secure script parsing
        ytt_api = YouTubeTranscriptApi()
        transcript_list = ytt_api.fetch(video_id)
        transcript = " ".join([snippet.text for snippet in transcript_list])
        
        # 2. Text Splitting
        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        chunks = splitter.create_documents([transcript])
        
        # 3. Vector Database Setup
        embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
        vector_store = FAISS.from_documents(chunks, embeddings)
        retriever = vector_store.as_retriever(search_type="similarity", search_kwargs={"k": 4})
        
        # 4. LLM & Prompt Engineering Core
        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)
        prompt = PromptTemplate(
            template="""
              You are a helpful assistant.
              Answer ONLY from the provided transcript context.
              If the context is insufficient, just say you don't know.

              {context}
              Question: {question}
            """,
            input_variables = ['context', 'question']
        )
        
        def format_docs(retrieved_docs):
            return "\n\n".join(doc.page_content for doc in retrieved_docs)
            
        parallel_chain = RunnableParallel({
            'context': retriever | RunnableLambda(format_docs),
            'question': RunnablePassthrough()
        })
        
        parser = StrOutputParser()
        main_chain = parallel_chain | prompt | llm | parser
        
        # Cache memory mein register karna
        vector_store_cache[video_id] = main_chain
        return main_chain
        
    except TranscriptsDisabled:
        return "disabled"
    except Exception as e:
        print(f"Error building RAG chain for {video_id}: {str(e)}")
        return None

# API Communication Route
@app.route('/api/chat', methods=['POST'])
def chat_with_video():
    data = request.json
    video_id = data.get('videoId')
    user_message = data.get('message')
    
    if not video_id or not user_message:
        return jsonify({"reply": "Parameters transfer missing."}), 400
        
    chain = get_rag_chain(video_id)
    
    if chain == "disabled":
        return jsonify({"reply": "Is video ke captions disabled hain, isliye main response nahi de paunga."})
    elif chain is None:
        return jsonify({"reply": "Video transcript load karte waqt local environment mein error aayi."}), 500
        
    try:
        answer = chain.invoke(user_message)
        return jsonify({"reply": answer})
    except Exception as e:
        return jsonify({"reply": f"Model processing error: {str(e)}"}), 500

if __name__ == '__main__':
    print("🚀 Local Flask Server is launching on http://127.0.0.1:5000")
    app.run(port=5000, debug=True)
