#把用户提问转换为向量
from langchain_chroma import Chroma
from langchain_community.embeddings import DashScopeEmbeddings
import config_data as config

class VectorStoreService(object):
    def __init__(self,embedding):
        #传入嵌入模型
        self.embedding = embedding
        self.vector_store = Chroma(
            collection_name= config.collection_name,
            embedding_function= DashScopeEmbeddings(model = "text-embedding-v4"),
            persist_directory=config.persist_directory
        )

    #返回向量检索器，方便后续入链
    def get_retriever(self):
        return self.vector_store.as_retriever(search_kwargs = {"k":config.similarity_threshold})

if __name__ == '__main__':
    retriever = VectorStoreService(DashScopeEmbeddings(model = "text-embedding-v4")).get_retriever()
    res = retriever.invoke("我有110斤，推荐尺码")
    print(res)