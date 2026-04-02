from streamlit import session_state
import streamlit as st

from z_rag import RagService
import config_data as config
#主页面设计

#导入历史消息管理器
if "message" not in session_state:
    session_state["message"] = [{"role":"assistant","content":"你好，需要什么帮助..."}]

if "rag" not in session_state:
    session_state["rag"] = RagService()

st.title("智能客服")#标题
st.divider()    #分隔线

for message in session_state["message"]:
    st.chat_message(message["role"]).write(message["content"])

#消息输入框
prompt = st.chat_input("请输入你的问题")

#用户输入后渲染页面
if prompt:
    #用户输入
    st.chat_message("user").write(prompt)
    session_state["message"].append({"role":"user","content":prompt})

    #ai回复
    ai_res_list = []
    with st.spinner("AI思考中~~~"):
        res_stream = session_state["rag"].chain.stream({"input": prompt}, config.session_config)

        #抓包函数
        def capture(generator,carch_list):
            for chunk in generator:
                carch_list.append(chunk)
                yield chunk

        st.chat_message("assistant").write(capture(res_stream,ai_res_list))
        session_state["message"].append({"role":"assistant","content":"".join(ai_res_list)})