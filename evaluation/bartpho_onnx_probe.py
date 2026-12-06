import json, tempfile, time
from pathlib import Path
import torch, onnxruntime as ort
from torch import nn
from transformers import MBartConfig, MBartModel
from huggingface_hub import hf_hub_download
from onnxruntime.quantization import quantize_dynamic, QuantType

repo='vinai/bartpho-syllable-base'
revision='83024e88c51296d684ef1eb07a0f7b713baf8e4b'
def fetch(name):
    return hf_hub_download(repo,name,revision=revision)
cfg=MBartConfig.from_json_file(fetch('config.json'))
cfg._attn_implementation='eager'
torch.set_num_threads(2)
model=MBartModel(cfg).eval()
model.load_state_dict(torch.load(fetch('pytorch_model.bin'),map_location='cpu',weights_only=True),strict=True)

class Encoder(nn.Module):
    def __init__(self):
        super().__init__()
        self.encoder=model.encoder
    def forward(self,ids):
        return self.encoder(ids).last_hidden_state

class Decoder(nn.Module):
    def __init__(self):
        super().__init__()
        self.decoder=model.decoder
    def forward(self,ids,hidden):
        length=ids.shape[1]
        mask=torch.triu(torch.full((length,length),float('-inf')),diagonal=1)[None,None,:,:]
        states=self.decoder(ids,attention_mask=mask,encoder_hidden_states=hidden,use_cache=False).last_hidden_state
        return nn.functional.linear(states[:,-1],self.decoder.embed_tokens.weight)

options=ort.SessionOptions()
options.intra_op_num_threads=2
sizes={}
results=[]
with tempfile.TemporaryDirectory(prefix='bartpho_probe_') as tmp, torch.inference_mode():
    path=Path(tmp)
    ids=torch.tensor([[0,25,12,2]])
    encoder=Encoder().eval()
    decoder=Decoder().eval()
    for name,module,inputs,names,axes in [
        ('encoder',encoder,(ids,),['ids'],{'ids':{1:'source'},'output':{1:'source'}}),
        ('decoder',decoder,(ids[:,1:],encoder(ids)),['ids','hidden'],{'ids':{1:'target'},'hidden':{1:'source'}})]:
        fp=path/(name+'.onnx')
        quant=path/(name+'_int8.onnx')
        torch.onnx.export(module,inputs,str(fp),input_names=names,output_names=['output'],dynamic_axes=axes,opset_version=17,dynamo=False)
        quantize_dynamic(str(fp),str(quant),weight_type=QuantType.QInt8,op_types_to_quantize=['MatMul','Gather'])
        sizes[name]=quant.stat().st_size
    enc,dec=[ort.InferenceSession(str(path/(name+'_int8.onnx')),options,providers=['CPUExecutionProvider']) for name in ['encoder','decoder']]
    for length in [8,32,96]:
        source=(torch.arange(length)[None,:]+10)
        start=time.perf_counter()
        memory=enc.run(None,{'ids':source.numpy()})[0]
        encoded=time.perf_counter()
        target=torch.tensor([[2]])
        matches=0
        fp_memory=encoder(source)
        times=[]
        for step in range(8):
            tick=time.perf_counter()
            logits=dec.run(None,{'ids':target.numpy(),'hidden':memory})[0]
            times.append(time.perf_counter()-tick)
            predicted=int(logits.argmax())
            matches+=int(decoder(target,fp_memory).argmax())==predicted
            target=torch.cat([target,torch.tensor([[predicted]])],dim=1)
        results.append(dict(input_tokens=length,encoder_ms=1000*(encoded-start),decoder_8_steps_ms=1000*sum(times),same_prefix_top1_matches=matches))
report=dict(revision=revision,runtime=ort.__version__,device='Windows CPU, 2 threads',scope='Synthetic IDs, batch 1, decoder without KV cache, tied embedding output projection, fixed 8 steps; single timing run per shape.',int8_bytes=sizes,results=results)
print(report)
Path('evaluation/daily_qa_round/bartpho_onnx_int8_probe.json').write_text(json.dumps(report,indent=2))
