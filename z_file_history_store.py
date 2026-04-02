import json
import os
from typing import Sequence

from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.messages import BaseMessage, message_to_dict, messages_from_dict

#获取历史消息的函数
def get_history(session_id):
    return FileChatMessageHistory(session_id, "./chat_history")

class FileChatMessageHistory(BaseChatMessageHistory):
    #初始化魔法方法 （传入用户会话id作为文件名，文件夹路径）
    def __init__(self,session_id,storage_path):
        self.session_id = session_id        #会话id，作存储历史消息的文件名
        self.storage_path = storage_path    #文件夹路径

        #拼接为文件存储的路径，完整的文件路径
        self.file_path=os.path.join(self.storage_path,self.session_id)
        #确保文件夹存在，若不存在则创建
        os.makedirs(os.path.dirname(self.file_path),exist_ok=True)

    #添加消息
    def add_messages(self, messages: Sequence[BaseMessage]) -> None:
        #从父类获取历史消息列表
        all_messages = list(self.messages)
        #把新数据追加到全部历史消息列表
        all_messages.extend(messages)

        #把数据处理后写入到文件保存
        #消息对象写入到文件会转换为二进制
        #为了方便查看内容，把数据序列化
        #message_to_dict,把数据转换为字典，然后使用json模块的dump方法写入文件
        '''
        new_messages = []
        for msg in all_messages:
            d = message_to_dict(msg)
            new_messages.append(d)
        '''

        #简化写法
        new_messages = [message_to_dict(msg) for msg in all_messages]

        #写入到文件中
        with open(self.file_path,'w',encoding = "utf-8") as f:
            json.dump(new_messages,f)

    #获取消息
    @property#装饰器把messages成员方法转换为成员属性
    def messages(self)->list[BaseMessage]:
        try:
            with open(self.file_path,'r',encoding = "utf-8") as f:
                #从文件中读取数据（字典）
                messages_data = json.load(f)
                #把字典转换为列表再返回
                return messages_from_dict(messages_data)
        except FileNotFoundError:
            #如果文件不存在则返回空列表
            return []

    #删除消息
    def clear(self):
        with open(self.file_path,'w',encoding = "utf-8") as f:
            json.dump([],f)
