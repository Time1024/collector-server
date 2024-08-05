# from modelscope import AutoModelForCausalLM, AutoTokenizer
# import os
#
# device = "cuda"  # the device to load the model onto
# os.environ['MODELSCOPE_CACHE'] = r'D:\Models\ModelScope'
# model = AutoModelForCausalLM.from_pretrained(
#     "qwen/Qwen2-7B-Instruct",
#     torch_dtype="auto",
#     device_map="auto"
# )
# tokenizer = AutoTokenizer.from_pretrained("qwen/Qwen2-7B-Instruct")
#
#
# def chat(prompt):
#     # prompt = input("you: ")
#     print("you: " + prompt)
#     messages = [
#         {"role": "system", "content": "You are a helpful assistant."},
#         {"role": "user", "content": prompt}
#     ]
#     text = tokenizer.apply_chat_template(
#         messages,
#         tokenize=False,
#         add_generation_prompt=True
#     )
#     model_inputs = tokenizer([text], return_tensors="pt").to(device)
#     # model_inputs = tokenizer([text], return_tensors="pt")
#
#     generated_ids = model.generate(
#         model_inputs.input_ids,
#         max_new_tokens=512
#     )
#     generated_ids = [
#         output_ids[len(input_ids):] for input_ids, output_ids in zip(model_inputs.input_ids, generated_ids)
#     ]
#
#     response = tokenizer.batch_decode(generated_ids, skip_special_tokens=True)[0]
#     print("qwen: " + response)
#     return response