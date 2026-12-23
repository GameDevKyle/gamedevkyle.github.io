"""Download a fixed public model or run it locally with networking disabled."""
import json
import sys

MODEL = 'Qwen/Qwen2.5-1.5B-Instruct'
REV = '989aa7980e4cf806f80c7fef2b1adb7bc71aa306'
if sys.argv[1:] == ['download']:
    from huggingface_hub import snapshot_download
    snapshot_download(MODEL, revision=REV, allow_patterns=['*.json', '*.safetensors', 'merges.txt'])
else:
    import torch
    from transformers import AutoTokenizer, AutoModelForCausalLM
    opts = dict(revision=REV, local_files_only=True, trust_remote_code=False)
    tokenizer = AutoTokenizer.from_pretrained(MODEL, **opts)
    model = AutoModelForCausalLM.from_pretrained(MODEL, use_safetensors=True, **opts)
    tokens = tokenizer.apply_chat_template(json.load(sys.stdin), add_generation_prompt=True,
                                           return_tensors='pt')
    with torch.inference_mode():
        output = model.generate(tokens, attention_mask=torch.ones_like(tokens),
                                do_sample=False, max_new_tokens=240)
    print(tokenizer.decode(output[0, tokens.shape[1]:], skip_special_tokens=True))
