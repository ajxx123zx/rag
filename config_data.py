
md5_path = "./md5.text"

#Chroma
collection_name = "rag"
persist_directory = "./chroma_db"

#spliter
chunk_size = 1000
chunk_overlap = 100
separators = ["\n\n","\n",".","!","?","。","！","？"," ",""]
max_split_char_number = 100 #文本切割阈值

#
similarity_threshold = 2 #向量匹配文档的数量

#
chat_model = "qwen3-max"
embedding_model = "text-embedding-v4"

# 配置session_id
session_config = {
    "configurable":{
        "session_id":"user_001"
    }
}