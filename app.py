import streamlit as st
import requests

# 你的后端 API 地址
API_URL = "http://localhost:8080/chat"

st.set_page_config(page_title="主机安全助手", layout="wide")
st.title("主机安全助手")

# 初始化对话历史
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "我是您的服务器安全卫士助手，很高兴为您服务！"
        }
    ]


# 展示历史消息
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        if msg.get("images"):
            for img in msg["images"]:
                st.image(img["image_path"], caption=img["title"])

# 输入框
query = st.chat_input("请输入你的问题...")

if query:
    # 保存用户消息
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.write(query)

    # 调用后端 RAG API
    resp = requests.post(API_URL, json={"query": query})
    result = resp.json()

    answer = result.get("answer", "")
    if answer == "无答案":
        answer = "抱歉，未能找到相关信息来回答您的问题。请尝试更具体或不同的问题。"
    related_images = result.get("related_images", [])
    ranked_docs = result.get("ranked_docs", [])

    # 展示助手回答
    with st.chat_message("assistant"):
        st.write(answer)

        # 展示相关图片
        if related_images:
            st.subheader("")
            cols = st.columns(2)
            for i, img in enumerate(related_images):
                with cols[i % 2]:
                    st.image(img["image_path"], caption=f"p{img['page']} - {img['title']}")

        # 展示引用内容（精排文档）
        if ranked_docs:
            st.subheader("引用")

            for doc in ranked_docs:
                page = doc.get("page")
                content = doc.get("content", "")

                with st.expander(f"引用内容（第 {page} 页）"):
                    st.write(content)

    # 保存助手消息
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
        "images": related_images
    })
