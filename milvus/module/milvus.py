#! /usr/bin/env python3
# -*- coding: UTF-8 -*-
##############################################
# Home	: https://www.netkiller.cn
# Author: Neo <netkiller@msn.com>
# Upgrade: 2023-10-14
##############################################
try:
    import os, sys, time
    import logging, logging.handlers
    import pandas
    import difflib
    from transformers import AutoTokenizer, AutoModel
    from pymilvus import (
        connections,
        db,
        utility,
        FieldSchema,
        CollectionSchema,
        DataType,
        Collection,
    )
    from config import MILVUS_HOST, MILVUS_PORT, METRIC_TYPE, MILVUS_DISTANCE
except ImportError as err:
    print("Error: %s" % (err))


class MilvusHelper:
    cache_dir = "/opt/milvus/transformers"
    collection_name = ""
    # model = "hfl/chinese-macbert-base"
    model = "bert-base-chinese"

    def __init__(self) -> None:
        self.log = logging.getLogger(__class__.__name__)

        self.log.info(f"Start connecting to Milvus {MILVUS_HOST}:{MILVUS_PORT}")
        try:
            connections.connect(
                "default", host=MILVUS_HOST, port=MILVUS_PORT
            )  # , db_name=self.collection_name

            self.tokenizer = AutoTokenizer.from_pretrained(
                self.model, cache_dir=self.cache_dir, force_download=False
            )
            self.model = AutoModel.from_pretrained(
                self.model, cache_dir=self.cache_dir, force_download=False
            )
        except PermissionError as e:
            self.log.error(f"Milvus: {repr(e)}, {self.cache_dir}")
            sys.exit(1)
        except ConnectionError as e:
            self.log.error(f"Milvus download model: {repr(e)}")
            sys.exit(1)
        except Exception as e:
            self.log.error(f"Failed connect to Milvus: {repr(e)}")
            sys.exit(1)

    def bert(self, sentences):
        inputs = self.tokenizer(sentences, return_tensors="pt")
        outputs = self.model(**inputs)
        array = outputs.pooler_output.tolist()
        return array

    def using_database(self, db_name):
        try:
            db.using_database(db_name)
            self.log.debug(f"切换数据库: {db_name}")
            return True
        except Exception as e:
            self.log.error(f"切换数据库出错: {repr(e)}")
            return False

    def create(self, db_name: str, using: str = "default") -> bool:
        try:
            db.create_database(db_name, using)
            self.log.info(f"Successfully create database: {db_name}")
            return True
        except Exception as e:
            self.log.error(f"Failed create database: {repr(e)}")
        return False

    def drop(self, db_name: str):
        try:
            self.drop_database(db_name)
            self.log.info(f"Successfully drop database: {db_name}")
            return True
        except Exception as e:
            self.log.error(f"Failed to drop database: {repr(e)}")
            return False

    def drop_collection(self, collection=None) -> bool:
        if collection:
            self.set_collection(collection)
        # utility.drop_collection(self.collection_name)
        try:
            self.collection.drop()
            self.log.info(f"Successfully drop collection: {collection}")
            return True
        except Exception as e:
            self.log.error(f"Failed to drop collection: {repr(e)}")
            return False

    def create_collection(self, using: str = "default") -> bool:
        question_fields = [
            FieldSchema(
                name="id",
                dtype=DataType.INT64,
                is_primary=True,
                auto_id=False,
                descrition="int64",
            ),
            FieldSchema(
                name="question",
                dtype=DataType.VARCHAR,
                max_length=1024,
                description="问题",
            ),
            FieldSchema(name="answer_id", dtype=DataType.INT64, description="答案ID"),
            FieldSchema(name="vector", dtype=DataType.FLOAT_VECTOR, dim=768),
        ]

        answer_fields = [
            FieldSchema(
                name="id",
                dtype=DataType.INT64,
                is_primary=True,
                auto_id=False,
                descrition="唯一ID",
            ),
            FieldSchema(
                name="answer", dtype=DataType.VARCHAR, max_length=4096, description="答案"
            ),
            FieldSchema(name="vector", dtype=DataType.FLOAT_VECTOR, dim=768),
        ]
        index_params = {
            "metric_type": "L2",  # "IP/L2",
            "index_type": "IVF_FLAT",
            "params": {"nlist": 1024},
        }
        try:
            schema = CollectionSchema(question_fields, description="问题集")
            collection = Collection(
                "question", schema=schema, using=using, consistency_level="Strong"
            )
            collection.create_index(
                field_name="vector",
                index_params=index_params,
                index_name="idx_question",
            )

            schema = CollectionSchema(answer_fields, description="答案集")
            collection = Collection(
                "answer", schema=schema, using=using, consistency_level="Strong"
            )
            collection.create_index(
                field_name="vector", index_params=index_params, index_name="idx_answer"
            )

            self.log.info(f"Create Milvus collection")
            return True
        except Exception as e:
            self.log.error(f"Failed create collection in Milvus: {repr(e)}")
        return False

    def insert_answer(self, id: int, answer: str) -> bool:
        try:
            vector = self.bert(answer)
            data = pandas.DataFrame({"id": id, "answer": answer, "vector": vector})
            colection = Collection(name="answer")
            res = colection.insert(data)
            primary_keys = res.primary_keys
            insert_count = res.insert_count

            self.log.info(f"插入答案, ID {primary_keys}, Count: {insert_count}")
            return True
        except Exception as e:
            self.log.error(f"插入问题失败: {repr(e)}")
        return False

    def insert_question(self, id, question: str, answerId: int) -> bool:
        try:
            collection_name = "question"
            if utility.has_collection(collection_name):
                data = pandas.DataFrame(
                    {
                        "id": id,
                        "question": question,
                        "answer_id": answerId,
                        "vector": self.bert(question),
                    }
                )
                collection = Collection(name=collection_name)
                res = collection.insert(data)
                primary_keys = res.primary_keys
                insert_count = res.insert_count

                self.log.info(f"插入问题 ID: {primary_keys} Count: {insert_count}")
                return True
        except Exception as e:
            self.log.error(f"插入问题失败: {repr(e)}")

        return False

    def load(self, collections):
        try:
            for name in collections:
                collection = Collection(name)
                collection.load()
            self.log.debug(f"加载集合: {collections}")
        except Exception as e:
            self.log.error(f"加载集合失败: {repr(e)}")

    def query_answer(self, id):
        try:
            collection = Collection(name="answer")
            collection.load()
            res = collection.query(
                expr=f"id == {id}",
                offset=0,
                limit=1,
                output_fields=["id", "answer"],
                consistency_level="Strong",
            )
            if res:
                return res[0]
            else:
                return {}
        except Exception as e:
            self.log.error(f"查询答案出错: {repr(e)}")

        return {}

    def search(self, text, limit=15):
        try:
            param = {
                "metric_type": "L2",
                "params": {"nprobe": 16},
            }

            start_time = time.time()
            data = self.bert(text)
            question = Collection(name="question")
            question.load()
            result = question.search(
                data=data,
                anns_field="vector",
                param=param,
                limit=limit,
                output_fields=["id", "question", "answer_id"],
            )
            end_time = time.time()
            res: list = list()
            for hits in result:
                # print(hits.ids)
                # print(hits.distances)
                for hit in hits:
                    # print(hit)
                    # print(hit.entity)
                    json = {
                        "ids": hit.id,
                        "distance": hit.distance,
                        "score": hit.score,
                        "question": {
                            "id": hit.entity.id,
                            "question": hit.entity.question,
                            "answer_id": hit.entity.answer_id,
                        },
                        "answer": self.query_answer(hit.entity.answer_id),
                    }
                    res.append(json)
            latency = "latency = {:.4f}s".format(end_time - start_time)
            self.log.info(
                f"查询问题: {text}, 返回数量: {len(res)}, 搜索结果: {res}, 时间消耗: {latency}"
            )
            return res

        except Exception as e:
            self.log.error(f"Failed to search vectors in Milvus: {repr(e)}")
            return None

    def delete_answer(self, id):
        try:
            if type(id) == int:
                expr = f"id in [{id}]"
            else:
                expr = f"id in [{','.join(id)}]"
            collection = Collection(name="answer")
            res = collection.delete(expr)
            logging.debug(f"Successfully delete answer vectors with expr `{expr}`")
            return res
        except Exception as e:
            self.log.error(f"Failed to delete answer vectors: {repr(e)}")
            return 0

    def delete_question(self, id):
        try:
            if type(id) == int:
                expr = f"id in [{id}]"
            else:
                expr = f"id in [{','.join(id)}]"
            collection = Collection(name="question")
            res = collection.delete(expr)
            logging.debug(f"Successfully delete question vectors with expr `{expr}`")
            return res
        except Exception as e:
            self.log.error(f"Failed to delete question vectors: {repr(e)}")
            return 0

    # def count(self):
    #     try:
    #         num_entities = self.collection.num_entities
    #         self.log.info(f"Successfully get the num:{num_entities} of the collection:{self.collection_name}")
    #         return num_entities
    #     except Exception as e:
    #         self.log.error(f"Failed to count vectors in Milvus: {repr(e)}")
    #         return 0


class Milvus(MilvusHelper):
    def __init__(self) -> None:
        super().__init__()
        self.log = logging.getLogger(__class__.__name__)
        self.load(["question", "answer"])

    def setLogger(self, log):
        self.log = log

    def getBert(self, text: any):
        try:
            vector = self.bert(text)
            length = []
            for v in vector:
                length.append(len(v))
            return {
                "status": True,
                "msg": "请求成功",
                "text": text,
                "data": vector,
                "length": length,
            }
        except Exception as e:
            self.log.error(e)
            return {"status": False, "msg": repr(e)}

    def testBert(self, sentences: any):
        try:
            self.log.debug(sentences)
            # inputs = self.tokenizer(sentences, "padding=True", "truncation=True", return_tensors="pt")
            # self.log.debug(inputs)
            # outputs = self.model(**inputs)
            # self.log.debug(outputs)
            # vector = outputs.pooler_output.tolist()
            length = []
            vector = [[]]
            for v in vector:
                length.append(len(v))
            return {
                "status": True,
                "msg": "请求成功",
                "sentences": sentences,
                "data": vector,
                "length": length,
            }
        except Exception as e:
            self.log.error(e)
            return {"status": False, "msg": repr(e)}

    def createDatabase(self, db_name: str):
        try:
            status = self.create(db_name)
            return {"status": status, "msg": f"创建数据库: {db_name}"}
        except Exception as e:
            self.log.error(e)
            return {"status": False, "msg": repr(e)}

    def dropDatabase(self, db_name: str):
        try:
            status = self.drop(db_name)
            return {"status": status, "msg": f"删除数据: {db_name}"}
        except Exception as e:
            self.log.error(e)
            return {"status": False, "drop": repr(e)}

    def createCollection(self):
        try:
            status = self.create_collection()
            return {"status": status, "msg": "创建 Question 和 Answer 表"}
        except Exception as e:
            self.log.error(e)
            return {"status": False, "collection": repr(e)}

    def insertAnswer(self, id: int, answer: str):
        try:
            status = self.insert_answer(id, answer)
            if status:
                response = {"status": True, "msg": f"答案插入成功", "answer": answer}
            else:
                response = {"status": False, "msg": f"答案插入失败", "answer": answer}
            self.log.info(response)
            return response
        except Exception as e:
            self.log.error(e)
            return {"status": False, "msg": repr(e)}

    def insertQuestion(self, id: int, question: str, answerId: int):
        try:
            status = self.insert_question(id, question, answerId)
            if status:
                response = {
                    "status": True,
                    "msg": f"问题插入成功",
                    "question": question,
                    "answer_id": answerId,
                }
            else:
                response = {
                    "status": False,
                    "msg": f"问题插入失败",
                    "question": question,
                    "answer_id": answerId,
                }
            self.log.info(response)
            return response
        except Exception as e:
            self.log.error(e)
            return {"status": False, "msg": repr(e)}

    def searchVector(self, question: str):
        try:
            res = self.search(question)
            if res:
                response = {
                    "status": True,
                    "msg": "Successfully searched similar question!",
                    "question": question,
                    "data": res,
                }
            else:
                response = {
                    "status": False,
                    "msg": "Failed searched similar question!",
                    "question": question,
                    "data": res,
                }
            self.log.info(response)
            return response
        except Exception as e:
            self.log.error(e)
            return {"status": False, "msg": repr(e)}

    def searchPerfect(self, sentence: str):
        try:
            res = self.search(sentence, 10)
            data = []
            perfect = {}
            better = {}
            for row in res:
                if row["answer"]:
                    question: str = row["question"]["question"]
                    answer: str = row["answer"]["answer"]
                    ratio: float = difflib.SequenceMatcher(
                        None, sentence, question
                    ).quick_ratio()
                    faq = {
                        "question": question,
                        "answer": answer,
                        "ratio": ratio,
                        "distance": row["distance"],
                    }
                    self.log.debug(faq)
                    data.append(faq)

            if data:
                best = max(data, key=lambda dic: dic["ratio"])
                better = min(data, key=lambda dic: dic["distance"])

                if best["ratio"] >= 0.6:
                    perfect = best
                response = {
                    "status": True,
                    "msg": "搜索到数据",
                    "sentence": sentence,
                    "perfect": perfect,
                    "vector": better,
                    "data": data,
                }
            else:
                response = {
                    "status": False,
                    "msg": "未搜索到数据",
                    "sentence": sentence,
                    "perfect": perfect,
                    "vector": better,
                    "data": data,
                }
            self.log.info(response)
            return response
        except Exception as e:
            self.log.error(e)
            return {"status": False, "msg": repr(e)}

    def deleteAnswer(self, collection: str, id: int):
        try:
            num = self.delete_answer(id)
            if num:
                status = {"status": True, "msg": f"删除向量数据 {num}"}
            else:
                status = {"status": False, "msg": f"删除向量数据失败: {collection} 不存在"}
            return status
        except Exception as e:
            self.log.error(e)
            return {"status": False, "delete": e}

    def deleteQuestion(self, collection: str, id: int):
        try:
            num = self.delete_question(id)
            if num:
                status = {"status": True, "msg": f"删除向量数据 {num}"}
            else:
                status = {"status": False, "msg": f"删除向量数据失败: {collection} 不存在"}
            return status
        except Exception as e:
            self.log.error(e)
            return {"status": False, "delete": e}

    # def countVector(self, collection: str):
    #     try:
    #         if self.set_collection(collection):
    #             num = self.count()
    #             status = {"status": True, "msg": f"向量数据库： {collection}，条数：{num}"}
    #         else:
    #             status = {"status": False, "msg": f"删除向量数据失败: {collection} 不存在"}
    #         return status
    #     except Exception as e:
    #         self.log.error(e)
    #         return {"status": False, "delete": e}
    def listDatabase(self):
        return {"status": True, "msg": "数据库列表", "db": db.list_database()}

    def insertGroupQuestion(self, question: list[str]):
        try:
            collection_name = "question"
            if utility.has_collection(collection_name):
                data = pandas.DataFrame(
                    {
                        "id": 1,
                        "question": ";".join(question),
                        "answer_id": 0,
                        "vector": self.bert(question),
                    }
                )
                collection = Collection(name=collection_name)
                res = collection.insert(data)
                primary_keys = res.primary_keys
                insert_count = res.insert_count

                response = {
                    "status": True,
                    "msg": f"插入问题 ID: {primary_keys} Count: {insert_count}",
                    "question": question,
                    "answer_id": 0,
                }
                self.log.info(response)
                return True
        except Exception as e:
            self.log.error(f"插入问题失败: {repr(e)}")

        return {"status": False, "msg": "插入失败"}
