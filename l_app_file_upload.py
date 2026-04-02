'''
基于streamlit完成文件上传功能
'''
import streamlit as st
from streamlit import session_state
from l_knowwledge_base import KnowledgeBaseService
import time

#如果对象不存在则创建
if "service" not in session_state:
    session_state["service"] = KnowledgeBaseService()

#标题
st.title("知识库更新服务")
#分隔线
st.divider()

#文件上传组件
uploader_file = st.file_uploader(
    "此处上传txt文件",         #文件上传组件提示
    type = ['txt'],                 #限定文件类型
    accept_multiple_files= False    #是否接受处理多个文件
)


#判断文件是否上传，上传则渲染内容
if uploader_file is not None:
    file_name = uploader_file.name   #文件名
    file_type = uploader_file.type   #文件格式
    file_size = uploader_file.size/ 1024  # 文件大小
    # 二级标题
    st.subheader(f"文件名:{file_name}")
    # 内容
    st.write(f"文件格式:{file_type} | 文件大小:{file_size:.2f}KB")
    #处理文件内容转换为字符串
    text = uploader_file.getvalue().decode("utf-8")

    with st.spinner("载入知识库中~~~"):
        time.sleep(1)
        res = session_state["service"].upload_by_str(text, file_name)
        st.write(res)
