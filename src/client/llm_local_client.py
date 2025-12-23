import os
import json
import re
from openai import OpenAI
from langchain_core.documents import Document
from src.constant import qwen3_8b_tune_model_name


LLM_CHAT_PROMPT = """
### 信息
{context}

### 任务
你是天翼云服务器安全卫士的用户手册问答系统，你具备{{信息}}中的知识。
请回答问题"{query}"，答案需要精准，语句通顺，并严格按照以下格式输出

{{答案}}【{{引用编号1}}, {{引用编号2}}, ...】
如果无法从中得到答案，请说 "无答案" ，不允许在答案中添加编造成分。
"""


llm_client = OpenAI(
    api_key="EMPTY",
    base_url="http://localhost:8000/v1"
)


def request_chat(query, context, stream=False):

    prompt = LLM_CHAT_PROMPT.format(context=context, query=query) 

    completion = llm_client.chat.completions.create(
        model=qwen3_8b_tune_model_name,
        messages=[
            {"role": "system", "content": "你是一个有用的人工智能助手."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=4096,
        frequency_penalty=2.0,
        temperature=0.001,
        top_p=0.95,
        stream=stream,
        extra_body={
            "top_k": 1,
            "chat_template_kwargs": {"enable_thinking": False}
        }
    )
    if not stream:
        result = completion.choices[0].message.content
    else:
        result = completion

    return result



if __name__ == "__main__":

    context = """
    【1】### 白名单管理
    【2】- **进入白名单管理页面**：单击页面右上角的“白名单管理”，进入白名单管理页面。
    【3】4.4.4. 后门检测\n使用限制\n查看后门检测告警'}]}, page_content='### 移除白名单  \n若您需要移除白名单，点击该白名单操作列中的“删除”，在提示框中点击“确认”，该白名单规则将被删除。"""

    query = "如何进行白名单管理"

    res = request_chat(query, context, stream=True)
    for r in res:
        print(r.choices[0].delta.content, end='')
    print()
