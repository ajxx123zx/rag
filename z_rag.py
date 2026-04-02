from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableWithMessageHistory, RunnableLambda
from sqlalchemy.orm.attributes import get_history

import config_data as config
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from z_vector_stores import VectorStoreService
from langchain_core.documents import Document

from z_file_history_store import get_history

def printprompt(prompt):
    print("="*30)
    print(prompt.to_string())
    print("="*30)

    return prompt

class RagService(object):
    def __init__(self):
        self.vector_service = VectorStoreService(embedding=DashScopeEmbeddings(model = config.embedding_model))
        self.prompt_template = ChatPromptTemplate(
            [
                ("system","根据参考资料回答用户问题，参考资料{context}"),
                ("system","并且我为你提供的历史对话记录如下"),
                MessagesPlaceholder("history"),
                ("user","用户提问:{input}")
            ]
        )
        self.chat_model = ChatTongyi(model = config.chat_model)
        self.chain = self.__get_chain()


    def __get_chain(self):
        retriever = self.vector_service.get_retriever()

        #处理retriever(list[docunment,...])，转换为字符串
        def format_document(docs:list[Document]):
            formatted_str = ""
            for doc in docs:
                formatted_str += f"文本片段：{doc.page_content},源数据：{doc.metadata}"
            return formatted_str

        def format_for_retriever(value):
            return value["input"]

        def format_for_prompt_template(value):
            new_value = {}
            new_value["input"] = value["input"]["input"]
            new_value["history"] = value["input"]["history"]
            new_value["context"] = value["context"]
            return new_value

        chain = (
            {
                "input":RunnablePassthrough(),
                "context": RunnableLambda(format_for_retriever) | retriever | format_document
            } | RunnableLambda(format_for_prompt_template) |self.prompt_template | printprompt |self.chat_model | StrOutputParser()
        )

        #增强链，添加历史消息记录
        conversation_chain = RunnableWithMessageHistory(
            chain,#基础链
            get_history,
            input_messages_key="input",
            history_messages_key="history"
        )

        return conversation_chain


if __name__ == '__main__':
    #配置session_id
    session_config = {
        "configurable":{
            "session_id":"user_001"
        }
    }

    r = RagService().chain.invoke({"input":"针织毛衣怎么包养"},session_config)
    print(r)