"""Reference-free baseline evaluation on identical audited initial states."""
import argparse
import hashlib
import fcntl
import signal
import json
from pathlib import Path
import os
import time
ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/libero1000"

def file_sha(path):
    digest=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(8*1024**2),b''):digest.update(block)
    return digest.hexdigest()

def read_progress(path,identity):
    if not path.exists():return [],0.
    saved=json.loads(path.read_text())
    assert saved['identity']==identity, 'Evaluation resume protocol or checkpoint changed'
    rows=saved['per_task'];ids=[r['task'] for r in rows]
    assert len(ids)==len(set(ids)) and all(0<=i<(1 if identity['smoke'] else 10) for i in ids)
    assert all(len(r['per_episode'])==identity['episodes']//10 for r in rows)
    return rows,saved['elapsed']

def write_progress(path,identity,rows,elapsed):
    pending=path.with_suffix('.pending')
    pending.write_text(json.dumps(dict(identity=identity,per_task=rows,elapsed=elapsed),indent=2))
    pending.replace(path)

def main():
    p=argparse.ArgumentParser();p.add_argument('--checkpoint',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--episodes',type=int,choices=[50,100],default=50);p.add_argument('--smoke',action='store_true');a=p.parse_args()
    a.output.parent.mkdir(parents=True,exist_ok=True)
    lock=a.output.with_suffix('.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    stopping=False
    def stop(*_):
        nonlocal stopping
        stopping=True
    signal.signal(signal.SIGUSR1,stop)
    signal.signal(signal.SIGTERM,stop)
    import torch
    from lerobot.configs.train import TrainPipelineConfig
    from lerobot.datasets import LeRobotDatasetMetadata
    from lerobot.policies import make_policy,make_pre_post_processors
    from lerobot.envs import make_env,close_envs,make_env_pre_post_processors
    from lerobot.envs.libero_eval import configure_fixed_libero_eval_from_dataset
    from lerobot.scripts.lerobot_eval import eval_policy
    from lerobot.utils.constants import IMAGENET_STATS
    from lerobot.utils.random_utils import set_seed
    cfg=TrainPipelineConfig.from_pretrained(a.checkpoint/'train_config.json')
    cfg.policy.pretrained_path=a.checkpoint;cfg.policy.device='cuda';cfg.policy.use_amp=False
    cfg.dataset.root=str(DATA/'train');cfg.policy.language_tokenizer_name=str(ROOT/'data/clip-vit-base-patch32')
    audit=json.loads(Path(__file__).with_name('libero1000_eval_episodes.json').read_text())
    cfg.eval.dataset_repo_id='DanTim05/mam-libero-eval'
    cfg.eval.dataset_root=str(DATA/'eval')
    cfg.eval.n_episodes=a.episodes//10;cfg.eval.batch_size=5
    cfg.eval.dataset_episodes=audit['selected50' if a.episodes==50 else 'all100']
    configure_fixed_libero_eval_from_dataset(cfg)
    cfg.env.init_states=True
    meta=LeRobotDatasetMetadata(cfg.dataset.repo_id,root=cfg.dataset.root)
    stats=meta.stats
    for camera in cfg.policy.image_features:
        for key,value in IMAGENET_STATS.items():stats[camera][key]=torch.tensor(value).view(3,1,1)
    policy=make_policy(cfg.policy,ds_meta=meta).eval()
    pre,post=make_pre_post_processors(policy_cfg=cfg.policy,dataset_stats=stats)
    envpre,envpost=make_env_pre_post_processors(env_cfg=cfg.env,policy_cfg=cfg.policy)
    identity=dict(model_sha256=file_sha(a.checkpoint/'model.safetensors'),
                  config_sha256=file_sha(a.checkpoint/'train_config.json'),episodes=a.episodes,
                  smoke=a.smoke,eval_batch_size=cfg.eval.batch_size,protocol_version=1)
    progress=a.output.with_suffix('.progress.json')
    per_task,previous_elapsed=read_progress(progress,identity);started=time.time()
    completed={r['task'] for r in per_task}
    for task in (range(1) if a.smoke else range(10)):
        if stopping:break
        if task in completed:continue
        cfg.env.task_ids=[task]
        if a.smoke:cfg.env.episode_length=4
        envs=make_env(cfg.env,n_envs=cfg.eval.batch_size,use_async_envs=True)
        seed=1000+task%4*50+task//4*5;set_seed(seed)
        try:
            with torch.inference_mode():
                result=eval_policy(env=envs['libero_10'][task],policy=policy,env_preprocessor=envpre,env_postprocessor=envpost,
                                   preprocessor=pre,postprocessor=post,n_episodes=cfg.eval.n_episodes,max_episodes_rendered=0,
                                   start_seed=100000+task*cfg.eval.n_episodes)
            per_task.append(dict(task=task,policy_seed=seed,**result))
        finally:close_envs(envs)
        write_progress(progress,identity,per_task,previous_elapsed+time.time()-started)
        print(json.dumps(dict(task_completed=task,completed_tasks=len(per_task))),flush=True)
    if len(per_task)!=(1 if a.smoke else 10):
        print('Evaluation paused; completed tasks retained for another allocation',flush=True)
        return
    per_task.sort(key=lambda row:row['task'])
    successes=[row['success'] for task in per_task for row in task['per_episode']]
    result=dict(checkpoint=str(a.checkpoint),sha256=identity['model_sha256'],
                per_task=per_task,n_episodes=len(successes),success_rate=100*sum(successes)/len(successes),
                elapsed=previous_elapsed+time.time()-started,smoke=a.smoke,eval_batch_size=cfg.eval.batch_size,
                protocol='fixed dataset initial states; native absolute controller; relative-SE3 actions; no action reference; full precision inference')
    a.output.parent.mkdir(parents=True,exist_ok=True)
    pending=a.output.with_suffix('.pending');pending.write_text(json.dumps(result,indent=2));pending.replace(a.output)

if __name__=='__main__':main()
