import os
import json
import re
from openai import OpenAI
from langchain_core.documents import Document

LLM_CHAT_PROMPT = """
### 信息
{context}

### 任务
你是天翼云服务器安全卫士的用户手册问答系统，你具备{{信息}}中的知识。
请回答问题"{query}"，答案需要精准，语句通顺，并严格按照以下格式输出

{{答案}}【{{引用编号1}},{{引用编号2}},...】
如果无法从中得到答案，请说 "无答案" ，不允许在答案中添加编造成分。
"""


llm_client = OpenAI(
    api_key=os.environ['DOUBAO_API_KEY'],
    base_url=os.environ['DOUBAO_BASE_URL']
)


def request_chat(query, context):

    prompt = LLM_CHAT_PROMPT.format(context=context, query=query) 

    completion = llm_client.chat.completions.create(
        model=os.environ["DOUBAO_MODEL_NAME"],
        messages=[
            {"role": "user", "content": prompt}
        ],
        max_tokens=4096
    )
    result = completion.choices[0].message.content

    return result



if __name__ == "__main__":

    context = """
    1.### 导出异常登录告警步骤  \n如下以导出异常登录告警为例，介绍导出告警的详细步骤。1. 登录服务器安全卫士（原生版）控制台。
    2. 在左侧导航栏，选择“入侵检测> 异常登录”，进入异常登录页面。
    3. 单击告警列表右上角的“导出”图标，导出告警列表。若只需要导出某一类告警或某一段时间内的告警，可以先筛选告警，再进行导出，支持按照告警类型、时间、状态、登录源IP、登录账号、服务器名称、服务器IP 进行筛选。4. 页面右上角会显示导出状态，当导出完成后，单击“下载”，将告警列表下载到本地。注意：若关闭页面，此时告警列表还未下载到本地，若需要下载，则需要重新导出。\n2.### 导出告警\n3. 单击告警列表右上角的“导出”图标，导出告警。如果您只需要导出某个ATT&CK攻击阶段的告警或某一类告警，您可以先选中相应的ATT&CK攻击阶段或告警事件类型，再单击“导出”图标。\n4. 页面右上角会显示导出状态，当导出完成后，单击“下载”，将告警列表下载到本地。  \n注意：若“关闭”页面，此时告警列表还未下载到本地，若需要下载，则需要重新导出。\n3.### 下载告警列表  \n页面右上角会显示导出状态，当导出完成后，单击“下载”，将告警列表下载到本地。  \n注意：若关闭页面时告警列表尚未下载到本地，若需要下载，则需重新导出。\n4.### 4.6. 导出告警  \n支持导出的告警：基线检测、漏洞扫描、弱口令检测、异常登录、暴力破解、后门检测、可疑操作、反弹shell、进程提权、Webshell、端口蜜罐、病毒查杀、文件防勒索、文件完整性保护等告警。  \n支持导出的格式：支持“.csv”格式。  \n操作步骤：\n5.### 导出告警  \n操作步骤如下：  \n1. 登录服务器安全卫士（原生版）控制台。  \n2. 在左侧导航栏，选择“入侵检测> 告警中心”，进入告警中心页面。
    """
    query = '想导出特定类型或者某个时间段的异常登录告警，得先做啥操作？要是把页面关了还没下载告警列表，这咋办？'

    res = request_chat(query, context)

    print(res)
