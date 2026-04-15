# from transformers import BertTokenizer, BertModel

# cache_dir = "/tmp/transformers"
# # model = "hfl/chinese-macbert-base"
# pretrained_model_name_or_path = "./transformers/bert-base-chinese"

# tokenizer = AutoTokenizer.from_pretrained(pretrained_model_name_or_path)  # , force_download=True
# model = AutoModel.from_pretrained(pretrained_model_name_or_path)

# sentences = ['https://www.netkiller.cn']

# inputs = tokenizer(sentences, return_tensors="pt")
# outputs = model(**inputs)
# array = outputs.pooler_output.tolist()
# print(array)

str ="测\n\r试\n\r"
print(str.strip())

str.replace('\n','')