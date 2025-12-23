import time
from src.retriever.bm25_retriever import BM25
from src.retriever.milvus_retriever import MilvusRetriever
from src.client.llm_local_client import request_chat
from src.reranker.bge_m3_reranker import BGEM3ReRanker
from src.constant import bge_reranker_tuned_model_path
from src.utils import merge_docs, post_processing

# ------------------------------
# 全局变量（延迟初始化）
# ------------------------------
bm25_retriever = None
milvus_retriever = None
bge_m3_reranker = None


def init_components():
    """延迟初始化，避免 import 阶段执行，避免多进程锁冲突"""
    global bm25_retriever, milvus_retriever, bge_m3_reranker

    if bm25_retriever is None:
        bm25_retriever = BM25(docs=None, retrieve=True)

    if milvus_retriever is None:
        milvus_retriever = MilvusRetriever(docs=None, retrieve=True)

    if bge_m3_reranker is None:
        bge_m3_reranker = BGEM3ReRanker(model_path=bge_reranker_tuned_model_path)


def rag_pipeline(query):
    """主 RAG 流程"""
    init_components()

    # 1. 检索
    t1 = time.time()
    bm25_docs = bm25_retriever.retrieve_topk(query, topk=10)
    t2 = time.time()
    milvus_docs = milvus_retriever.retrieve_topk(query, topk=10)
    t3 = time.time()

    merged_docs = merge_docs(bm25_docs, milvus_docs)

    # 2. 精排
    ranked_docs = bge_m3_reranker.rank(query, merged_docs, topk=5)

    # 3. 构造 LLM 输入 context
    context = "\n".join([
        f"【{idx+1}】{doc.page_content}"
        for idx, doc in enumerate(ranked_docs)
    ])

    # 4. 调用 LLM（流式）
    res_handler = request_chat(query, context, stream=True)
    response = ""
    for r in res_handler:
        delta = r.choices[0].delta.content
        if delta:
            response += delta

    # 5. 后处理
    answer_struct = post_processing(response, ranked_docs)
    cite_set = set([i-1 for i in answer_struct["cites"]])

    # 6. 添加 ranked_docs（用于前端折叠展示）
    answer_struct["ranked_docs"] = [
        {
            "page": doc.metadata.get("page"),
            "content": doc.page_content
        }
        for i, doc in enumerate(ranked_docs) if i in cite_set
    ]

    return answer_struct


# ------------------------------
# 本地调试模式
# ------------------------------
if __name__ == "__main__":
    init_components()
    query = input("我是您的服务器安全卫士助手，很高兴为您服务！\n")
    while True:
        query = input("请输入问题\n")

        bm25_docs = bm25_retriever.retrieve_topk(query, topk=10)
        milvus_docs = milvus_retriever.retrieve_topk(query, topk=10)
        merged_docs = merge_docs(bm25_docs, milvus_docs)
        ranked_docs = bge_m3_reranker.rank(query, merged_docs, topk=5)

        print("BM25召回:", bm25_docs)
        print("Milvus召回:", milvus_docs)
        print("精排:", ranked_docs)

        context = "\n".join([
            f"【{idx+1}】{doc.page_content}"
            for idx, doc in enumerate(ranked_docs)
        ])

        res_handler = request_chat(query, context, stream=True)
        response = ""
        for r in res_handler:
            delta = r.choices[0].delta.content
            if delta:
                response += delta
                print(delta, end="")

        print(f"\n答案—>{post_processing(response, ranked_docs)}\n")
