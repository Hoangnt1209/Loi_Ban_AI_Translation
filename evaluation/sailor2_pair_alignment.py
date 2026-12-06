"""Sentence-pair alignment auxiliary loss and independent retrieval diagnostics."""
import torch
import torch.nn.functional as F


def vectors(model, tokenizer, texts):
    tokens=tokenizer(texts,padding=True,add_special_tokens=False,return_tensors="pt").to(model.device)
    backbone=model.get_base_model().model if hasattr(model,"peft_config") else model.model
    # The backbone has the same active LoRA modules as the translation model.
    positions=(tokens.attention_mask.cumsum(-1)-1).clamp_min(0)
    hidden=backbone(**tokens,position_ids=positions,use_cache=False).last_hidden_state.float()
    mask=tokens.attention_mask.unsqueeze(-1)
    return F.normalize((hidden*mask).sum(1)/mask.sum(1),dim=1)


def paired_loss(model,tokenizer,pairs):
    representations=vectors(model,tokenizer,[r[k] for k in ("vi","mvn") for r in pairs])
    vi,mvn=representations.chunk(2)
    logits=(vi @ mvn.T)/.05
    labels=torch.arange(len(pairs),device=model.device)
    return (F.cross_entropy(logits,labels)+F.cross_entropy(logits.T,labels))/2


@torch.inference_mode()
def retrieval(model,tokenizer,rows):
    result={}
    for group in sorted({r["group"].split("/")[0] for r in rows}):
        pairs=[r for r in rows if r["group"]==group+"/vi_to_mvn"]
        sides=[]
        for k in ("input","reference"):
            sides.append(torch.cat([vectors(model,tokenizer,[r[k] for r in pairs[i:i+8]])
                                    for i in range(0,len(pairs),8)]))
        sims=sides[0]@sides[1].T
        for direction,mat in (("vi_to_mvn",sims),("mvn_to_vi",sims.T)):
            ranks=(mat>mat.diagonal()[:,None]).sum(1)+1
            result[group+"/"+direction]=dict(n=len(pairs),top1=int((ranks==1).sum()),mrr=float((1/ranks.float()).mean()))
    return result
