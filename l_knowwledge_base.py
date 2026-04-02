'''
知识库相关内容
'''

import os

from datetime import datetime

import config_data as config
import hashlib
from langchain_chroma import Chroma
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter #递归文本分割器

#检查文件的md5是否存在
def check_md5(md5_str):
    #检查文件是否存在，不存在则创建
    if not os.path.exists(config.md5_path):
        open(config.md5_path,'w',encoding="utf-8").close()
        return False
    #文件存在则读取内容
    #判断md5值是否相等
    else:
        for line in open(config.md5_path,'r',encoding="utf-8").readlines():
            if line.strip() == md5_str:
                return True

        return False

#保存文件的md5值
def save_md5(md5_str):
    # for line in open(config.md5_path,'r',encoding="utf-8").readlines():
    #     if line.strip() == md5_str:
    #         return "该内容已存在"

    with open(config.md5_path,'a',encoding="utf-8") as f:
        f.write(md5_str + "\n")


#把文件内容转换为md5
def get_string_md5(input_str,encoding="utf-8"):
    #把字符串转换为字节数组
    str_bytes = input_str.encode(encoding=encoding)
    #创建md5对象
    md5_obj = hashlib.md5()

    #更新内容，传入要转换的字节数组
    md5_obj.update(str_bytes)
    #把字节数组转换为16进制的md5字符串
    md5_hex = md5_obj.hexdigest()
    return md5_hex

class KnowledgeBaseService(object):
    def __init__(self):
        #如果数据库文件夹不存在则创建，存在则跳过
        os.makedirs(config.persist_directory,exist_ok=True)

        self.chroma = Chroma(
            collection_name=config.collection_name,                     #向量数据库的表名
            embedding_function=DashScopeEmbeddings(model = "text-embedding-v4"),  #转换为向量的嵌入模型
            persist_directory=config.persist_directory                  #数据库本地存储文件夹
        )       #数据存储的向量库

        self.spliter = RecursiveCharacterTextSplitter(
            chunk_size=config.chunk_size,           #字符串切割的最大长度
            chunk_overlap=config.chunk_overlap,     #连续文本之间的字符重叠数量
            separators=config.separators,             #分隔符设定
            length_function=len                        #长度统计方法，指定python自带len()
        )     #文本分割器

    def upload_by_str(self,data:str,filename):
        #把文本向量化，存入到向量库中
        #得到数据的md5值
        md5_hex = get_string_md5(data)
        #判断md5值是否存在
        if check_md5(md5_hex):
            return "[跳过]该文本已存在知识库中"

        #文本大于阈值，进行切割
        if len(data) > config.max_split_char_number:
            knowledge_chunks : list[str] = self.spliter.split_text(data)
        #文本小于阈值则不切割直接处理
        else:
            knowledge_chunks = [data]

        #把文本数据添加到向量数据库中
        #定义源数据
        metadata = {
            "source" : filename,
            "create_time" : datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "opertor": "小张"
        }

        #把源数据和文本存入向量库中
        self.chroma.add_texts(
            knowledge_chunks,
            metadatas=[metadata for _ in knowledge_chunks]
        )

        #记录数据的md5值
        save_md5(md5_hex)

        return "[成功]数据已成功加载到向量库"

if __name__ == '__main__':
    service = KnowledgeBaseService()
    r = service.upload_by_str("周杰伦", "testfile")
    print(r)